"""Build the Stage 02 report from saved measurements, without rerunning ngspice."""
import json
from pathlib import Path

import run_stage02 as sim


def read(path):
    return json.loads((sim.OUT/path).read_text())


def carrier(r):
    return next(x for x in r['rf_to_if_lines'] if x['station']==r['selected_station'] and x['line']=='carrier')


def main():
    nominal = read('single_wanted/reference.json')
    validation = read('numerical_validation.json')
    screens = read('screens.json')
    gui = read('gui_fft_validation.json')
    functional = read('functional_validation.json')
    limit = read('limit_confirmation.json')
    rows = []
    selected = []
    for name in ('low', 'wanted', 'high'):
        r = read(f'three_{name}/reference.json')
        selected.append(r)
        residuals = ', '.join(f"{x['frequency_hz']/1000:g} kHz: {x['dbc']:.1f} dBc"
                              for x in r['audio_lines'] if x['frequency_hz'] in (1000, 2500, 3500)
                              and x['frequency_hz'] != r['audio_tone_hz'])
        rows.append(f"| {r['signals']['FC_'+name.upper()]/1000:g} | {r['signals']['FLO']/1000:g} | {r['audio_tone_hz']/1000:g} | {r['audio_peak_v']*1000:.3f} | {residuals} |")
    controls = []
    for case in ('no_rf', 'lo_off', 'image', 'band_low', 'band_high'):
        profile = 'reference' if case == 'band_high' else 'quick'
        r = read(f'{case}_wanted/{profile}.json')
        controls.append(f"| `{case}` | {profile} | {r['signals']['FC_WANTED']/1000:g} | {r['signals']['FLO']/1000:g} | {r['audio_peak_v']*1000:.6f} |")
    screen_rows = []
    for name, r in screens.items():
        screen_rows.append(f"| `{name}` | {r['mixer_if_peak_v']*1e6:.2f} | {r['audio_peak_v']*1000:.3f} | {r['harmonic_ratio_2_to_5_percent']:.2f} | {r['audio_dc_v']:.3f} |")
    checks = []
    for name, v in validation.items():
        for label, r in v.items():
            if isinstance(r, dict) and 'pass' in r:
                amp = max(value for key, value in r.items() if key.endswith('_db'))
                checks.append(f"| `{name}` | {label.replace('_', ' ')} | {amp:.5f} | {r['harmonic_ratio_difference_percentage_points']:.5f} | {'pass' if r['pass'] else '**FAIL**'} |")
    quick = read('single_wanted/quick.json')
    fine = read('single_wanted/fine.json')
    c = carrier(nominal)
    text = f'''# Stage 02 measured results

The SKY130 MOS mixer converts RF to the existing 455 kHz IF chain and recovers the selected audio tone. This demonstrates a useful **controlled operating point**, not a complete receiver specification. The real oscillator, RF preselector, gain control, bias hardening and physical passive implementation remain open.

## Nominal single-station result

At TT, 27 °C, 1.8 V, with a 30 µV-peak 1 MHz RF carrier, 50% modulation at 1 kHz, and a 1.455 MHz controlled LO:

| Measurement | Result, reference profile |
|---|---:|
| Loaded mixer 455 kHz amplitude | {nominal['mixer_if_peak_v']*1e6:.3f} µV peak |
| Loaded mixer voltage conversion | {c['loaded_mixer_voltage_conversion_db']:.3f} dB |
| Filtered IF carrier | {nominal['filtered_if_peak_v']*1e6:.3f} µV peak |
| Recovered 1 kHz audio | {nominal['audio_peak_v']*1000:.3f} mV peak |
| Audio DC bias, 100 kΩ load | {nominal['audio_dc_v']:.4f} V |
| Audio harmonics 2–5 / fundamental (THD estimate) | {nominal['harmonic_ratio_2_to_5_percent']:.3f}% |
| Average current from chip VDD source | {nominal['supply_average_a']*1e6:.2f} µA |

The current excludes power delivered by the ideal external LO generator and is not a full receiver power estimate. The harmonic ratio is a limited harmonics-2-through-5 measurement, not THD+N. Transient noise is absent. Reference results are used for the main numbers and three-station plots; the separately saved fine run checks numerical convergence and supplies the single-station plot.

## Three stations, three LO selections

All three RF carriers remain at 30 µV peak and 50% modulation. Only the LO changes.

| Selected RF (kHz) | LO (kHz) | Selected audio (kHz) | Audio (mV peak) | Other station-tone bins relative to selected tone |
|---:|---:|---:|---:|---|
{chr(10).join(rows)}

![RF, mixer and filtered IF spectra](results/three_wanted/spectra.svg)

![Recovered tone and audio spectrum](results/three_wanted/audio.svg)

Also inspect the [980 kHz station](results/three_low/audio.svg), [1020 kHz station](results/three_high/audio.svg), and [selection comparison](results/station_selection.svg). The plotted amplitudes are absolute dB relative to 1 µV peak; CSV/JSON values are peak volts. The green IF region marks 450–460 kHz for orientation, not a newly measured filter mask.

Residual audio bins include nonlinear products as well as leaked modulation. These numbers are not a guaranteed adjacent-channel rejection specification. The test has 20 kHz carrier spacing, equal-strength stations, no antenna filter and no AGC; 9/10 kHz adjacent channels and stronger blockers remain later checks. The 1 MHz selection also has {selected[1]['audio_20khz_peak_v']*1000:.3f} mV peak at the 20 kHz station-spacing beat ({selected[1]['audio_20khz_relative_db']:.1f} dBc), visible as small ripples on the audio waveform. Very low other-station audio-tone bins do not mean all interference has vanished; final audio filtering also needs evaluation.

The very low apparent background in these deterministic spectra is numerical interpolation/integration residue, not simulated device noise. Only the selected spectral amplitudes have the convergence checks below; the plots do not establish a receiver noise floor or wideband spur mask.

## Controls and RF-band endpoints

| Case | Profile | Test RF (kHz) | LO (kHz) | 1 kHz audio (mV peak) |
|---|---|---:|---:|---:|
{chr(10).join(controls)}

No-RF and LO-off cases test that the wanted tone requires both inputs. Small computed residuals are numerical residues, not measured noise floor. In the **image case**, a 1910 kHz station passes at the same 1455 kHz LO: the desired image-rejection function is missing until the antenna preselector is designed. The 530 and 1800 kHz cases show two controlled conversion points; they do not demonstrate continuous tuning or dual-gang tracking.

Functional regression: **{sum(x['pass'] for x in functional.values())}/{len(functional)} cases pass**. Active cases require at least 5 mV recovered audio and 10 µV at the translated mixer carrier; three-station cases also require the selected tone to exceed the other station-tone bins by 20 dB. Negative controls require less than 1 µV wanted-tone output. These are modest experiment checks, not receiver-grade acceptance criteria; exact outcomes are in [functional_validation.json](results/functional_validation.json).

## Supply, process and input-level screens

These exploratory quick runs vary one condition at a time. They are not a full PVT/mismatch matrix and they do not all meet an audio-quality specification.

| Variation | Mixer IF (µV peak) | Audio (mV peak) | Harmonics 2–5 (%) | Audio DC (V) |
|---|---:|---:|---:|---:|
{chr(10).join(screen_rows)}

`vdd_low/high` are 1.71/1.89 V; `ss/ff` are MOS process corners; `cold/hot` are −20/85 °C at TT; `input_10u/60u` change the single RF carrier; `lo_80percent` drives the LO pin to 0.8 × VDD. Exact parameters and detector swing limits are in [screens.json](results/screens.json). The approximate rail flag is diagnostic only; a false flag does not establish linearity.

**The original concern is confirmed: gain and bias need improvement before the next major integration step.** The mixer conversion is comparatively steady in these screens while the accumulated IF/detector/audio response changes significantly. This points to the inherited chain as a major limitation, but does not prove the mixer is fully robust. A weaker nominal input alone is not a fix: low detector drive can also produce distortion. Next work should address gain range, detector bias/headroom and realistic PDK passives, then preserve these tests as regressions.

The high-supply case was repeated at the finer reference timestep: harmonics 2–5 were {limit['reference_harmonic_percent']:.2f}%, versus {limit['quick_harmonic_percent']:.2f}% in the quick screen. Its numerical comparison **{'passed' if limit['comparison']['pass'] else 'FAILED'}**. See [limit_confirmation.json](results/limit_confirmation.json).

## Numerical checks and runtime

Each amplitude comparison below uses the same transistor circuit and stimulus. The acceptance bounds are 0.15 dB for wanted audio/mixer-IF/filtered-IF amplitudes and 0.2 percentage points for the harmonics ratio. These are numerical consistency bounds, not receiver performance requirements.

The first 2.5 ns run with default solver tolerances reported about 1.45% distortion, disagreeing with the approximately 1.06% coarser results. Tightening the solver tolerances resolved that discrepancy; the validation threshold was not relaxed. `fine` now combines the smaller timestep with stricter tolerances, and `precision` checks those tolerances at the quick timestep. An independent Gear-method diagnostic also approaches the same result as its timestep decreases. [solver_investigation.json](results/solver_investigation.json) retains that evidence. The everyday quick profile remains a faster approximation validated for these particular stimuli.

| Case | Comparison | Largest amplitude difference (dB) | Harmonic-ratio difference (percentage points) | Result |
|---|---|---:|---:|---|
{chr(10).join(checks)}

Native Xschem/ngspice GUI FFT validation: **{'pass' if gui['pass'] else 'FAIL'}**, maximum RF/mixer/IF amplitude difference {gui['rf_mixer_if_max_difference_db']:.6g} dB and audio-line difference {gui['audio_lines_max_difference_db']:.6g} dB relative to the Python analysis of the same trace. Independent integration on adaptive timestamps also cross-checks the mixer/IF amplitudes; a tone fit checks audio. Unweighted fits alone are unsuitable for the tiny mixer IF in the presence of large LO feedthrough because adaptive sampling concentrates points around LO edges.

Observed nominal simulator times on the execution host: quick **{quick['provenance']['simulator_elapsed_seconds']:.1f} s**, reference **{nominal['provenance']['simulator_elapsed_seconds']:.1f} s**, fine **{fine['provenance']['simulator_elapsed_seconds']:.1f} s**. These are recorded run times, not a controlled machine benchmark; VM performance varies. The mixer adds LO-edge breakpoints, so Stage 01's larger speedup is not assumed. Use saved plots and `--reuse`; rerun the full validation only after material circuit/stimulus changes.

## Reproducibility and scope

The committed SPICE is generated from the actual editable hierarchy. Shared IF/detector/transformer subcircuits and original parameters are checked against Stage 01. The six pad paths and all added active devices are inside IC1. Xschem netlist comparison and the unit suite guard the schematic boundary and switching topology.

Published results use ngspice 44.2 and unmodified upstream SKY130 MOS models at `f62031a1be9aefe902d6d54cddd6f59b57627436`. JSON records the inputs, solver profile, source fingerprint, simulator/model versions and run timing. Raw traces stay in ignored local `build/stage02/`; rerun commands and model setup are in [running.md](running.md).

The R/C elements intended for silicon are still ideal placeholders. These results contain no extracted layout, Monte Carlo mismatch, transient noise, certified shuttle pad model, oscillator or RF tank tracking. They support proceeding to gain/bias hardening, not directly to tapeout.
'''
    (sim.ROOT/'docs/stage02/results.md').write_text(text)
    sim.plt.rcParams.update({'svg.fonttype': 'none', 'svg.hashsalt': 'receiver-stage02'})
    fig, axes = sim.plt.subplots(3, 1, figsize=(9, 8), layout='constrained')
    for ax, r in zip(axes, selected):
        name=r['selected_station']
        data=sim.np.loadtxt(sim.OUT/f'three_{name}/audio_spectrum.csv', delimiter=',', skiprows=1)
        keep=data[:, 0]<=10000
        ax.stem(data[keep, 0]/1000, data[keep, 1]*1000, basefmt=' ')
        ax.set(xlabel='Audio frequency (kHz)', ylabel='mV peak',
               title=f"RF {r['signals']['FC_'+name.upper()]/1000:g} kHz, LO {r['signals']['FLO']/1000:g} kHz")
        ax.grid(alpha=.25)
    fig.savefig(sim.OUT/'station_selection.svg', metadata={'Date':None})
    sim.plt.close(fig)
    print('Wrote docs/stage02/results.md and station_selection.svg')


if __name__ == '__main__':
    main()
