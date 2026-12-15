"""Review 05E receiver measurements. Only --sweep invokes the simulator."""
import argparse
from itertools import product
import json
from pathlib import Path
import shutil
import wave

import numpy as np

import area_stage03
import check_stage05b as board
from plot_stage05e_receiver import plot_trajectory
from plot_stage05b import plt, save, NAVY, COPPER, TEAL
import run_stage05e_receiver as sim

DOCS = sim.bench.ROOT / "docs/stage05e/receiver"
OUT = sim.WORK / "review"
NEIGHBORS = ("minus10", "minus9", "plus9", "plus10")
TRIAL_CASES = ("nominal", "strong", "cold_strong", "three_low", "plus9", "mid9")
CASES = {
    "weak": "--emf-uv 0.06",
    "nominal": "",
    "strong": "--emf-uv 6 --delay-ms 4",
    "three_low": "--case three_low",
    "minus10": "--case adjacent --spacing-khz -10",
    "minus9": "--case adjacent --spacing-khz -9",
    "plus9": "--case adjacent --spacing-khz 9",
    "plus10": "--case adjacent --spacing-khz 10",
    "blocker": "--case blocker",
    "mid9": "--case adjacent --spacing-khz 9 --interferer-db 10",
    "hot9": "--case adjacent --spacing-khz 9 --interferer-db 20",
    "hot_minus9": "--case adjacent --spacing-khz -9 --interferer-db 20",
    "cold_strong": "--emf-uv 6 --delay-ms 4 --temp -20",
    "hot": "--temp 85",
    "fast_high": "--corner ff --vdd 1.89",
    "slow_low": "--corner ss --vdd 1.71",
}


def collect(name, options=(), *, gui=False, trial=False):
    """Store a portable record from a verified simulation, including failed screens."""
    flags = ["--trial-filter"] if trial else []
    args = sim.arguments([*CASES[name].split(), *options, *flags, "--read-gui" if gui else "--reuse"])
    work, path, meta, stop, receiver = sim.simulate(args)
    record = sim.measure(work, path, meta, stop, receiver, args)
    folder = OUT / ("trial" if trial else "measurements")
    folder.mkdir(parents=True, exist_ok=True)
    if not trial and name in ("strong", "cold_strong"):
        shutil.copyfile(work / "trajectory.csv", folder / f"{name}.csv")
    sim.bench.dump(folder / f"{name}.json", record)


def validate(name, r, *, trial=False):
    """Check one full receiver record, including records from the Xschem GUI."""
    def same_values(saved, expected):
        return saved.keys() == expected.keys() and all(
            np.isclose(saved[k], v, atol=0, rtol=1e-12) for k, v in expected.items())

    args = sim.arguments(CASES[name].split())
    p, signals, station = sim.radio.rf.settings(args)
    p.update(sim.radio.board.CONFIG)
    p.update(sim.radio.selectivity.overrides(False))
    if trial:
        p.update(sim.TRIAL_FILTER)
    if (r["variant"] != "agc_s5e" or r["selected"] != station or r["case"] != args.case
            or r.get("trial_filter") != (sim.TRIAL_FILTER if trial else None)
            or not same_values(r["signals"], signals) or not same_values(r["params"], p)
            or r["corner"] != args.corner
            or r["profile"] != args.profile or r["window_start_ms"] != 1.5+args.delay_ms):
        raise ValueError(f"Unexpected configuration for {name}")


def read(folder, *, trial=False, names=None):
    """Reject stale 05D data and mislabelled cases before comparing their performance."""
    if names is None:
        names = TRIAL_CASES if trial else CASES
    records = {}
    for name in names:
        r = json.loads((folder / f"{name}.json").read_text())
        validate(name, r, trial=trial)
        records[name] = r
    return records


def approved(r):
    return r["pass"] and r.get("meets_target", True)


def endpoints(records, rtol, ctol):
    """Project measured pad bins through each of 256 external RC combinations."""
    cold = np.asarray(records["cold_strong"]["raw_audio"]["peaks_v_500hz_to_20khz"])
    adjacent = np.asarray(records["plus9"]["raw_audio"]["peaks_v_500hz_to_20khz"])
    bounds = []
    for signs in product((-1, 1), repeat=len(board.RC)):
        p = records["cold_strong"]["params"].copy()
        for name, sign in zip(board.RC, signs):
            p[name] *= 1 + sign*(rtol if name.startswith("R") else ctol)
        pad, out = board.transfer(board.BINS, p)
        gain = abs(out/pad)  # Each recorded spectrum already includes the loaded pad.
        y = cold*gain
        distortion = 100*np.linalg.norm(y[3:10:2])/y[1]
        z = adjacent*gain
        margin = 20*np.log10(z[1]/np.max(np.delete(z, 1)))
        bounds.append([distortion, margin, 20*np.log10(gain[7]/gain[1])])
    return np.min(bounds, axis=0), np.max(bounds, axis=0)


