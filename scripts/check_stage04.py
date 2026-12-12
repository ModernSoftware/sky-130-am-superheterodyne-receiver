"""Reproduce Stage 04 screens and record the failed as well as successful points."""
import argparse
import csv
import json
import shutil
from pathlib import Path

import run_stage04 as sim

OUT = sim.ROOT / "docs/stage04"
FREQUENCIES = (530, 1000, 1800)
COLD_TRIM = {530: 265.31, 1000: 113.08, 1800: 41.39}


def startup_cases():
    # The cold trim and low-Q trim are additional runs with independent settings.
    table = json.loads((sim.ROOT / "config/stage04.json").read_text())["tuning_pf"]
    for rf in table:
        yield "dial", dict(rf_khz=int(rf))
    anchors = sorted(map(int, table))
    for lower, upper in zip(anchors, anchors[1:]):
        yield "midpoint", dict(rf_khz=(lower + upper) // 2)
    for rf in FREQUENCIES:
        for corner, vdd, temp in (("ss", 1.71, -20), ("ff", 1.89, 85),
                                  ("sf", 1.8, 27), ("fs", 1.8, 27)):
            yield "process", dict(rf_khz=rf, corner=corner, vdd=vdd, temp=temp)
        for quality in (30, 80):
            yield "loss", dict(rf_khz=rf, q=quality)
        yield "ramp", dict(rf_khz=rf, ramp_us=100)
        yield "numerics", dict(rf_khz=rf, profile="fine")
        yield "cold_trim", dict(rf_khz=rf, corner="ss", vdd=1.71, temp=-20,
                                cap_pf=COLD_TRIM[rf])
    for vdd, temp in ((1.71, 27), (1.89, 27), (1.8, -20), (1.8, 85)):
        yield "environment", dict(rf_khz=1800, vdd=vdd, temp=temp)
    yield "loss_trim", dict(rf_khz=1800, q=30, cap_pf=41.58)
    yield "cold_trim_fine", dict(rf_khz=1800, corner="ss", vdd=1.71, temp=-20,
                                 cap_pf=41.39, profile="fine")
    yield "combined", dict(rf_khz=1800, corner="ff", vdd=1.89, temp=85, q=80)
    yield "combined", dict(rf_khz=530, corner="ss", vdd=1.71, temp=-20, q=30)
    yield "combined_trim", dict(rf_khz=530, corner="ss", vdd=1.71, temp=-20, q=30, cap_pf=262.62)
    for cap in (None, 42.04):
        group = "combined_fine" if cap is None else "combined_trim_fine"
        yield group, dict(rf_khz=1800, corner="ff", vdd=1.89, temp=85,
                          q=80, profile="fine", cap_pf=cap)


def receiver_cases():
    for rf in FREQUENCIES:
        yield "nominal", dict(case="nominal", rf_khz=rf)
    for case in ("three_low", "three_wanted", "three_high", "no_rf", "powerup"):
        yield case, dict(case=case)


def summary(group, result):
    p = result["params"]
    lo = result["lo"]
    peaks = lo["inverter_peaks"]
    row = dict(group=group, rf_khz=(p["FTARGET"] - p["F0"]) / 1000,
               profile=result["profile"], corner=result["corner"], vdd_v=p["VDDVAL"],
               temp_c=p["TEMP_C"], q=p["QTANK"], ramp_us=round(p["TRAMP"] * 1e6, 4),
               tune_pf=round(p["CTUNE"] * 1e12, 4), lo_hz=round(lo["frequency_hz"], 2),
               error_hz=round(lo["error_hz"], 2), pad_vpp=round(lo["pad_vpp"], 5),
               regular_us=lo.get("regular_clock_from_us"), duty_a=lo.get("mixer_a_duty"),
               duty_b=lo.get("mixer_b_duty"), opposite=lo.get("opposite_fraction"),
               period_span_ns=lo["period_spread_ns"], pad_min_v=lo["pad_range_v"][0],
               pad_max_v=lo["pad_range_v"][1], pad_above_vdd_v=lo["pad_max_above_supply_v"],
               peak_inverter_v=max(max(m.values()) for m in peaks.values()),
               supply_ua=lo.get("supply_ua"), oscillating=lo["oscillating"],
               within_half_band=lo["within_half_band"], passed=result["pass"],
               elapsed_s=round(result["simulation"]["elapsed_s"], 2),
               simulation_sha256=result["simulation"]["sha256"])
    return row


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--suite", required=True, choices=("startup", "receiver"))
    parser.add_argument("--raw-models", type=Path)
    parser.add_argument("--pdk-library", type=Path)
    parser.add_argument("--ngspice")
    parser.add_argument("--reuse", action="store_true")
    cli = parser.parse_args()
    cases = startup_cases() if cli.suite == "startup" else receiver_cases()
    rows, receiver = [], []
    OUT.mkdir(parents=True, exist_ok=True)
    for group, options in cases:
        args = sim.arguments([])
        args.raw_models = cli.raw_models
        args.pdk_library = cli.pdk_library
        args.ngspice = cli.ngspice or args.ngspice
        args.reuse = cli.reuse
        vars(args).update(options)
        graphic = group in ("dial", "nominal") and args.rf_khz == 1000
        result = sim.run(args, plot=graphic)
        if graphic:
            key = result["simulation"]["sha256"][:16]
            source = sim.WORK / args.case / args.profile / key / "waveforms.svg"
            shutil.copyfile(source, OUT / (args.case + ".svg"))
        rows.append(summary(group, result))
        if cli.suite == "receiver":
            receiver.append({key: result[key] for key in
                             ("case", "selected", "mean_lo_hz", "lo", "audio", "pass")})
    with (OUT / (cli.suite + ".csv")).open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=rows[0], lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    if receiver:
        sim.bench.dump(OUT / "reception.json", receiver)
    sim.bench.dump(OUT / (cli.suite + "_models.json"),
                   {k: result["simulation"][k] for k in ("models", "ngspice")})
    print(f"{sum(row['passed'] for row in rows)} of {len(rows)} inside the screen")
    if any(not row["passed"] for row in rows):
        raise SystemExit("One or more points outside the screen, see " + cli.suite + ".csv")


if __name__ == "__main__":
    main()
