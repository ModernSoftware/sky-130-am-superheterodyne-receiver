"""Review the stored 05D receiver windows and 05D/05E bench comparison offline."""
import argparse
import json

import numpy as np

import area_stage03 as area
import run_stage05e as sim
from plot_stage05b import plt, save, NAVY, COPPER, TEAL

DOCS = sim.bench.ROOT / "docs/stage05e"
OUT = sim.WORK / "review"
STAGES = ("05d", "05e")


def windows(early, late):
    """Verify the 1 kHz harmonic metric using the stored 500 Hz bins."""
    rows = []
    for record in (early, late):
        signals = record["signals"]
        if (record["variant"] != "agc" or record["selected"] != "WANTED"
                or signals["A_WANTED"] != 6e-6 or signals["FM_WANTED"] != 1000
                or signals["A_LOW"] or signals["A_HIGH"]):
            raise ValueError("Expected a single 6 µV station carrying 1 kHz")
    for record in (early, late["original_window"], late):
        a = record["audio"]
        bins = np.asarray(a["peaks_v_500hz_to_20khz"])
        if bins.shape != (40,) or not np.isfinite(bins).all() or bins[1] <= 0:
            raise ValueError("Invalid saved audio bins")
        ratio = 100 * np.linalg.norm(bins[3:10:2]) / bins[1]
        if not np.isclose(ratio, a["harmonic_ratio_percent"]):
            raise ValueError("Stored H2–H5 disagrees with saved bins")
        rows.append((record["window_start_ms"], bins[1]*1000, ratio))
    return rows


def area_delta():
    def cell(path, name):
        return area.report(area.inventory(path.read_text(), {}, name))["planning_area_um2"]

    return cell(sim.BASE, "agc_s5e") - cell(sim.short.BASE, "agc_s5d")


def measurements(options):
    """Opt-in regeneration. Keep the reference files read-only, reuse matching transients."""
    records = {}
    for variant in (*STAGES, "fixed"):
        records[variant] = {}
        cases = ("noise", "fast_high") if variant == "fixed" else sim.CASES
        for case in cases:
            args = ["--case", case, "--variant", variant, *options]
            if case != "noise":
                args.append("--reuse")
            folder, result, _ = sim.simulate(sim.arguments(args))
            sim.bench.dump(folder / "result.json", result)
            records[variant][case] = result
    return records


def comparison(records, audio, path):
    fig, axes = plt.subplots(1, 3, figsize=(12, 4.3), layout="constrained")
    fig.suptitle("Stage 05E     /     Receiver settling and IF margin checks",
                 fontsize=15, color=NAVY, weight="bold")
    a, b, c = axes
    a.set_title("05D full receiver", loc="left", color=NAVY, weight="bold")
    a.set_ylabel("Filtered audio H2–H5 (%)")
    a.set_xlabel("6 µV station   •   time window (ms)")
    bars = a.bar([f"{t:g}–{t+2:g}" for t, _, _ in audio], [r for _, _, r in audio],
                 width=.61, color=[COPPER, TEAL, TEAL])
    a.bar_label(bars, fmt="%.2f", padding=3)
    b.set_title("Cold IF at −20 °C", loc="left", color=NAVY, weight="bold")
    b.set_xlabel("5.4 mV drive   •   TT at 1.8 V")
    b.set_ylabel("Envelope H2–H5 (%)")
    for i, (v, color) in enumerate(zip(STAGES, (COPPER, TEAL))):
        heights = [records[v][key]["envelope_h2_h5_percent"]
                   for key in ("cold", "cold_fine", "cold_late")]
        bars = b.bar(np.arange(3)+(i-.5)*.38, heights, .35, color=color, label=v.upper())
        b.bar_label(bars, fmt="%.2f", fontsize=9, padding=3)
    b.set_xticks(range(3), ["4–6 ms", "Finer step", "10–12 ms"])
    b.legend(ncol=2, frameon=False, loc="upper center")
    for axis in (a, b):
        axis.set_ylim(0, 7.7)
        axis.axhline(5, color=NAVY, lw=1.2, ls="--")
    c.set_title("Nominal IF drive at high supply", loc="left", color=NAVY, weight="bold")
    c.set_ylabel("Isolated carrier (mV peak)")
    c.set_xlabel("0.54 mV drive   •   FF at 1.95 V")
    amps = [records[v]["fast_high"]["output_peak_mv"] for v in ("05d", "05e", "fixed")]
    bars = c.bar(["05D", "05E", "Fixed"], amps, width=.61, color=[COPPER, TEAL, NAVY])
    c.bar_label(bars, fmt="%.1f", padding=3)
    c.set_ylim(0, 55)
    save(fig, path)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sweep", action="store_true", help="Run all short cases, potentially many minutes")
    parser.add_argument("--pdk-library")
    parser.add_argument("--raw-models")
    args = parser.parse_args()
    opts = []
    for key in ("pdk_library", "raw_models"):
        if getattr(args, key):
            if not args.sweep:
                parser.error("Model options apply only to --sweep")
            opts.extend(["--" + key.replace("_", "-"), getattr(args, key)])
    OUT.mkdir(parents=True, exist_ok=True)
    early = json.loads((DOCS.parent / "stage05d/receiver.json").read_text())["strong"]
    late = json.loads((DOCS / "strong_settled.json").read_text())
    audio = windows(early, late)
    print("Saved Stage 05D full receiver, 6 µV at 1 MHz")
    for t, mv, ratio in audio:
        print(f"{t:.1f}–{t+2:.1f} ms   {mv:.4f} mV peak   filtered H2–H5 {ratio:.2f}%")
    if args.sweep:
        records = measurements(opts)
        sim.bench.dump(OUT / "fixture.json", records)
    else:
        records = json.loads((DOCS / "fixture.json").read_text())
    print("\nIsolated IF bench     output mV 05D / 05E    envelope H2–H5 % 05D / 05E")
    for case in sim.CASES:
        d, e = (records[v][case] for v in STAGES)
        if e["analysis"] == "am":
            print(f'{case:16}   {d["output_peak_mv"]:7.2f} / {e["output_peak_mv"]:6.2f}'
                  f'            {d["envelope_h2_h5_percent"]:6.2f} / {e["envelope_h2_h5_percent"]:5.2f}')
    fixed = records["fixed"]["fast_high"]["output_peak_mv"]
    for v in STAGES:
        r = records[v]
        step = r["step"]
        loss = 20*np.log10(fixed/r["fast_high"]["output_peak_mv"])
        print(f'{v.upper()}   FF gain loss {loss:.2f} dB   attack {sim.radio.duration(step["attack_ms"])}'
              f'   recovery {sim.radio.duration(step["recovery_ms"])}   step {step["step_screen"]}')
        for case in sim.LEAK_PA:
            row = r[case]
            print(f'      {row["test_sink_pa"]:+d} pA sink   attack {sim.radio.duration(row["attack_ms"])}'
                  f'   recovery {sim.radio.duration(row["recovery_ms"])}   step {row["step_screen"]}')
        print(f'      IF input noise at zero carrier {r["noise"]["input_uv_rms"]:.3f} µV RMS')
        misses = [case for case, row in r.items() if row.get("envelope_screen") is False]
        print("      Envelope misses", ", ".join(misses) or "none")
    print(f"Estimated change in AGC planning area {area_delta():+.1f} µm²")
    comparison(records, audio, OUT / "comparison.svg")
    print("Review files", OUT)


if __name__ == "__main__":
    main()
