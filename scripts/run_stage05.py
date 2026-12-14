"""Stage 05 tuned ferrite antenna, one-pin LO and complete SKY130 receiver."""
import argparse
import json
from pathlib import Path

import run_stage04 as lo
import numpy as np
from netlist_stage03 import check_agreement, regenerate
from plot_stage05 import receiver_plot
from antenna_stage05 import BASE, CONFIG, WORK, load_path, run_ac

bench = lo.bench

CASES = ("nominal", "three_low", "three_wanted", "three_high", "image", "image_only",
         "adjacent", "blocker", "no_rf", "powerup")


def settings(args):
    p, s, station = lo.settings(args)
    f = p["FTARGET"] - p["F0"]
    w = 2*np.pi*f
    p["LANT"] = CONFIG["LANT"]
    p["CANTSTRAY"] = CONFIG["CANTSTRAY"]
    p["RANT"] = w * p["LANT"] / args.coil_q
    p["RSHUNT"] = CONFIG["local_ohms" if args.gain == "local" else "open_ohms"]
    y = 1 / (p["RANT"] + 1j*w*p["LANT"]) + load_path(f, p)[0]
    p["CANT"] = float(-y.imag / w - p["CANTSTRAY"] + args.trim_pf * 1e-12)
    if p["CANT"] <= 0:
        raise ValueError("RF trim leaves no positive tuning capacitance")
    for name in bench.STATIONS:
        if s["A_" + name]:
            s["A_" + name] = args.emf_uv * 1e-6
    if args.case in ("image", "image_only", "blocker", "adjacent"):
        offset = {"adjacent": args.spacing_khz * 1000, "blocker": 20000}.get(args.case, 2*p["F0"])
        s["FC_HIGH"] = f + offset
        s["A_HIGH"] = s["A_WANTED"] * 10**(args.interferer_db / 20)
        if args.case == "image_only":
            s["A_WANTED"] = 0
            station = "HIGH"
    return p, s, station


def inputs(args, p, s, model, gui=False, *, extra_ms=0):
    files, stop, nodes = lo.inputs(args, p, s, model)
    files = {k.replace("stage04_", "stage05_"): v for k, v in files.items()}
    nodes[-1:-1] = ["ant", "xic1.rf_in"]
    vectors = " ".join(f"v({node})" for node in nodes) + " i(VSUPPLY)"
    stop += (args.delay_ms + extra_ms) * .001
    output = "receiver_stage05_time.dat" if gui else "time.dat"
    step = lo.PROFILES[args.profile][0]
    # Simulate from power-on, recording just the last window and a small guard.
    start = max(0., args.delay_ms * .001 - 10e-6)
    body = (f"save {vectors}\ntran 10n {stop:.15g} {start:.15g} {step:.15g}\n"
            f"wrdata {output} {vectors}")
    if gui:
        body += gui_plots(p, s)
    files["stage05_control.inc"] = bench.control(body)
    return files, stop, nodes


def gui_plots(p, s):
    f = p["FTARGET"] - p["F0"]
    high = max((s["FC_" + n] for n in bench.STATIONS if s["A_" + n]), default=f)
    return f"""
let loop_uv = 1e6*v(ant)
let audio_mv = 1e3*v(audio)
plot v(pad) xlimit 0 100u
plot loop_uv xlimit 2.49m 2.5m
plot audio_mv xlimit 0.5m 2.5m
linearize v(src) v(ant) v(xic1.xcore.mix_out) v(xic1.if_out) v(audio)
set specwindow=hanning
fft v(src) v(ant) v(xic1.xcore.mix_out) v(xic1.if_out) v(audio)
let emf_db = db(v(src))
let loop_db = db(v(ant))
let mix_db = db(v(xic1.xcore.mix_out))
let if_db = db(v(xic1.if_out))
let audio_db = db(v(audio))
plot emf_db loop_db xlimit {f-60000:g} {max(f, high)+60000:g}
plot mix_db if_db xlimit 400k 510k
plot audio_db xlimit 500 15k"""