def compare_boards(reference, trial):
    print("\nComplete receiver with the trial board capacitors")
    print("                Tone (mV pk) ref / trial    H2–H5 (%) or margin (dB)     trial")
    for name in TRIAL_CASES:
        base, test = reference[name], trial[name]
        if (base["simulation"]["models"] != test["simulation"]["models"]
                or base["simulation"]["ngspice"] != test["simulation"]["ngspice"]):
            raise ValueError(f"Different models or simulator for {name}")
        audio = [r["audio"] for r in (base, test)]
        u, v = [a["stations"][base["selected"]]["audio_peak_v"] * 1e3 for a in audio]
        if "strongest_other" in audio[0]:
            x, y = [a["strongest_other"]["below_selected_db"] for a in audio]
            unit = "dB"
        else:
            x, y = [a["harmonic_ratio_percent"] for a in audio]
            unit = "%"
        print(f'{name:14}   {u:7.3f} / {v:7.3f}          {x:7.2f} / {y:7.2f} {unit:2}     '
              f'{"pass" if approved(test) else "miss"}')
    print("\nTrial board only, projected from fixed pad spectra at 256 RC endpoints per tolerance set")
    for rt, ct in ((.01, .05), (.001, .01)):
        lo, hi = endpoints(trial, rt, ct)
        print(f'R ±{rt*100:g}%, C ±{ct*100:g}%   cold H2–H5 {lo[0]:.2f}–{hi[0]:.2f}%   '
              f'+9 kHz margin {lo[1]:.2f}–{hi[1]:.2f} dB   '
              f'4 kHz vs 1 kHz {lo[2]:+.2f} to {hi[2]:+.2f} dB')


def summary(records):
    print("Full receiver     window (ms)    tone (mV pk)    H2–H5 or margin     LO error    target")
    for label, r in records.items():
        for key in (["reference_window", None] if "reference_window" in r else [None]):
            window = r[key] if key else r
            a = window["audio"]
            start = window["window_start_ms"]
            line = a["stations"][r["selected"]]
            if "strongest_other" in a:
                metric = f'{a["strongest_other"]["below_selected_db"]:.2f} dB'
            else:
                metric = f'{a["harmonic_ratio_percent"]:.2f}%'
            error = window["mean_lo_hz"] - r["params"]["FTARGET"]
            print(f'{label:15}   {start:.1f}–{start+2:.1f}     {line["audio_peak_v"]*1e3:10.3f}'
                  f'        {metric:>9}      {error:+8.1f} Hz    {"pass" if approved(window) else "miss"}')
    print("\n6 µV signal     H2–H5 in the IF envelope and recovered audio (%)")
    print("                 IF_OUT     isolated       pad     filtered")
    for name in ("strong", "cold_strong"):
        r = records[name]
        print(f'{name:15} {r["agc"]["if_out"]["h2_h5_percent"]:7.2f}'
              f' {r["agc"]["isolated"]["h2_h5_percent"]:12.2f}'
              f' {r["raw_audio"]["harmonic_ratio_percent"]:9.2f}'
              f' {r["audio"]["harmonic_ratio_percent"]:11.2f}')
    print("\nWanted over neighbor (dB)     RF gate    mixer    IF_OUT    audio tones")
    for name in (*NEIGHBORS, "mid9", "hot_minus9", "hot9", "blocker"):
        r = records[name]
        lines = r["audio"]["stations"]
        margins = [20*np.log10(source["WANTED"][key] / source["HIGH"][key])
                   for source, key in ((r["rf"], "gate_peak_v"), (lines, "mixer_peak_v"),
                                       (lines, "filtered_peak_v"), (lines, "audio_peak_v"))]
        print(f'{name:26} {margins[0]:10.2f} {margins[1]:8.2f} {margins[2]:9.2f} {margins[3]:14.2f}')
    rows = area_stage03.inventory(sim.BASE.read_text(), records["nominal"]["params"],
                                  "receiver_stage05e_core")
    report = area_stage03.report(rows)
    print(f'Core planning estimate {report["planning_area_um2"]:,.0f} µm², '
          f'{report["remaining_four_tile_planning_area_um2"]:,.0f} µm² left before placement')
    print("Final misses", ", ".join(k for k, r in records.items() if not approved(r)) or "none")


