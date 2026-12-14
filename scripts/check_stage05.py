"""Run Stage 05 input sweeps or explicitly selected long receiver cases."""
import argparse
import csv

import run_stage05 as sim
from antenna_stage05 import inspect_ac, simulate_ac

ROOT = sim.bench.ROOT
SCENES = {
    "nominal": [],
    "weak": ["--emf-uv", "0.06"],
    "strong": ["--emf-uv", "6"],
    "local": ["--emf-uv", "6", "--gain", "local"],
    "three_low": ["--case", "three_low"],
    "three_wanted": ["--case", "three_wanted"],
    "three_high": ["--case", "three_high"],
    "image": ["--case", "image"],
    "image_only": ["--case", "image_only"],
    "adjacent": ["--case", "adjacent"],
    "adjacent9": ["--case", "adjacent", "--spacing-khz", "9"],
    "blocker": ["--case", "blocker"],
    "no_rf": ["--case", "no_rf"],
    "powerup": ["--case", "powerup"],
    "low_end": ["--rf-khz", "530"],
    "high_end": ["--rf-khz", "1800"],
}


def write_table(path, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="") as stream:
        out = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
        out.writeheader()
        out.writerows(rows)


def dials():
    with (ROOT/"docs/stage04/startup.csv").open() as stream:
        return sorted((int(float(row["rf_khz"])), float(row["tune_pf"]), float(row["lo_hz"]))
                      for row in csv.DictReader(stream) if row["group"] in ("dial", "midpoint"))


def sweep(extra, mixer):
    rows = []
    for f, previous_pf, previous_lo in dials():
        if mixer and f not in (530, 1000, 1800):
            continue
        for gain in ("dx", "local"):
            args = sim.arguments(extra + ["--rf-khz", str(f), "--gain", gain])
            p, _, _ = sim.settings(args)
            if abs(p["CTUNE"]*1e12 - previous_pf) > .0001:
                raise ValueError("The Stage 04 data and current LO law disagree")
            for state in ([0., args.vdd] if mixer else [None]):
                work = simulate_ac(args, p, state)
                m, _, _ = inspect_ac(work, p, state)
                r = m["rejection_db"]
                rows.append(dict(rf_khz=f, gain=gain, frozen_lo_v=state,
                                 rf_pf=round(m["loop_pf"], 5), lo_pf=round(m["lo_pf"], 5),
                                 stage04_lo_hz=previous_lo, peak_hz=m["peak_hz"],
                                 bandwidth_khz=round(m["bandwidth_hz"]/1e3, 4),
                                 gate_v_per_v=round(m["gate_v_per_v"], 4),
                                 image_khz=f+910, image_db=round(m["image_rejection_db"], 3),
                                 plus_9_db=round(r["9000"], 3), plus_10_db=round(r["10000"], 3),
                                 plus_20_db=round(r["20000"], 3),
                                 gate_noise_uv_rms=round(m["noise_v_rms_10khz"]*1e6, 5),
                                 emf_noise_nv_rms=round(m["input_equivalent_v_rms"]*1e9, 4),
                                 ac_error=m.get("max_complex_relative_error"),
                                 noise_error=m.get("max_noise_relative_error")))
        print(f'{f:4d} kHz   RF {m["loop_pf"]:7.3f} pF   LO {m["lo_pf"]:7.3f} pF', flush=True)
    if len(rows) != (12 if mixer else 62):
        raise ValueError("Incomplete dial coverage")
    return rows


def summarize(scene, result):
    p, audio = result["params"], result["audio"]
    sel = result["selected"]
    stations = audio.get("stations", {})
    margins = [line["below_selected_db"] for line in stations.values() if "below_selected_db" in line]
    gate = result["rf"].get(sel, {}).get("gate_peak_v")
    other = audio.get("strongest_other", {})
    return dict(scene=scene, rf_khz=(p["FTARGET"]-p["F0"])/1000, gain=result["gain"],
                emf_uv=result["signals"]["A_"+sel]*1e6,
                gate_uv=round(gate*1e6, 5) if gate is not None else None,
                mean_lo_hz=round(result["mean_lo_hz"], 2),
                selected_hz=stations[sel]["tone_hz"] if stations else None,
                audio_uv=round(stations[sel]["audio_peak_v"]*1e6, 5) if stations else None,
                largest_bin_uv=round(audio["largest_audio_bin_v"]*1e6, 5),
                margin_db=round(min(margins), 3) if margins else None,
                strongest_other_hz=other.get("hz"),
                all_bins_margin_db=round(other["below_selected_db"], 3) if other else None,
                filter_estimate_db=round(audio["what_if_4pole_4800hz"]["below_selected_db"], 3) if other else None,
                h2_5_percent=audio.get("harmonic_ratio_percent"),
                passed=result["pass"], simulation_sha256=result["simulation"]["sha256"])


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--suite", choices=("ac", "mixer", "receiver"), default="ac")
    parser.add_argument("--only", choices=SCENES, nargs="+", help="Required for long runs")
    parser.add_argument("--raw-models")
    parser.add_argument("--pdk-library")
    parser.add_argument("--ngspice")
    args = parser.parse_args(argv)
    extra = []
    for key in ("pdk_library", "raw_models", "ngspice"):
        if getattr(args, key):
            extra += ["--"+key.replace("_", "-"), getattr(args, key)]
    if (args.suite == "receiver") != bool(args.only):
        parser.error("Select long runs explicitly, e.g. --suite receiver --only nominal image")
    path = sim.WORK / "reports" / (args.suite + ".csv")
    if args.suite == "receiver":
        rows, results = [], {}
        for name in dict.fromkeys(args.only):
            opts = sim.arguments(extra + ["--analysis", "receiver", "--reuse"] + SCENES[name])
            result = sim.run(opts)
            results[name] = result
            rows.append(summarize(name, result))
            # Keep a usable report even if the next long run gets interrupted.
            write_table(path, rows)
            sim.bench.dump(path.with_suffix(".json"), results)
    else:
        rows = sweep(extra, args.suite == "mixer")
        write_table(path, rows)
    print(f"{len(rows)} rows in {path}")
    if any(row.get("passed") is False for row in rows):
        raise SystemExit("One or more receiver cases outside the screen. See the saved measurements.")


if __name__ == "__main__":
    main()