def arguments(argv=None, *, board_filter=False, selectivity=False, agc=False, receiver_only=False):
    description = __doc__
    if board_filter:
        description = ("Stage 05C IF selectivity. Default compares loaded IF and audio responses."
                       if selectivity else "Stage 05B loaded audio filter. Default is a short AC sweep.")
        description += " Use --analysis receiver for a full transient."
    if agc:
        description = ("Stage 05D IF gain control. Default tests one AM carrier. "
                       "Use --analysis step for attack and release, or receiver for the full radio.")
    if receiver_only:
        description = "Stage 05E full radio. Use review_stage05e_receiver.py for the saved results."
    parser = argparse.ArgumentParser(description=description)
    action = lo.receiver_options(parser)
    action.add_argument("--read-gui", action="store_true", help="Measure the last matching Xschem run without simulating")
    if receiver_only:
        parser.add_argument("--analysis", choices=("receiver",), default="receiver")
        parser.add_argument("--trial-filter", action="store_true",
                            help="Try the alternative first pair of external audio capacitors")
        parser.set_defaults(if_only=False)
    elif agc:
        parser.add_argument("--analysis", choices=("am", "step", "receiver"))
        parser.add_argument("--if-mv", type=float, help="AM fixture carrier in mV peak (default 5.4)")
        parser.add_argument("--fixed-gain", action="store_true",
                            help="AM fixture only, remove the AGC cell for comparison")
        parser.add_argument("--floor-gate", choices=("supply", "bias", "replica"), default="supply",
                            help="Short batch bench only, compare alternative gate biases on FLOOR")
        parser.set_defaults(if_only=False)
    elif board_filter:
        action.add_argument("--analysis", choices=("ac", "receiver"))
        if selectivity:
            parser.add_argument("--if-only", action="store_true",
                                help="Retune the IF and keep the Stage 05B audio filter")
            parser.set_defaults(input=None)
        else:
            parser.add_argument("--input", type=Path, help="Stage 05 result.json for AC projection")
    else:
        action.add_argument("--analysis", choices=("ac", "mixer", "receiver"),
                            help="Default AC uses no PDK. Mixer freezes LO low/high. Receiver runs a long transient.")
    parser.add_argument("--case", choices=CASES, default="nominal", help="RF scene for the receiver")
    parser.add_argument("--emf-uv", type=float, default=CONFIG["emf_uv_peak"],
                        help="Peak carrier voltage induced in the coil, in microvolts")
    parser.add_argument("--gain", choices=("dx", "local"), default="dx")
    parser.add_argument("--coil-q", type=float, default=CONFIG["coil_q"])
    parser.add_argument("--trim-pf", type=float, default=0., help="Additive RF capacitance error in pF")
    parser.add_argument("--interferer-db", type=float, help="Relative EMF, default +20 for blocker and 0 otherwise")
    parser.add_argument("--spacing-khz", type=int, choices=(-10, -9, 9, 10), help="Signed adjacent offset")
    parser.add_argument("--delay-ms", type=int, default=0,
                        help="Extra settling time in ms, keeping the whole transient" if receiver_only
                        else "Extra settling time for AM or batch receiver" if agc
                        else "Additional simulated startup time for powerup")
    args = lo.arguments(argv, parser)
    args.analysis = args.analysis or ("receiver" if args.prepare_only or args.read_gui
                                      else "am" if agc else "ac")
    if agc:
        if args.fixed_gain and (args.analysis != "am" or args.prepare_only or args.read_gui):
            parser.error("--fixed-gain is for the command-line AM fixture only")
        if args.floor_gate != "supply" and (args.analysis == "receiver" or args.fixed_gain
                                             or args.read_gui or args.prepare_only):
            parser.error("Alternate floor gates require the short batch bench with AGC")
        if args.if_mv is not None and (args.analysis != "am" or not np.isfinite(args.if_mv) or args.if_mv <= 0):
            parser.error("--if-mv requires a positive AM fixture level")
        if args.if_mv is None:
            args.if_mv = 5.4
    if board_filter and args.input and (args.analysis != "ac" or args.check_netlist or args.netlist):
        parser.error("--input is for the short Stage 05B AC experiment")
    if (board_filter or agc) and args.analysis != "receiver" and not (args.netlist or args.check_netlist):
        if (args.case != "nominal" or args.rf_khz != 1000 or args.gain != "dx"
                or args.cap_pf is not None or args.emf_uv != CONFIG["emf_uv_peak"]
                or args.trim_pf or args.coil_q != CONFIG["coil_q"] or args.q != 50
                or args.ramp_us != 10 or (board_filter and (args.reuse or args.profile != "standard"))):
            parser.error("RF scene and tuning options require --analysis receiver")
    if board_filter and args.analysis == "ac" and not (args.netlist or args.check_netlist):
        if selectivity and args.if_only:
            parser.error("AC already compares both variants. Use --if-only for the receiver.")
        if not selectivity and args.corner != "tt" and not (args.raw_models or args.pdk_library):
            parser.error("Select MOS models to change the driver corner")
    if not (np.isfinite(args.emf_uv) and args.emf_uv > 0 and np.isfinite(args.trim_pf)
            and np.isfinite(args.coil_q) and args.coil_q > 0 and args.temp > -273.15):
        parser.error("Check EMF, trim, coil Q and temperature")
    if args.interferer_db is not None and args.case not in ("image", "image_only", "blocker", "adjacent"):
        parser.error("Use --interferer-db with an image, blocker or adjacent case")
    if args.interferer_db is None:
        args.interferer_db = 20. if args.case == "blocker" else 0.
    if not -120 <= args.interferer_db <= 120:
        parser.error("Choose an interferer between -120 and 120 dB")
    if args.spacing_khz is not None and args.case != "adjacent":
        parser.error("--spacing-khz applies to adjacent only")
    args.spacing_khz = args.spacing_khz or 10
    if receiver_only:
        if args.delay_ms < 0:
            parser.error("--delay-ms must be nonnegative")
    elif agc and args.delay_ms:
        if args.delay_ms < 0 or args.analysis == "step" or (
                args.analysis == "receiver" and (args.prepare_only or args.read_gui)):
            parser.error("Use a positive --delay-ms with AM or the batch receiver")
    elif args.delay_ms and (args.delay_ms < 0 or args.case != "powerup" or args.prepare_only or args.read_gui
                            or args.analysis != "receiver"):
        parser.error("Use a positive --delay-ms with --analysis receiver --case powerup")
    if args.analysis != "receiver" and args.case not in ("nominal", "three_low", "three_wanted", "three_high"):
        parser.error("Use --analysis receiver or --prepare-only to apply a transient RF scene")
    return args


