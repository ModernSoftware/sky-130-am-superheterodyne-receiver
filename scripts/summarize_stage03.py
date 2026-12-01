"""Summarize completed measurements, including failed and diagnostic runs."""
import json
from pathlib import Path
from check_stage02 import compare
import run_stage03 as sim


def functional(r):
    """Engineering screens chosen for this experiment, not receiver standards."""
    active = [n for n in sim.STATIONS if r['signals']['A_'+n] > 0]
    if not active or r['signals']['LO_LEVEL'] == 0:
        band = r.get('audio_band_500_to_20000_hz', {})
        value = band.get('largest_bin_peak_v')
        return {'pass': bool(r['numerical_checks_pass'] and value is not None and value < 1e-6),
                'criterion': 'Every 500 Hz FFT bin from 500 Hz to 20 kHz < 1 µV peak; numerical consistency passes',
                'largest_audio_bin_v': value}
    passed = r['numerical_checks_pass'] and r['audio_peak_v'] > 1e-4
    criterion = 'Selected audio > 100 µV peak; numerical consistency passes'
    if len(active) > 1:
        other_frequencies = {r['signals']['FM_'+n] for n in active} - {r['audio_tone_hz']}
        unwanted = max(x['peak_v'] for x in r['audio_lines'] if x['frequency_hz'] in other_frequencies)
        passed = passed and r['audio_peak_v'] > 10*unwanted
        criterion += '; selected tone > 20 dB above the other station-tone bins'
    else:
        thd = r['harmonic_ratio_2_to_5_percent']
        passed = passed and thd is not None and thd < 5
        criterion += '; THD2..5 < 5%'
    return {'pass': bool(passed), 'criterion': criterion}


def main():
    records = {}
    for file in sorted(sim.OUT.rglob('*.json')):
        r = json.loads(file.read_text())
        if not isinstance(r, dict) or 'audio_tone_hz' not in r:
            continue
        records[str(file.relative_to(sim.OUT))] = r
    rows = []
    for path, r in records.items():
        rows.append({'file': path, 'profile': r['profile'],
                     'measurement_consistent': r['numerical_checks_pass'],
                     'functional_screen': functional(r),
                     'tone_hz': r['audio_tone_hz'], 'audio_mv_peak': 1000*r['audio_peak_v'],
                     'dc_v': r['audio_dc_v'], 'thd_2_to_5_percent': r['harmonic_ratio_2_to_5_percent'],
                     'current_ua': 1e6*r['supply_average_a'],
                     'runtime_s': r['provenance']['simulator_elapsed_seconds']})
    sim.dump(sim.OUT/'summary.json', rows)
    comparisons = {}
    for name, a, b in [
        ('nominal_quick_vs_reference', 'single_wanted/quick.json', 'single_wanted/reference.json'),
        ('nominal_quick_vs_precision', 'single_wanted/quick.json', 'nominal_precision/precision.json'),
    ]:
        if a in records and b in records:
            comparisons[name] = compare(records[a], records[b])
    sim.dump(sim.OUT/'numerical_summary.json', comparisons)
    md = ['# Stage 03 recorded measurements', '',
          'These are schematic-level simulations using pinned SKY130 MOS and physical passive models. They are not silicon measurements. Missing cases are not implied to pass. The functional screens below are chosen project checks, not AM receiver standards.', '',
          '| Case / profile | Audio bin (Hz) | Audio (mV peak) | Audio DC (V) | Harmonics 2–5 (%) | Supply (µA) | Screen |',
          '|---|---:|---:|---:|---:|---:|---|']
    for row in rows:
        thd = '—' if row['thd_2_to_5_percent'] is None else f"{row['thd_2_to_5_percent']:.3f}"
        status = 'pass' if row['functional_screen']['pass'] else '**FAIL**'
        if not row['measurement_consistent']:
            status += '; FFT/fit disagree'
        path = row['file']
        md.append(f"| [{path.removesuffix('.json')}](results/{path}) | {row['tone_hz']:g} | {row['audio_mv_peak']:.4f} | {row['dc_v']:.4f} | {thd} | {row['current_ua']:.1f} | {status} |")
    md += ['', 'The harmonic ratio is THD2..5 only for single-tone reception. With several stations present, harmonics and other tones can share bins. Without RF or LO it is merely a ratio of residual bins, **not distortion of a recovered tone**. The no-input screen examines all 500–20,000 Hz bins, not just 1 kHz. FFT/fit agreement checks analysis consistency; it does not establish circuit or numerical convergence.', '',
           '## Numerical comparisons', '',
           'Quick uses a 20 ns maximum timestep and a 0.5 ms settling interval. Reference uses 5 ns and 1 ms, followed by the same 2 ms analysis window. Precision uses the quick timing with reltol=1e-5, vntol=1e-8, abstol=1e-14 and chgtol=1e-16. Gear diagnostic profiles change the integration method. Actual ngspice timesteps are adaptive. Comparison limits are <0.15 dB change in audio/mixer/IF amplitudes and <0.2 percentage points change in the harmonic ratio.']
    for name, result in comparisons.items():
        md += ['', f'- **{name}**: '+json.dumps(result)]
    md += ['', '## Interpretation and limits', '',
           'The current schematic includes linear-path isolation and uses the two limiter phases directly. The earlier unisolated circuit and its failed no-input traces are retained under [diagnostics](diagnostics/README.md); do not mix those operating-point numbers with this table.', '',
           'Gain is still not regulated across supply/process. The linked screens must be interpreted individually; the design has no AGC. The MOS corner screens retain typical R/C and zero mismatch. Distortion improvement at a selected operating point does not establish sensitivity or strong-signal tolerance.', '',
           'Three-station tests use equal carrier amplitudes of 30 µV peak and 20 kHz carrier spacing. They are not a 9/10 kHz adjacent-channel test. Their unwanted recovered tone bins measure this specific experiment, not rejection of arbitrarily strong adjacent stations. Thermal/flicker noise is not included in these transient runs.', '',
           'Both revisions produced no-input residuals under loose default tolerances. The original unisolated circuit also showed activity in an isolated DC-input test at strict tolerances. The revised isolated DC-input test was quiet, but the complete receiver needs independent strict-tolerance controls. See [validation status](validation.md) for the current disposition; do not interpret a failed no-input FFT bin as a received tone.', '',
           'The 10 kΩ load is after the modeled 500 Ω analog path. The audio output is for an external amplifier, not a speaker. [Buffer-only checks](results/audio_buffer_validation.json) cover DC tracking, phase margin and input steps under different loads; they do not simulate dynamically switched loads.', '',
           'Each JSON contains the complete settings, model provenance and runtime. Runtime describes this host and its concurrent workload, not a VM guarantee. [Selective-vector verification](results/save_validation.json) confirms identical short-run traces when ngspice saves only measurement vectors; this reduces storage/memory, not transistor calculation complexity. `--reuse` avoids identical completed reruns.', '',
           'See [design and area](design.md) and [reproduction commands](running.md).']
    (sim.ROOT/'docs/stage03/results.md').write_text('\n'.join(md)+'\n')
    print(f'Summarized {len(rows)} recorded runs; {sum(x["functional_screen"]["pass"] for x in rows)} pass the chosen functional screen.')


if __name__ == '__main__':
    main()
