"""Build a self-contained dial from a completed Stage 05 passive ngspice sweep."""
import argparse
import csv
import json
from pathlib import Path

import numpy as np
import run_stage05 as sim
from antenna_stage05 import transfer, db


def dataset(source):
    cases = {}
    with source.open() as data:
        for row in csv.DictReader(data):
            rf, gain = int(row["rf_khz"]), row["gain"]
            args = sim.arguments(["--rf-khz", str(rf), "--gain", gain])
            p, _, _ = sim.settings(args)
            offsets = np.arange(-50, 51)
            curve = abs(transfer((rf + offsets)*1000, p))
            if (abs(curve[50] - float(row["gate_v_per_v"])) > .0001
                    or abs(p["CTUNE"]*1e12 - float(row["lo_pf"])) > .0001
                    or abs(p["CANT"]*1e12 - float(row["rf_pf"])) > .0001):
                raise ValueError(f"Outdated sweep at {rf} kHz")
            entry = {k: float(row[k]) for k in ("rf_pf", "lo_pf", "stage04_lo_hz", "bandwidth_khz",
                                                "gate_v_per_v", "image_db", "gate_noise_uv_rms")}
            entry["curve"] = np.round(db(curve/curve[50]), 3).tolist()
            cases.setdefault(rf, {})[gain] = entry
    if len(cases) != 31 or any(set(pair) != {"dx", "local"} for pair in cases.values()):
        raise ValueError("Need 31 pairs from the passive RF sweep")
    return cases


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=sim.WORK/"reports/ac.csv")
    parser.add_argument("--out", type=Path, default=sim.WORK/"dial.html")
    args = parser.parse_args()
    template = Path(__file__).with_name("stage05_dial.html").read_text()
    payload = json.dumps(dataset(args.source), separators=(",", ":"), allow_nan=False)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(template.replace("/*DATA*/{}", payload))
    print(args.out)