def strongest_other(bins, wanted):
    """Exclude DC and the wanted tone. Include beats, harmonics and sidebands."""
    rest = bins.copy()
    rest[wanted] = 0
    index = 1 + int(np.argmax(rest[1:]))
    margin = 20 * np.log10(max(bins[wanted], 1e-30) / max(rest[index], 1e-30))
    return dict(hz=500*index, peak_v=float(rest[index]), below_selected_db=float(margin))


def analyze(data, args, p, signals, station, stop):
    """Keep Stage 04 LO/IF/audio definitions and add RF measurements at the gate."""
    if data.ndim != 2 or data.shape[1] != 17 or len(data) < 100:
        raise ValueError("Unexpected Stage 05 trace dimensions")
    delay = args.delay_ms * .001
    if delay:
        if data[0, 0] > delay or data[-1, 0] < stop - 1e-12:
            raise ValueError("Missing delayed measurement window")
        data[:, 0] -= delay
    result = lo.measure(data, args, p, signals, station, stop-delay)
    if delay and "regular_clock_from_us" in result["lo"]:
        # Only the saved tail is available. Do not infer oscillator startup from it.
        del result["lo"]["regular_clock_from_us"]
    result["window_start_ms"] = args.delay_ms + .5
    result["gain"] = args.gain
    t = data[:, 0]
    grid = .0005 + np.arange(bench.COUNT)*(.002/bench.COUNT)
    rf = {}
    for key, column in (("emf", 11), ("loop", 13), ("gate", 14)):
        y = np.interp(grid, t, data[:, column])
        spectrum = 2 * abs(np.fft.rfft(y-y.mean())) / len(grid)
        for name in bench.STATIONS:
            if signals["A_"+name]:
                f = signals["FC_"+name]
                rf.setdefault(name, {})[key+"_peak_v"] = float(spectrum[round(.002*f)])
    result["rf"] = rf
    audio = result["audio"]
    samples = np.interp(grid, t, data[:, -2])
    bins = 2 * abs(np.fft.rfft(samples-samples.mean())[:41]) / len(grid)
    audio["peaks_v_500hz_to_20khz"] = bins[1:].tolist()
    if len(rf) > 1:
        wanted = int(signals["FM_" + station] / 500)
        other = strongest_other(bins, wanted)
        audio["strongest_other"] = other
        audio["passes_station_tones"] = audio["passes_audio"]
        audio["passes_audio"] = bool(audio["passes_audio"] and other["below_selected_db"] > 20)
        result["pass"] = result["pass"] and audio["passes_audio"]
        # A possible post-detector filter target, applied to measured line
        # amplitudes only. Never use this estimate to pass the receiver.
        target = 1 / np.sqrt(1 + (np.arange(len(bins))*500 / 4800.)**8)
        audio["what_if_4pole_4800hz"] = strongest_other(bins*target, wanted)
    if args.case == "image_only":
        # This control intentionally has no wanted station. Its absolute audio
        # cannot be scored against the minimum wanted-audio requirement.
        result["pass"] = None
        result["audio"].pop("passes_audio")
    return result


