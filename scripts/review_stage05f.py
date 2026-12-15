"""Review all 16 frozen full receiver scenes without starting a new RF transient."""
import argparse
import csv
from itertools import product
import os

import numpy as np

import area_stage03
import check_stage05b as board
from plot_stage05b import COPPER, NAVY, TEAL, plt, save
import review_stage05e_receiver as previous
import run_stage05f as radio

DOCS = radio.ROOT / "docs/stage05f"
OUT = radio.WORK / "review"


def read():
    """Six full transients already exist on this exact board. Never substitute old-board data."""
    lock = radio.check_freeze()
    records = previous.read(previous.DOCS / "trial", trial=True)
    missing = [k for k in radio.CASES if k not in records]
    records.update(previous.read(DOCS / "measurements", names=missing, trial=True))
    reference = previous.read(previous.DOCS / "measurements")
    # The old hot_minus9 GUI record has only the model kind and commit.
    # All final measurements must agree with the 05F batch reference in full.
    anchor = records["nominal"]["simulation"]
    for name, r in records.items():
        base = reference[name]
        if (r["params"] != (base["params"] | radio.sim.TRIAL_FILTER)
                or r["signals"] != base["signals"]
                or r["simulation"]["models"]["commit"] != radio.MODEL_COMMIT
                or base["simulation"]["models"]["commit"] != radio.MODEL_COMMIT
                or any(r["simulation"][k] != anchor[k] for k in ("models", "ngspice"))):
            raise ValueError(f"Inconsistent receiver comparison for {name}")
    return reference, {k: records[k] for k in radio.CASES}, lock["audio_rc_tolerance"]


