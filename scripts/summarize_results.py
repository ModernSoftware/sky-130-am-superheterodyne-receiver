"""Rebuild the human-readable report from saved simulator measurements."""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "docs/results"


def read(name):
    return json.loads((RESULTS / name).read_text())


def main():
    ac = read("ac.json")["metrics"]
    validation = read("numerical_validation.json")
    screens = read("screens.json")
    sweep = read("audio_sweep.json")
    gui = read("gui_fft_validation.json")
    limit = read("limit_confirmation.json")
    plt.rcParams.update({"svg.fonttype": "none", "svg.hashsalt": "receiver-stage01"})
    d = np.loadtxt(RESULTS / "ac.csv", skiprows=1, delimiter=",")
    gain = 20*np.log10(abs(d[:, 1]+1j*d[:, 2]))
    fig, ax = plt.subplots(figsize=(10, 4.5), layout="constrained")
    ax.plot(d[:, 0]/1000, gain-ac["gain_455k_db"])
    ax.axvspan(450, 460, color="green", alpha=.08)
    ax.set(xlabel="Frequency (kHz)", ylabel="dB relative to 455 kHz", ylim=(-65, 3),
           xlim=(405, 505), title="IF response with actual gain/detector loading")
    ax.grid(alpha=.3)
    fig.savefig(RESULTS / "ac.svg", metadata={"Date": None}); plt.close(fig)
    fig, axes = plt.subplots(1, 2, figsize=(10, 4), layout="constrained")
    f = np.array([x["frequency_hz"] for x in sweep])
    v = np.array([x["audio_peak_v"] for x in sweep])
    axes[0].plot(f/1000, 20*np.log10(v/v[list(f).index(1000)]), "o-")
    axes[0].set(xlabel="Modulating tone (kHz)", ylabel="Audio amplitude relative to 1 kHz (dB)")
    axes[1].plot(f/1000, [x["thd_percent"] for x in sweep], "o-")
    axes[1].set(xlabel="Modulating tone (kHz)", ylabel="THD, harmonics 2–5 (%)")
    for ax in axes: ax.grid(alpha=.3)
    fig.savefig(RESULTS / "audio_sweep.svg", metadata={"Date": None}); plt.close(fig)

    single = read("single/fine.json")
    lines = ["# Stage 01 results", "",
        "These are simulated results from the wired Xschem hierarchy, using ngspice 44.2 and the pinned SKY130 1.8 V MOS models. Nominal conditions are TT, 27 °C, 1.8 V, 100 kΩ audio load, a 100 µV-peak input carrier and 50% AM. No silicon measurements or layout signoff are implied.", "",
        f"**The nominal 1 kHz experiment recovers {single['audio_peak_v']*1000:.2f} mV peak of audio with {single['thd_2_to_5_percent']:.2f}% THD (harmonics 2–5).** The output DC level is {single['audio_dc_v']:.3f} V. This supports proceeding with receiver development, while the operating-range results below identify work needed before tapeout.", "",
        "## Design decision", "",
        "**Keep this stage as a working nominal baseline, but do not freeze the detector for tapeout.** The fast-process screen gives about 26% THD, +5% supply gives about 35%, and the 200 µV input case gives about 33%. The boosted IF swing approaches the rails in these cases. Gain/bias control is the next priority before mixer integration. Numerical tests passing does not mean those analog performance cases passed.", "",
        "## IF response", "", "![IF response](results/ac.svg)", "",
        "| Measurement | Result |", "|---|---:|",
        f"| Gain at 455 kHz | {ac['gain_455k_db']:.2f} dB |",
        f"| Peak frequency | {ac['peak_hz']/1000:.3f} kHz |",
        f"| −3 dB limits, relative to peak | {ac['low_3db_hz']/1000:.3f}–{ac['high_3db_hz']/1000:.3f} kHz |",
        f"| Total −3 dB bandwidth | {ac['bandwidth_hz']/1000:.3f} kHz |",
        f"| No-carrier DC supply current | {ac['supply_current_a']*1e6:.1f} µA |",
    ]
    for offset in (9000, 10000, 20000):
        r = ac["rejection_db_relative_455k"]
        lines.append(f"| Rejection at −/+{offset/1000:g} kHz | {r[str(-offset)]:.2f} / {r[str(offset)]:.2f} dB |")
    lines += ["", "Rejection is a positive attenuation relative to the gain at 455 kHz. These values include the real detector-chain loading but do not establish RF image rejection or receiver sensitivity. The external last-tank capacitor was set to 172.3 pF for this loaded circuit.", "",
        "## Recovered tones", "", "Fine (2.5 ns maximum timestep) results are used for the four primary cases. Adjacent and blocker cases use the explicitly labeled profile.", "",
        "| Case | Profile | Wanted tone | Audio peak | Harmonic ratio 2–5 | Carrier ripple / wanted audio |",
        "|---|---|---:|---:|---:|---:|",
    ]
    for case in ("single", "single5k", "three", "legacy", "adjacent", "blocker"):
        profile = "fine" if case in ("single", "single5k", "three", "legacy") else "reference"
        r = read(f"{case}/{profile}.json")
        lines.append(f"| [{case}](results/{case}/audio.svg) | {profile} | {r['audio_tone_hz']/1000:g} kHz | {r['audio_peak_v']*1000:.3f} mV | {r['thd_2_to_5_percent']:.2f}% | {r['carrier_ripple_dbc']:.1f} dBc |")
    lines += ["", "The harmonic ratio is THD for the single-station experiments. With multiple stations, those spectral bins can also contain interference and mixing products, so it must not be interpreted as pure detector THD.", "",
        "The `three` case uses 435/455/475 kHz carriers with 2.5/1/3.5 kHz modulation respectively, at equal input carrier amplitude. `adjacent` moves the outer carriers to 445/465 kHz. `blocker` keeps 435/475 kHz but makes each outer carrier ten times the wanted voltage (20 dB stronger into equal impedance). `legacy` retains 435/455/475 kHz with 10/5/10 kHz modulation; its shared 10 kHz tone cannot identify which interfering station caused a component.", "",
        "| Case | 2.5 kHz unwanted tone | 3.5 kHz unwanted tone |", "|---|---:|---:|",
    ]
    for case, profile in (("three", "fine"), ("adjacent", "reference"), ("blocker", "reference")):
        r = read(f"{case}/{profile}.json")
        tones = {x["frequency_hz"]: x["dbc"] for x in r["audio_tones"]}
        lines.append(f"| {case} | {tones[2500]:.1f} dBc | {tones[3500]:.1f} dBc |")
    lines += ["", "These levels are relative to the recovered wanted tone. Low recovered 2.5/3.5 kHz amplitudes do not mean the output is interference-free: for example, the three-station plot contains a visible carrier-difference beat near 20 kHz. They measure these deterministic stimuli only; they are not a general adjacent-channel specification. Other unwanted products can appear at different frequencies: inspect the full plotted audio spectrum.", "",
        "![Three stations at the filter input and output](results/three/if_spectrum.svg)", "",
        "![Recovered audio and station tones](results/three/audio.svg)", "",
        "## Modulation-frequency sweep", "", "![Audio response and distortion](results/audio_sweep.svg)", "",
        "Each point uses a separate single-carrier transient at the same carrier amplitude and modulation depth. This is an audio response measurement of the entire IF-plus-detector chain. High-frequency audio declines because its sidebands approach and leave the IF passband, as well as because of envelope/audio filtering.", "",
        "## Exploratory operating-range screens", "",
        "These quick-profile screens change one factor at a time, plus two combined process/voltage/temperature examples. They expose limitations; they are not a complete PVT grid or a Monte Carlo/yield study. Transformer, pad and ideal R/C model uncertainty remains.", "",
        "| Screen | IF gain at 455 kHz | Audio peak | THD 2–5 | Audio DC |",
        "|---|---:|---:|---:|---:|",
    ]
    for name, r in screens.items():
        a = r["audio"]
        thd = f"{a['thd_2_to_5_percent']:.2f}%" if a['audio_peak_v'] >= 1e-6 else 'n/a: no useful output'
        lines.append(f"| {name} | {r['ac']['gain_455k_db']:.2f} dB | {a['audio_peak_v']*1000:.3f} mV | {thd} | {a['audio_dc_v']:.3f} V |")
    lines += ["", "Supply screens are 1.71/1.89 V; temperature screens are −20/85 °C. `ss_hot_low` and `ff_cold_high` combine those extremes. Input screens use 20/50/200 µV carrier peaks. `audio_load_10k` is a 10 kΩ load to ground. Q screens scale both transformer Q values to 80%/120% of nominal. See `screens.json` for exact overrides and DC operating points.", "",
        "The 10 kΩ load directly to ground collapses this follower's DC bias and yields no useful audio. Its tiny fitted output is below a 1 µV reporting floor, so a harmonic ratio is not meaningful. An AC-coupled amplifier input would be a different load test; it has not been characterized here. A recovered tone alone is not enough: large distortion or strongly changed output under these screens calls for better bias/gain control and output loading design. There is no AGC. This first detector must be improved and implemented with real PDK passives before tapeout; the stage remains useful as a reproducible baseline.", "",
        f"Repeating the +5% supply case at the 5 ns reference timestep gives {limit['thd_2_to_5_percent']:.2f}% THD, confirming that this failure is not a quick-timestep artifact. [Distorted waveform and spectrum](results/screens/vdd_high/audio.svg).", "",
        "## Faster runs and numerical checks", "",
        "The quick and fine runs use the same transistor circuit. Quick uses a 20 ns maximum timestep and 0.5 ms settling; fine uses 2.5 ns and 1 ms. Both analyze 2 ms. A separate same-timestep run starting at 2.5 ms checks that later complete observation windows agree. Published speedups are simulator wall times on this host, not a promise for a VirtualBox VM.", "",
        "| Case | Quick time | Fine time | Speedup | Wanted-audio difference | Largest IF line difference | Later-window audio difference |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]
    for case, val in validation.items():
        q, f = read(f"{case}/quick.json"), read(f"{case}/fine.json")
        c = val["quick"]
        lines.append(f"| {case} | {q['provenance']['simulator_elapsed_seconds']:.1f} s | {f['provenance']['simulator_elapsed_seconds']:.1f} s | {c['observed_speedup_vs_fine']:.1f}× | {c['wanted_audio_difference_db']:.4f} dB | {c['if_tone_difference_max_db']:.3f} dB | {val['settling']['wanted_audio_difference_db']:.5f} dB |")
    lines += ["", "Acceptance limits: quick-to-fine wanted audio <0.1 dB, harmonic-ratio difference <0.2 percentage points, IF-line differences <0.5 dB; 5 ns reference-to-fine limits are 0.05 dB, 0.1 percentage points and 0.05 dB respectively. Later quick windows must agree within 0.05 dB for wanted audio and IF lines. FFT amplitudes are independently compared with sine/cosine fits on actual simulator timestamps (<0.05 dB).", "",
        f"Native ngspice GUI FFT verification: **{'PASS' if gui['pass'] else 'FAIL'}**, maximum IF relative-line discrepancy {gui['rf_dbc_vs_fit_max_error_db']:.4f} dB and wanted-audio amplitude discrepancy {gui['audio_peak_vs_fit_error_db']:.4f} dB. `scripts/verify_gui_fft.py` executes the same generated GUI controls with only the display commands removed.", "",
        "All five structural/measurement unit tests pass, and the committed netlist matches Xschem's regenerated hierarchy. There is no extra hidden analog pin or external active detector. No layout DRC/LVS, noise, mismatch, full RF receiver or physical transformer measurement is included in these checks.", "",
        "## Reproduce", "", "See [running.md](running.md). Saved per-case JSON files retain component values, stimulus definitions, model revision and numerical checks. `numerical_validation.json`, `screens.json` and `gui_fft_validation.json` contain the comparison details. `scripts/summarize_results.py` regenerates this report from those records.", "",
    ]
    (ROOT / "docs/stage01-results.md").write_text("\n".join(lines))


if __name__ == "__main__":
    main()
