"""Compare the IF retune with and without the compensating board audio filter."""
from copy import copy
import json

import numpy as np

import run_stage05b as board

ROOT = board.bench.ROOT
WORK = ROOT / "build/stage05c"
CONFIG = json.loads((ROOT / "config/stage05c.json").read_text())


def overrides(if_only):
    return CONFIG["if"] if if_only else CONFIG["if"] | CONFIG["audio"]


def arguments(argv=None):
    return board.rf.arguments(argv, board_filter=True, selectivity=True)


def analyze(data, args, p, signals, station, stop):
    """Measure two 2 ms windows in the same trace, keeping the original for A/B."""
    later = copy(args)
    later.delay_ms += 1
    result = board.analyze(data, later, p, signals, station, stop)
    # Preserve the original 05B window, interpolating the boundary if needed.
    cut = stop - .001
    i = np.searchsorted(data[:, 0], cut)
    endpoint = [np.interp(cut, data[:, 0], y) for y in data.T]
    early = board.analyze(np.vstack((data[:i], endpoint)), args, p, signals, station, cut)
    result["original_window"] = {k: early[k] for k in
                                 ("window_start_ms", "audio", "raw_audio", "pass", "raw_pass")}
    result["variant"] = "if_only" if args.if_only else "combined"
    if args.case == "adjacent":
        target = 30 if abs(args.spacing_khz) == 9 else 35
        result["target_db"] = target
        result["meets_target"] = bool(result["pass"] and
                                      result["audio"]["strongest_other"]["below_selected_db"] >= target)
    return result


def run(args):
    if args.check_netlist or args.netlist:
        return board.run(args)
    if args.analysis == "ac":
        from check_stage05c import check
        check(args, CONFIG, WORK)
        return
    label = "Stage 05C" + (" (IF only)" if args.if_only else "")
    root = WORK / "if_only" if args.if_only else WORK
    result = board.receiver(args, root, analyze, overrides=overrides(args.if_only),
                            extra_ms=1, title=label)
    if result and "target_db" in result:
        early = result["original_window"]["audio"]["strongest_other"]["below_selected_db"]
        print(f'Original window {early:.2f} dB  |  later window meets '
              f'{result["target_db"]} dB design target: {result["meets_target"]}')
    return result


if __name__ == "__main__":
    record = run(arguments())
    if record and record["pass"] is False:
        raise SystemExit("Outside filtered receiver screen. Inspect result.json.")
