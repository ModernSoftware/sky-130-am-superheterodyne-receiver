"""Stage 05F. Check the frozen receiver, run a named full radio scene or replay a saved pad."""
import argparse
import hashlib
import json
import os
from pathlib import Path

from fetch_models import MODEL_COMMIT
from netlist_stage03 import logical_netlist
from passives_stage03 import WRAPPERS
import replay_stage05b
import review_stage05e_receiver as previous
import run_stage05e_receiver as sim

ROOT = sim.bench.ROOT
WORK = ROOT / "build/stage05f"
LOCK = ROOT / "config/stage05f.json"
CASES = previous.CASES


def fingerprint():
    """Exclude absolute paths, Xschem wrapping, JSON formatting and checkout line endings."""
    def digest(text):
        return hashlib.sha256(text.encode()).hexdigest()

    sources = {}
    for name in ("stage03d", "stage04", "rf_signals", "stage05", "stage05b", "stage05c"):
        data = json.loads((ROOT / f"config/{name}.json").read_text())
        sources[name] = digest(json.dumps(data, sort_keys=True, separators=(",", ":")))
    return {
        "netlist_sha256": digest(logical_netlist(sim.BASE.read_text())),
        "passive_wrappers_sha256": digest(WRAPPERS),
        "upstream_model_commit": MODEL_COMMIT,
        "config_sha256": sources,
        "audio_changes_f": sim.TRIAL_FILTER,
    }


def check_freeze():
    lock = json.loads(LOCK.read_text())
    current = fingerprint()
    changed = [key for key, value in current.items() if lock.get(key) != value]
    if changed:
        raise ValueError("Stage 05F circuit changed. Check " + ", ".join(changed))
    # Check resolved parameters as well as source files. Both archives are immutable inputs.
    ref = previous.read(previous.DOCS / "measurements", names=["nominal"])["nominal"]
    final = previous.read(previous.DOCS / "trial", trial=True, names=["nominal"])["nominal"]
    if (ref["params"] | lock["audio_changes_f"]) != final["params"]:
        raise ValueError("Unexpected change beyond the two external capacitors")
    return lock


def replay_pad(scene, path, ngspice):
    """A/B the two boards on exactly the same measured pad. No receiver re-simulation."""
    record = json.loads(path.read_text())
    previous.validate(scene, record)
    print("Fixed pad replay only. The IF and AGC are not simulated again.")
    outputs = {}
    for board, changes in (("05E", {}), ("05F", sim.TRIAL_FILTER)):
        source = {**record, "params": record["params"] | changes}
        dest = WORK / "replay" / scene / board
        y = replay_stage05b.replay(source, dest, ngspice)["output"]
        metric = (f'{y["harmonic_ratio_percent"]:.2f}% H2–H5' if "harmonic_ratio_percent" in y
                  else f'{y["other"]["below_selected_db"]:.2f} dB margin')
        print(f'{board}   {y["tone_v"]*1000:.4f} mV peak   {metric}')
        outputs[board] = y
    return outputs


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--scene", choices=CASES, help="Run the named 05F scene, including its settling time")
    action = parser.add_mutually_exclusive_group()
    action.add_argument("--check-netlist", action="store_true", help="Check Xschem against the frozen circuit")
    action.add_argument("--prepare-only", action="store_true")
    action.add_argument("--read-gui", action="store_true")
    action.add_argument("--replay-pad", type=Path, help="Original 05E result.json for the named scene")
    models = parser.add_mutually_exclusive_group()
    models.add_argument("--pdk-library", type=Path)
    models.add_argument("--raw-models", type=Path)
    parser.add_argument("--xschem", default=os.environ.get("XSCHEM", "xschem"))
    parser.add_argument("--ngspice", default=os.environ.get("NGSPICE", "ngspice"))
    parser.add_argument("--reuse", action="store_true", help="Reuse matching batch transient if available")
    args = parser.parse_args(argv)
    if args.check_netlist and args.scene:
        parser.error("--check-netlist checks the shared hierarchy without a scene")
    if not args.scene and (args.read_gui or args.prepare_only or args.replay_pad or args.reuse
                           or args.raw_models or args.pdk_library):
        parser.error("Choose a --scene to run")
    if args.replay_pad and (args.pdk_library or args.raw_models or args.reuse):
        parser.error("Pad replay uses ngspice alone")
    check_freeze()
    print("05F baseline verified. Stage 05E chip and IF network, CFA 3.0 nF, CGA 1.6 nF.")
    if args.check_netlist:
        sim.regenerate(args.xschem, check=True, stage=sim.STAGE)
    elif args.replay_pad:
        replay_pad(args.scene, args.replay_pad, args.ngspice)
    elif args.scene:
        print(f"05F scene {args.scene}   {CASES[args.scene]}")
        options = sim.arguments([*CASES[args.scene].split(), "--trial-filter"])
        for name in ("raw_models", "pdk_library", "ngspice", "reuse", "prepare_only", "read_gui"):
            setattr(options, name, getattr(args, name))
        result = sim.run(options)
        if result is not None:
            previous.validate(args.scene, result, trial=True)
            if not previous.approved(result):
                raise SystemExit(f"{args.scene} misses the receiver screen or adjacent target. See result.json.")
    else:
        print("Use review_stage05f.py for saved results or --scene for a full simulation.")


if __name__ == "__main__":
    main()
