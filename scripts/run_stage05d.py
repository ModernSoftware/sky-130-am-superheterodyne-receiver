"""Stage 05D. IF automatic gain control in the Stage 05C receiver."""
import numpy as np

import run_stage05c as selectivity
from netlist_stage03 import regenerate

board = selectivity.board
rf = board.rf
bench = board.bench
WORK = bench.ROOT / "build/stage05d"
BASE = bench.GUI / "receiver_stage05d_tb.spice"
CTRL = "xic1.xcore.xif.xagc.ctrl"
SENSE = "xic1.xcore.xif.isolated"


def setup(args, gui=False, *, stage="stage05d", base=BASE, extra_ms=1, board_changes=None):
    p, signals, station, model, files, stop, nodes = board.setup(
        args, gui, overrides=selectivity.overrides(False) | (board_changes or {}), extra_ms=extra_ms)
    files = {k.replace("stage05b_", stage + "_"): v for k, v in files.items()}
    files["circuit.spice"] = base.read_text()
    nodes.extend([CTRL, SENSE])
    body = files[stage + "_control.inc"].replace(
        " i(VSUPPLY)", f" v({CTRL}) v({SENSE}) i(VSUPPLY)")
    if gui:
        body = body.replace("receiver_stage05b_time.dat", f"receiver_{stage}_time.dat")
        body = body.replace("linearize ", f"plot v({CTRL})\nplot v({SENSE})\nlinearize ")
    files[stage + "_control.inc"] = body
    return p, signals, station, model, files, stop, nodes


def arguments(argv=None):
    return rf.arguments(argv, agc=True)


def simulate(args):
    gui = args.prepare_only or args.read_gui
    receiver = None
    if args.analysis == "receiver":
        p, signals, station, model, files, stop, nodes = setup(args, gui)
        receiver = (p, signals, station)
        stage, base, root = "stage05d", BASE, WORK
    else:
        import check_stage05d as short
        model, files, stop, nodes = short.fixture(args, gui)
        stage, base, root = short.STAGE, short.BASE, WORK / args.analysis
    return acquire(args, stage, base, root, model, files, stop, nodes, receiver)


def acquire(args, stage, base, root, model, files, stop, nodes, receiver):
    """Share strict GUI readback and input-keyed batch caching across IF variants."""
    if args.prepare_only or args.read_gui:
        files.pop("circuit.spice")
    if args.prepare_only:
        for name, contents in files.items():
            (bench.GUI / name).write_text(contents)
        print(f"Prepared {args.analysis} / {args.case}. From xschem/ run")
        print(f"xschem --rcfile xschemrc -N receiver_{stage}_gui.spice receiver_{stage}_tb.sch")
        return
    if args.read_gui:
        path = rf.read_gui(bench.GUI, files, nodes, base, stage=stage)
        work = root / "gui" / args.case
        meta = {"source": "Xschem", "models": {k: v for k, v in model.items() if k != "path"}}
    else:
        work, _, _, meta = rf.lo.simulate_files(
            args, files, nodes, stop, model, root, stage+"_params.inc")
        path = work / "time.dat"
    return work, path, meta, stop, receiver


def analyze(data, args, p, signals, station, stop):
    """Retain the 05C windows, with additional probes before the detector."""
    if data.ndim != 2 or data.shape[1] != 20 or not np.isfinite(data[:, 17:19]).all():
        raise ValueError("Expected the full receiver and two finite AGC probe columns")
    thin = np.delete(data, [17, 18], axis=1)
    result = selectivity.analyze(thin, args, p, signals, station, stop)
    result["variant"] = "agc"
    grid = stop - .002 + np.arange(bench.COUNT)*(.002/bench.COUNT)
    ctrl, sense, supply = (np.interp(grid, data[:, 0], data[:, i]) for i in (17, 18, 19))
    half = len(ctrl)//2
    result["agc"] = {
        "mean_control_v": float(ctrl.mean()),
        "control_pp_mv": float(1000*np.ptp(ctrl)),
        "control_change_mv_per_ms": float(1000*(ctrl[half:].mean()-ctrl[:half].mean())),
        "isolated_pp_mv": float(1000*np.ptp(sense)),
        "mean_supply_ma": float(-1000*supply.mean()),
    }
    return result


def duration(ms):
    return "outside band" if ms is None else f"{ms:.1f} ms"


def report_receiver(result, station):
    a = result["audio"]
    ctrl = result["agc"]
    print(f'Control {ctrl["mean_control_v"]:.4f} V  |  '
          f'drift {ctrl["control_change_mv_per_ms"]:+.2f} mV/ms  |  '
          f'isolated IF {ctrl["isolated_pp_mv"]:.2f} mV pp')
    if "stations" in a:
        print(f'Filtered {a["stations"][station]["audio_peak_v"]*1000:.4f} mV peak')
    if "harmonic_ratio_percent" in a:
        print(f'H2–H5 {a["harmonic_ratio_percent"]:.2f}%')
    if "strongest_other" in a:
        other = a["strongest_other"]
        margin = other["below_selected_db"]
        direction = "below" if margin >= 0 else "above"
        print(f'{other["hz"]} Hz is {abs(margin):.2f} dB {direction} the selected tone')
    print(f'Pad screen {result["raw_pass"]}  |  Filtered receiver screen {result["pass"]}')
    if "target_db" in result:
        print(f'Meets {result["target_db"]} dB adjacent target: {result["meets_target"]}')


def run(args):
    if args.netlist or args.check_netlist:
        for stage in ("stage05d", "stage05d_step"):
            regenerate(args.xschem, check=args.check_netlist, stage=stage)
        return
    simulation = simulate(args)
    if not simulation:
        return
    work, path, meta, stop, receiver = simulation
    data = np.loadtxt(path, skiprows=1)
    if args.analysis == "receiver":
        p, signals, station = receiver
        result = analyze(data, args, p, signals, station, stop)
        report_receiver(result, station)
    else:
        from check_stage05d import analyze as measure
        result, trace = measure(data, args)
        if args.floor_gate != "supply":
            print("Fixture variant with FLOOR gate at", result["floor_gate"])
        if args.analysis == "step":
            attack, recovery = result["attack_ms"], result["recovery_ms"]
            print(f'Gain reduction {result["gain_reduction_db"]:.2f} dB  |  '
                  f'attack {duration(attack)}  |  recovery {duration(recovery)}')
            print("Step screen", result["step_screen"])
        else:
            print(f'IF output {result["output_peak_mv"]:.2f} mV peak  |  '
                  f'depth {result["depth_percent"]:.2f}%  |  '
                  f'envelope H2–H5 {result["envelope_h2_h5_percent"]:.2f}%')
            print("Envelope screen", result["envelope_screen"])
    result["simulation"] = meta
    bench.dump(work / "result.json", result)
    if args.analysis == "receiver":
        from plot_stage05b import comparison
        comparison(data, result, work / "receiver.svg", title="Stage 05D")
    else:
        from plot_stage05d import fixture_plot
        fixture_plot(data, result, trace, work / "agc.svg")
    print("Measurements and plots", work)
    return result


if __name__ == "__main__":
    record = run(arguments())
    if record and (record.get("pass") is False or record.get("step_screen") is False):
        raise SystemExit("Outside the screen. Inspect result.json.")