def selection_plot(records, path):
    """Show how the board filter changes the largest residual on either side."""
    fig, (left, right) = plt.subplots(1, 2, figsize=(11.2, 4.9), layout="constrained",
                                      sharey=True)
    fig.suptitle("Stage 05E     /     Wanted tone above the largest other audio line",
                 fontsize=14, color=NAVY, weight="bold")
    for ax, keys, title in ((left, NEIGHBORS, "Equal carrier amplitudes"),
                            (right, ("hot_minus9", "mid9", "hot9", "blocker"), "Stronger neighbor")):
        rs = [records[name] for name in keys]
        ticks = []
        for r in rs:
            s = r["signals"]
            offset = (s["FC_HIGH"]-s["FC_WANTED"])/1000
            level = 20*np.log10(s["A_HIGH"]/s["A_WANTED"])
            ticks.append(f"{offset:+g} kHz" + (f"\n+{level:.0f} dB" if level else ""))
        x = np.arange(len(keys))
        for i, (label, key, color) in enumerate((("Pad", "raw_audio", COPPER),
                                                ("Filtered", "audio", TEAL))):
            values = [r[key]["strongest_other"]["below_selected_db"] for r in rs]
            bars = ax.bar(x+(i-.5)*.4, values, .37, color=color, label=label)
            ax.bar_label(bars, fmt="%.1f", fontsize=9, padding=3)
        ax.axhline(0, color=NAVY, lw=1)
        ax.set_title(title, loc="left", color=NAVY, weight="bold", fontsize=12)
        ax.set_xticks(x, ticks)
        ax.set_xlabel("Neighbor offset" if ax is left else "Offset and carrier advantage")
        ax.margins(y=.24)
    left.set_ylabel("Audio margin (dB)")
    left.legend(ncol=2, loc="upper center", frameon=False)
    save(fig, path)


def listen(records, path):
    """Repeat 2 ms of measured, band-limited audio. Keep a common gain on all three clips."""
    rate = 48000
    n = rate//500
    clips = []
    for name in ("nominal", "plus9", "hot9"):
        a = records[name]["audio"]
        peaks = np.asarray(a["peaks_v_500hz_to_20khz"])
        phases = np.asarray(a["phase_rad_500hz_to_20khz"])
        if (peaks.shape != (40,) or phases.shape != (40,) or (peaks < 0).any()
                or not np.isfinite(peaks + phases).all()):
            raise ValueError("Expected 40 complex audio bins")
        z = np.zeros(n//2+1, dtype=complex)
        z[1:41] = (n/2)*peaks*np.exp(1j*phases)
        y = np.tile(np.fft.irfft(z), 1000)
        ramp = np.sin(np.linspace(0, np.pi/2, rate//25))**2
        y[:len(ramp)] *= ramp
        y[-len(ramp):] *= ramp[::-1]
        clips.extend((y, np.zeros(rate//5)))
    signal = np.concatenate(clips[:-1])
    scale = .15/max(np.max(abs(signal)), 1e-12)
    with wave.open(str(path), "wb") as stream:
        stream.setparams((1, 2, rate, 0, "NONE", "not compressed"))
        stream.writeframes(np.rint(signal*scale*32767).astype("<i2").tobytes())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sweep", action="store_true",
                        help="Run all full radio cases, potentially many hours. Reuse matching inputs.")
    parser.add_argument("--with-trial", action="store_true",
                        help="Include six further full receiver simulations in --sweep")
    models = parser.add_mutually_exclusive_group()
    models.add_argument("--pdk-library", type=Path)
    models.add_argument("--raw-models", type=Path)
    args = parser.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    if args.sweep:
        options = []
        for key in ("pdk_library", "raw_models"):
            if getattr(args, key):
                options.extend(["--" + key.replace("_", "-"), str(getattr(args, key))])
        for name in CASES:
            print("Measuring", name, flush=True)
            collect(name, options)
        if args.with_trial:
            for name in TRIAL_CASES:
                print("Measuring trial board", name, flush=True)
                collect(name, options, trial=True)
        folder = OUT / "measurements"
    else:
        if args.pdk_library or args.raw_models or args.with_trial:
            parser.error("Model options and --with-trial apply only to --sweep")
        folder = DOCS / "measurements"
    records = read(folder)
    summary(records)
    if not args.sweep or args.with_trial:
        compare_boards(records, read(folder.parent / "trial", trial=True))
    selection_plot(records, OUT / "neighbors.svg")
    for name in ("strong", "cold_strong"):
        trace = np.loadtxt(folder / f"{name}.csv", delimiter=",", skiprows=1)
        plot_trajectory(trace, records[name], OUT / f"{name}.svg")
    listen(records, OUT / "listening.wav")
    print("Start at low volume. Two seconds each, nominal then +9 kHz equal then +9 kHz stronger.")
    print("Review files", OUT)


if __name__ == "__main__":
    main()