def read_gui(folder, files, nodes, reference=BASE, *, stage="stage05"):
    """Require the same GUI circuit, include files and column order before measuring."""
    data = folder / f"receiver_{stage}_time.dat"
    netlist = folder / f"receiver_{stage}_gui.spice"
    if not netlist.is_file() or not data.is_file():
        raise FileNotFoundError(f"Netlist with -N {netlist.name} and simulate in Xschem first")
    check_agreement(reference, netlist)
    for name, expected in files.items():
        path = folder / name
        if not path.is_file() or path.read_text() != expected:
            raise ValueError(f"Different {name}. Use the same options as --prepare-only")
        if path.stat().st_mtime_ns > data.stat().st_mtime_ns:
            raise ValueError(f"{name} was written after the GUI waveform")
    if netlist.stat().st_mtime_ns > data.stat().st_mtime_ns:
        raise ValueError("GUI netlist is newer than the waveform")
    with data.open() as stream:
        header = stream.readline().lower().split()
    if header != ["time"] + [f"v({node})" for node in nodes] + ["i(vsupply)"]:
        raise ValueError("Unexpected GUI waveform columns")
    return data


def run(args):
    if args.netlist or args.check_netlist:
        regenerate(args.xschem, check=args.check_netlist, stage="stage05")
        return
    p, signals, station = settings(args)
    dial = p["FTARGET"] - p["F0"]
    print(f'Dial {dial/1000:g} kHz | LO target {p["FTARGET"]/1000:g} kHz | '
          f'RF {p["CANT"]*1e12:.3f} pF | LO {p["CTUNE"]*1e12:.3f} pF | {args.gain}')
    if args.analysis != "receiver":
        run_ac(args, p)
        return
    model = bench.resolve_models(args.raw_models, args.pdk_library)
    files, stop, nodes = inputs(args, p, signals, model, gui=args.prepare_only or args.read_gui)
    if args.prepare_only:
        for name, contents in files.items():
            (bench.GUI / name).write_text(contents)
        print(f"Prepared receiver_stage05_tb.sch for {args.case}. No simulation started.")
        return
    if args.read_gui:
        path = read_gui(bench.GUI, files, nodes)
        work = WORK / "gui" / args.case
        meta = {"source": "Xschem", "models": {k: v for k, v in model.items() if k != "path"}}
    else:
        files["circuit.spice"] = BASE.read_text()
        work, _, _, meta = lo.simulate_files(args, files, nodes, stop, model, WORK, "stage05_params.inc")
        path = work / "time.dat"
    data = np.loadtxt(path, skiprows=1)
    result = analyze(data, args, p, signals, station, stop)
    result["simulation"] = meta
    bench.dump(work / "result.json", result)
    print(json.dumps({key: result[key] for key in ("pass", "mean_lo_hz", "rf", "audio")}, indent=2))
    receiver_plot(data, result, work / "receiver.svg")
    print("Result", work / "result.json")
    print("Spectra", work / "receiver.svg")
    return result


if __name__ == "__main__":
    result = run(arguments())
    if result is not None and result["pass"] is False:
        raise SystemExit("Outside receiver screen. Inspect the oscillator and audio results.")
