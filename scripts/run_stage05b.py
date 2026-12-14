"""Stage 05B. Test the audio filter alone or in the switched receiver."""
import json

import numpy as np

import run_stage05 as rf
from check_stage05b import BASE, CONFIG, WORK, bench, check
from netlist_stage03 import regenerate


def inputs(args, p, signals, model, gui=False):
    """Retain the pad waveform alongside the actual loaded output."""
    files, stop, nodes = rf.inputs(args, p, signals, model)
    files = {k.replace("stage05_", "stage05b_"): v for k, v in files.items()}
    nodes.append("filtered")
    body = files["stage05b_control.inc"].replace("v(audio)", "v(audio) v(filtered)")
    if gui:
        body = body.replace("tran 10n ", "tran 15.2587890625n ")
        body = body.replace("time.dat", "receiver_stage05b_time.dat")
        body = body.replace(".endc", plots(p, signals) + "\n.endc")
    files["stage05b_control.inc"] = body
    files["circuit.spice"] = BASE.read_text()
    return files, stop, nodes


def setup(args, gui=False):
    p, signals, station = rf.settings(args)
    p.update(CONFIG)
    model = bench.resolve_models(args.raw_models, args.pdk_library)
    files, stop, nodes = inputs(args, p, signals, model, gui)
    return p, signals, station, model, files, stop, nodes


def audio_plots(start, end, extra="", fft_extra="", plots_extra=""):
    """Shared ngspice display. Both benches use a coherent 2 ms record."""
    return f"""let ts = time[{start},{end}]
let before = v(audio)[{start},{end}]
let after = v(filtered)[{start},{end}]
let before = before - mean(before)
let after = after - mean(after)
{extra}
settype time ts
setscale ts
let pad_mv = 1000*before
let filtered_mv = 1000*after
plot pad_mv filtered_mv
let ts = ts - ts[0]
settype time ts
set specwindow=rectangular
fft before after{fft_extra}
let pad_dbuv = db(1e6*mag(before)+1e-14)
let filtered_dbuv = db(1e6*mag(after)+1e-14)
{plots_extra}
plot pad_dbuv filtered_dbuv xlimit 450 20200"""


def plots(p, signals):
    """GUI only. Keep 2**17 samples starting at 0.5 ms."""
    dial = p["FTARGET"] - p["F0"]
    high = max([dial] + [signals["FC_"+k] for k in bench.STATIONS if signals["A_"+k]])
    head = """plot v(pad) xlimit 0 100u
linearize v(src) v(ant) v(xic1.xcore.mix_out) v(xic1.if_out) v(audio) v(filtered)
"""
    slices = """let emf = v(src)[32768,163839]
let tank_rf = v(ant)[32768,163839]
let mixer = v(xic1.xcore.mix_out)[32768,163839]
let ifsig = v(xic1.if_out)[32768,163839]
let mixer = mixer - mean(mixer)
let ifsig = ifsig - mean(ifsig)"""
    spectra = f"""let emf_db = db(mag(emf)+1e-20)
let loop_db = db(mag(tank_rf)+1e-20)
let mix_db = db(mag(mixer)+1e-20)
let if_db = db(mag(ifsig)+1e-20)
plot emf_db loop_db xlimit {dial-60000:g} {high+60000:g}
plot mix_db if_db xlimit 400k 510k"""
    return head + audio_plots(32768, 163839, slices, " emf tank_rf mixer ifsig", spectra)


def analyze(data, args, p, signals, station, stop):
    """Apply exactly the same receiver screen at the pad and at the load."""
    if data.ndim != 2 or data.shape[1] != 18:
        raise ValueError("Expected pad and filtered audio plus Stage 05 receiver columns")
    # Keep the supply current last. Stage 05 shifts the time origin on delayed runs.
    raw = rf.analyze(np.delete(data, 16, axis=1), args, p, signals, station, stop)
    result = rf.analyze(np.delete(data, 15, axis=1), args, p, signals, station, stop)
    result.update(raw_pass=raw["pass"], raw_audio=raw["audio"])
    # Keep phases so a short, standalone filter bench can reproduce each beat.
    start = result["window_start_ms"] / 1000
    grid = start + np.arange(bench.COUNT)*(.002/bench.COUNT)
    pad = np.interp(grid, data[:, 0], data[:, 15])
    coeff = np.fft.rfft(pad-pad.mean())[1:41]
    result["raw_audio"]["phase_rad_500hz_to_20khz"] = np.angle(coeff).tolist()
    for key in ("raw_audio", "audio"):
        result[key].pop("what_if_4pole_4800hz", None)
    return result


def run(args):
    if args.netlist or args.check_netlist:
        for stage in ("stage05b", "stage05b_replay"):
            regenerate(args.xschem, check=args.check_netlist, stage=stage)
        return
    if args.analysis == "ac":
        check(args)
        return
    gui = args.prepare_only or args.read_gui
    p, signals, station, model, files, stop, nodes = setup(args, gui)
    if gui:
        files.pop("circuit.spice")
    if args.prepare_only:
        for name, contents in files.items():
            (bench.GUI / name).write_text(contents)
        print(f"Prepared {args.case}. Netlist and simulate receiver_stage05b_tb.sch "
              "with -N receiver_stage05b_gui.spice in Xschem.")
        return
    if args.read_gui:
        path = rf.read_gui(bench.GUI, files, nodes, BASE, stage="stage05b")
        work = WORK / "gui" / args.case
        meta = {"source": "Xschem", "models": {k: v for k, v in model.items() if k != "path"}}
    else:
        work, _, _, meta = rf.lo.simulate_files(
            args, files, nodes, stop, model, WORK, "stage05b_params.inc")
        path = work / "time.dat"
    data = np.loadtxt(path, skiprows=1)
    result = analyze(data, args, p, signals, station, stop)
    result["simulation"] = meta
    bench.dump(work / "result.json", result)
    from plot_stage05b import comparison
    comparison(data, result, work / "receiver.svg")
    for key, label in (("raw_audio", "Pad"), ("audio", "Filtered")):
        a = result[key]
        other = a.get("strongest_other")
        line = a.get("stations", {}).get(station)
        level = line["audio_peak_v"] if line else a["largest_audio_bin_v"]
        print(f"{label}  {level*1e3:.4f} mV peak", end="")
        if other:
            print(f'  |  {other["hz"]} Hz is {other["below_selected_db"]:.2f} dB below selected', end="")
        print()
    print(f'Pad screen {result["raw_pass"]}  |  Filtered receiver screen {result["pass"]}')
    print("Measurements and plots", work)
    return result


if __name__ == "__main__":
    result = run(rf.arguments(board_filter=True))
    if result is not None and result["pass"] is False:
        raise SystemExit("Outside filtered receiver screen. Inspect result.json.")