def metric(record, bins):
    """Final H2–H5 (%) or margin to the largest other audio line (dB), in 500 Hz bins."""
    index = int(record["signals"]["FM_" + record["selected"]] // 500) - 1
    if len(record["rf"]) == 1:
        harmonics = (index + 1)*np.arange(2, 6) - 1
        return 100*np.linalg.norm(bins[..., harmonics], axis=-1)/bins[..., index]
    other = np.max(np.delete(bins, index, axis=-1), axis=-1)
    return 20*np.log10(bins[..., index]/other)


def tolerance(records, rc, verify=None):
    """Vary all eight board RCs, holding measured pad bins and follower parameters fixed."""
    nominal = records["nominal"]["params"]
    pad, out = board.transfer(board.BINS, nominal)
    nominal_gain = abs(out/pad)
    gains = []
    worst = 0.
    for signs in product((-1, 1), repeat=len(board.RC)):
        p = nominal.copy()
        for key, sign in zip(board.RC, signs):
            p[key] *= 1 + sign*rc["resistor" if key.startswith("R") else "capacitor"]
        pad, out = board.transfer(board.BINS, p)
        gains.append(abs(out/pad))
        if verify:
            hz, x, y = board.sweep(OUT / "rc_check", verify, p, None)
            measured = (y/x)[np.searchsorted(hz, board.BINS)]
            np.testing.assert_allclose(measured, out/pad, rtol=1e-5, atol=1e-8)
            worst = max(worst, np.max(abs(measured-out/pad)))
    if verify:
        print(f"{len(gains)} AC checks   max absolute complex gain error {worst:.2g}")
    gains = np.array(gains)
    ranges = {}
    for name, r in records.items():
        bins = np.asarray(r["raw_audio"]["peaks_v_500hz_to_20khz"])
        values = metric(r, gains*bins)
        ranges[name] = (float(metric(r, nominal_gain*bins)), float(values.min()), float(values.max()))
    return ranges


def inventory(record, path):
    rows = area_stage03.inventory(radio.sim.BASE.read_text(), record["params"], "receiver_stage05e_core")
    with path.open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=rows[0], lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    return area_stage03.report(rows)


def compare(reference, records, ranges, path):
    """Keep measured values and the range inferred from the fixed pad in separate columns."""
    with path.open("w", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(["scene", "start_ms", "tone_mV_peak", "metric", "05E", "05F",
                         "05F_target_met", "fixed_pad_nominal", "fixed_pad_min", "fixed_pad_max"])
        for name, r in records.items():
            old, new = (metric(row, np.asarray(row["audio"]["peaks_v_500hz_to_20khz"]))
                        for row in (reference[name], r))
            tone = 1e3*r["audio"]["stations"][r["selected"]]["audio_peak_v"]
            label = "H2-H5_percent" if len(r["rf"]) == 1 else "margin_dB"
            projected, lo, hi = ranges[name]
            writer.writerow([name, r["window_start_ms"], f"{tone:.4f}", label, f"{old:.2f}",
                             f"{new:.2f}", previous.approved(r), f"{projected:.2f}", f"{lo:.2f}", f"{hi:.2f}"])


def plot(reference, records, path):
    fig, (left, right) = plt.subplots(1, 2, figsize=(11.8, 4.5), layout="constrained",
                                      gridspec_kw={"width_ratios": [1, 1.5]})
    fig.suptitle("Stage 05F    /    Full receiver with the final audio filter",
                 color=NAVY, weight="bold", fontsize=15)
    left.set_title("6 µV carrier after settling", color=NAVY, loc="left", weight="bold")
    left.set_ylabel("Filtered H2–H5 (%)")
    for i, (label, data, color) in enumerate((("05E", reference, "#6e8292"), ("05F", records, TEAL))):
        values = [data[k]["audio"]["harmonic_ratio_percent"] for k in ("strong", "cold_strong")]
        bars = left.bar(np.arange(2)+(i-.5)*.36, values, .34, color=color, label=label)
        left.bar_label(bars, fmt="%.2f", label_type="center", color="white", weight="bold")
    left.axhline(5, ls="--", color=NAVY, lw=1)
    left.text(-.36, 5.14, "5% limit", color=NAVY)
    left.set(xticks=[0, 1], xticklabels=["27 °C", "−20 °C"], ylim=(0, 6.7))
    left.legend(ncol=2, loc="upper left", frameon=False)
    right.set_title("05F with a neighbor 9 kHz away", color=NAVY, loc="left", weight="bold")
    right.set_ylabel("Wanted tone above largest other line (dB)")
    names = ("minus9", "plus9", "mid9", "hot_minus9", "hot9")
    margins = [records[k]["audio"]["strongest_other"]["below_selected_db"] for k in names]
    bars = right.bar(np.arange(5), margins, .65,
                     color=[TEAL if previous.approved(records[k]) else COPPER for k in names])
    right.bar_label(bars, fmt="%.1f", padding=3)
    right.axhline(0, color=NAVY, lw=1)
    right.axhline(30, ls="--", color=NAVY, lw=1)
    right.text(4.35, 31, "30 dB target", ha="right", color=NAVY)
    right.set(xticks=np.arange(5), ylim=(-13, 40), xlabel="Offset and neighbor level vs wanted",
              xticklabels=["−9 kHz\nequal", "+9 kHz\nequal", "+9 kHz\n+10 dB",
                           "−9 kHz\n+20 dB", "+9 kHz\n+20 dB"])
    save(fig, path)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--verify-rc", action="store_true",
                        help="Cross-check the 256 board transfer functions with ngspice AC sweeps")
    parser.add_argument("--ngspice", default=os.environ.get("NGSPICE", "ngspice"))
    args = parser.parse_args(argv)
    reference, records, rc = read()
    OUT.mkdir(parents=True, exist_ok=True)
    previous.summary(records)
    ranges = tolerance(records, rc, args if args.verify_rc else None)
    print("\nFixed pad projections over 256 board RC combinations")
    for key in ("cold_strong", *previous.NEIGHBORS):
        _, lo, hi = ranges[key]
        print(f"{key:14} {lo:.2f} to {hi:.2f} {'%' if key == 'cold_strong' else 'dB'}")
    compare(reference, records, ranges, OUT / "results.csv")
    inventory(records["nominal"], OUT / "devices.csv")
    plot(reference, records, OUT / "comparison.svg")
    previous.listen(records, OUT / "listening.wav")
    print("Listening order at low volume is nominal, equal +9 kHz, then +20 dB at +9 kHz.")
    print("Review files", OUT)


if __name__ == "__main__":
    main()
