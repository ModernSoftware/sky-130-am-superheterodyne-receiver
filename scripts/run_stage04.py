"""Stage 04 one-pin LC oscillator and complete superheterodyne bench."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import time

import run_stage03 as bench
import numpy as np
from models import CORNERS
from netlist_stage03 import logical_netlist, regenerate

ROOT = bench.ROOT
WORK = ROOT / "build/stage04"
BASE = bench.GUI / "receiver_stage04_tb.spice"
PROFILES = {
    "standard": (6e-9, ".options reltol=1e-4 vntol=1e-7 abstol=1e-13 chgtol=1e-14"),
    "fine": (3e-9, ".options reltol=3e-5 vntol=3e-8 abstol=3e-14 chgtol=1e-14"),
}
# The fixture uses the same pad, oscillator, tank and loaded mixer subcircuits.
# Terminate the RF input and approximate the IF input capacitance for fast sweeps.
FIXTURE = """Stage 04 loaded LO startup
.include stage04_params.inc
.include stage04_models.inc
.temp {TEMP_C}
VSUPPLY vdd 0 PWL(0 0 {TRAMP} {VDDVAL})
XTANK pad vdd 0 lo_tank_s4
XP1 pad tank 0 tt_analog_path
XOSC tank lo_drive vdd 0 oscillator_s4
XMIX rf lo_drive mix_out vdd 0 rf_mixer_s3b
CRF rf 0 {CRFEXT}
CLOAD mix_out 0 {CINT}
.include stage04_control.inc
"""


def fixture(netlist):
    blocks = re.findall(r"(?ms)^\.subckt .*?^\.ends\b[^\n]*", netlist)
    if not blocks:
        raise ValueError("Missing Xschem subcircuits")
    return FIXTURE + "\n".join(blocks) + "\n.end\n"


def rf_section(rf_khz):
    """Required RF gang in pF for the assumed 240 uH, 15 pF antenna model."""
    return 1e12 / ((2*np.pi*rf_khz*1e3)**2 * 240e-6) - 15


def shaped_section(rf_khz, table):
    """Piecewise linear LO plate law in RF capacitance, not in frequency."""
    keys = sorted(map(int, table), reverse=True)
    return np.interp(rf_section(rf_khz), rf_section(np.array(keys)),
                     [table[str(f)] for f in keys])


def settings(args):
    params = json.loads((ROOT / "config/stage03d.json").read_text())
    lo = json.loads((ROOT / "config/stage04.json").read_text())
    table = lo.pop("tuning_pf")
    params.update(lo)
    sources = json.loads((ROOT / "config/rf_signals.json").read_text())
    station = {"three_low": "low", "three_high": "high"}.get(args.case, "wanted")
    three = args.case.startswith("three")
    if three:
        sources["FM_LOW"] = 4000
        rf = int(sources["FC_" + station.upper()] / 1000)
    else:
        rf = args.rf_khz
        sources["FC_WANTED"] = rf * 1000
    mode = "three" if three else "single"
    if args.case in ("no_rf", "startup"):
        mode = "no_rf"
    signals = bench.stimulus(mode, station, sources)
    target = signals.pop("FLO")
    for key in ("LO_EDGE", "LO_LEVEL"):
        signals.pop(key)
    cap = args.cap_pf if args.cap_pf is not None else float(shaped_section(rf, table))
    params.update(CTUNE=cap * 1e-12, FTARGET=target, VDDVAL=args.vdd,
                  TEMP_C=args.temp, QTANK=args.q, TRAMP=args.ramp_us * 1e-6)
    # Keep the slow IF coupling capacitors at their DC solution for reception.
    # Power-up cases use an unpowered DC solution, without tank initial conditions.
    params["VSTART"] = 0 if args.case in ("startup", "powerup") else args.vdd - 0.0001
    return params, signals, station.upper()


def inputs(args, params, signals, model, gui=False):
    startup = args.case == "startup"
    step, options = PROFILES[args.profile]
    stop = params["TRAMP"] + 170e-6 if startup else 2.5e-3
    core = "" if startup else "xic1.xcore."
    nodes = ["vdd", "pad", "tank" if startup else "xic1.tank"]
    nodes += [core + node for node in ("xosc.gate", "xosc.inv", "xosc.drive", "lo_drive",
                                      "xmix.lo_a", "xmix.lo_b", "mix_out")]
    if not startup:
        nodes += ["src", "xic1.if_out", "audio"]
    vectors = " ".join(f"v({node})" for node in nodes) + " i(VSUPPLY)"
    output = "receiver_stage04_time.dat" if gui else "time.dat"
    body = (f"save {vectors}\ntran 10n {stop:.15g} 0 {step:.15g}\n"
            f"wrdata {output} {vectors}")
    if gui:
        body += """
plot v(pad) v(xic1.xcore.lo_drive) xlimit 0 100u
plot v(pad) v(xic1.xcore.xmix.lo_a) v(xic1.xcore.xmix.lo_b) xlimit 2.49m 2.5m
plot v(audio) xlimit 0.5m 2.5m
linearize v(src) v(xic1.xcore.mix_out) v(xic1.if_out) v(audio)
set specwindow=hanning
fft v(src) v(xic1.xcore.mix_out) v(xic1.if_out) v(audio)
plot db(v(xic1.xcore.mix_out)) db(v(xic1.if_out)) xlimit 405k 505k
plot db(v(audio)) xlimit 500 20k"""
    files = bench.includes(params, signals, model, "quick", args.corner)
    files = {k.replace("stage03_", "stage04_"): v for k, v in files.items()}
    files["stage04_control.inc"] = bench.control(body)
    files["stage04_params.inc"] += options + "\n"
    if params["VSTART"] > 0:
        files["stage04_params.inc"] += (
            ".nodeset v(audio)=.7 v(xic1.audio_core)=.7 v(xic1.xcore.xif.xdet.lp2)=.7\n"
            "+ v(xic1.xcore.xif.xdet.lp1)=1.05 v(xic1.xcore.xif.xdet.raw)=1.4\n"
        )
    files[".spiceinit"] += "set num_threads=1\n"
    return files, stop, nodes


def input_digest(files, version, provenance):
    data = json.dumps([files, version, provenance], sort_keys=True).encode()
    return hashlib.sha256(data).hexdigest()


def find_completed(work, files, version, provenance):
    """Prefer the exact run, then try older Xschem formatting in this case/profile."""
    current = logical_netlist(files["circuit.spice"])
    # Retain existing run IDs. Recompute each candidate's full input hash with
    # the original wrapping, but with today's includes, simulator and models.
    stamps = work.parent.glob("*/complete.json")
    for stamp in sorted(stamps, key=lambda path: path.parent != work):
        folder = stamp.parent
        if not (folder / "time.dat").is_file():
            continue
        try:
            circuit = (folder / "circuit.spice").read_text()
            meta = json.loads(stamp.read_text())
        except (OSError, ValueError):
            continue
        if not isinstance(meta, dict) or current != logical_netlist(circuit):
            continue
        digest = input_digest({**files, "circuit.spice": circuit}, version, provenance)
        if folder.name == digest[:16] and meta.get("sha256") == digest:
            return folder, meta


def simulate(args, params, signals, model):
    files, stop, nodes = inputs(args, params, signals, model)
    netlist = BASE.read_text()
    files["circuit.spice"] = fixture(netlist) if args.case == "startup" else netlist
    return simulate_files(args, files, nodes, stop, model, WORK, "stage04_params.inc")


def simulate_files(args, files, nodes, stop, model, root, params_file):
    """Run either receiver with its own includes and result directory."""
    program = shutil.which(args.ngspice)
    if not program:
        raise FileNotFoundError(args.ngspice)
    program = str(Path(program).resolve())
    version = subprocess.check_output([program, "--version"], text=True)
    if "Compiled with KLU" in version:
        files[params_file] += ".options klu\n"
    provenance = {k: v for k, v in model.items() if k != "path"}
    provenance.update(bench.passives_stage03.provenance(model))
    digest = input_digest(files, version, provenance)
    work = root / args.case / args.profile / digest[:16]
    if args.reuse:
        match = find_completed(work, files, version, provenance)
        if match:
            saved, meta = match
            print("Reusing", saved)
            return saved, nodes, stop, meta
    work.mkdir(exist_ok=True, parents=True)
    stamp = work / "complete.json"
    data = work / "time.dat"
    stamp.unlink(missing_ok=True)
    data.unlink(missing_ok=True)
    for name, contents in files.items():
        (work / name).write_text(contents)
    start = time.monotonic()
    rc, log = bench.run_logged([program, "-b", "circuit.spice"], work, stop_time=stop)
    if rc or re.search(bench.BAD, log) or not data.exists():
        raise RuntimeError(f"Simulation failed, see {work}/ngspice.log")
    meta = {"sha256": digest, "elapsed_s": time.monotonic() - start,
            "ngspice": next(x.strip("* ") for x in version.splitlines() if "ngspice-" in x),
            "models": provenance}
    bench.dump(stamp, meta)
    return work, nodes, stop, meta


def rising(t, x, threshold):
    i = np.flatnonzero((x[:-1] < threshold) & (x[1:] >= threshold))
    return t[i] + (threshold - x[i]) * (t[i+1] - t[i]) / (x[i+1] - x[i])


def oscillator(data, params):
    """Frequency from the sinusoidal pad, duty and activity from the switching nodes."""
    t, vdd, pad, tank, gate, inv, drive, lo, a, b = data[:, :10].T
    supply = params["VDDVAL"]
    target = params["FTARGET"]
    late = t >= t[-1] - 30e-6
    prior = (t >= t[-1] - 60e-6) & ~late
    pp = float(np.ptp(pad[late]))
    mid = (pad[late].max() + pad[late].min()) / 2
    edges = rising(t[late], pad[late], mid)
    periods = np.diff(edges)
    hz = float(1 / periods.mean()) if len(periods) else 0.
    result = {
        "frequency_hz": hz,
        "error_hz": hz - target,
        "pad_vpp": pp,
        "pad_change_vpp": float(pp - np.ptp(pad[prior])),
        "pad_range_v": [float(pad.min()), float(pad.max())],
        "pad_max_above_supply_v": float(np.max(pad - vdd)),
        "cycles_in_last_30us": len(periods),
        "period_spread_ns": float(np.ptp(periods) * 1e9) if len(periods) else None,
    }
    # Both MOSFETs in each CMOS inverter share gate and drain. Their sources
    # and bulks are on the local rails. Include startup, not just steady state.
    peaks = {}
    for name, g, d in (("sense", gate, inv), ("return", inv, drive),
                       ("mixer_a", lo, a), ("mixer_b", a, b)):
        peaks[name] = {
            "abs_vgs_v": float(max(abs(g).max(), abs(g-vdd).max())),
            "abs_vds_v": float(max(abs(d).max(), abs(d-vdd).max())),
            "abs_vgd_v": float(abs(g-d).max()),
        }
    result["inverter_peaks"] = peaks
    started = False
    if len(periods) > 10:
        grid = np.linspace(edges[0], edges[-1], 8192, endpoint=False)
        clock_a = np.interp(grid, t, a) > supply/2
        clock_b = np.interp(grid, t, b) > supply/2
        result["mixer_a_duty"] = float(np.mean(clock_a))
        result["mixer_b_duty"] = float(np.mean(clock_b))
        result["opposite_fraction"] = float(np.mean(clock_a != clock_b))
        result["supply_ua"] = float(-np.mean(np.interp(grid, t, data[:, -1])) * 1e6)
        # First rising edge in the final uninterrupted run of regular cycles.
        ts = rising(t, lo, supply/2)
        irregular = np.flatnonzero(abs(np.diff(ts)*hz - 1) > .05)
        regular = ts[irregular[-1]+1:] if irregular.size else ts
        if len(regular) >= len(periods) - 1 and t[-1] - regular[-1] < 1.1 / hz:
            result["regular_clock_from_us"] = float(regular[0] * 1e6)
            started = True
    result["oscillating"] = bool(
        started and pp > .15 and abs(result["pad_change_vpp"]) < .05 * pp
        and abs(hz - target) < .05 * target and np.ptp(periods)*hz < .01
        and all(.4 <= result[k] <= .6 for k in ("mixer_a_duty", "mixer_b_duty"))
        and result["opposite_fraction"] > .95
    )
    result["within_half_band"] = abs(hz - target) < 5000
    return result


def reception(data, signals, station, frequency):
    # RF modulation is coherent over 2 ms. A free-running LO need not be.
    start, duration = .0005, .002
    grid = start + np.arange(bench.COUNT) * (duration / bench.COUNT)
    # Restrict all projections to the settled interval. The measured IF may
    # be off the FFT grid, so remove DC before evaluating that coefficient.
    t = data[:, 0]
    window = (t > start) & (t < start + duration)
    interior = t[window]

    def peak_at(column, hz):
        signal = data[:, column]
        endpoints = np.interp([start, start + duration], t, signal)
        samples = np.r_[endpoints[0], signal[window], endpoints[1]]
        times = np.r_[start, interior, start + duration]
        dc = np.sum(np.diff(times) * (samples[1:] + samples[:-1])) / (2 * duration)
        return bench.project_tone(times, samples - dc, hz, start, duration)

    audio = np.interp(grid, t, data[:, -2])
    spectrum = 2 * abs(np.fft.rfft(audio - audio.mean())) / len(grid)
    peak = float(max(spectrum[1:41]))
    result = {"largest_audio_bin_v": peak, "audio_dc_v": float(audio.mean())}
    active = [n for n in bench.STATIONS if signals["A_" + n] > 0]
    if not active:
        result["passes_audio"] = peak < 1e-6
        return result
    lines = {}
    for name in active:
        fm = signals["FM_" + name]
        if_hz = abs(frequency - signals["FC_" + name])
        lines[name] = {
            "tone_hz": fm,
            "audio_peak_v": float(spectrum[round(duration * fm)]),
            "if_hz": if_hz,
            "mixer_peak_v": peak_at(10, if_hz),
            "filtered_peak_v": peak_at(12, if_hz),
        }
    result["stations"] = lines
    selected = lines[station]["audio_peak_v"]
    fm = lines[station]["tone_hz"]
    projection = peak_at(-2, fm)
    result["tone_projection_difference_v"] = float(abs(projection - selected))
    passes = selected > 100e-6 and abs(projection - selected) < .01 * selected
    if len(active) == 1:
        harmonics = [spectrum[round(duration * fm * h)] for h in range(2, 6)]
        ratio = float(100 * np.linalg.norm(harmonics) / max(selected, 1e-30))
        result["harmonic_ratio_percent"] = ratio
        passes = passes and ratio < 5
    else:
        for name in active:
            if name != station:
                line = lines[name]
                margin = 20 * np.log10(max(selected, 1e-30) / max(line["audio_peak_v"], 1e-30))
                line["below_selected_db"] = float(margin)
                passes = passes and margin > 20
    result["passes_audio"] = bool(passes)
    return result


def measure(data, args, params, signals, station, stop):
    if not np.all(np.isfinite(data)) or not np.all(np.diff(data[:, 0]) > 0):
        raise ValueError("Invalid ngspice samples")
    if data[0, 0] > 1e-12 or data[-1, 0] < stop - 1e-12:
        raise ValueError("Incomplete transient")
    lo = oscillator(data, params)
    result = {"case": args.case, "profile": args.profile, "corner": args.corner,
              "params": params, "signals": signals, "selected": station, "lo": lo}
    result["pass"] = lo["oscillating"] and lo["within_half_band"]
    if args.case != "startup":
        # Estimate the mean translation frequency over the entire audio window.
        late = data[:, 0] >= .0005
        pad = data[late, 2]
        edges = rising(data[late, 0], pad, (pad.max() + pad.min()) / 2)
        frequency = float(1 / np.diff(edges).mean()) if len(edges) > 1 else 0.
        result["mean_lo_hz"] = frequency
        audio = reception(data, signals, station, frequency)
        result["audio"] = audio
        result["pass"] = bool(result["pass"] and abs(frequency - params["FTARGET"]) < 5000
                              and audio["passes_audio"])
    return result


def plot_trace(work, data, result):
    """Keep an overview beside each result, including cases outside the screen."""
    plt = bench.plt
    t = data[:, 0]
    p = result["params"]
    lo = result["lo"]
    nrows = 3 if "audio" in result else 2
    fig, axes = plt.subplots(nrows, 1, figsize=(10, nrows*2.65), layout="constrained")
    navy, teal, amber = "#1b4468", "#008576", "#b55b17"
    # Min/max buckets preserve the growing envelope without drawing every cycle.
    stop = min(t[-1], p["TRAMP"] + 130e-6)
    buckets = min(320, max(2, int(stop * p['FTARGET'] / 1.5)))
    times = np.linspace(0, stop, buckets + 1)
    limits = np.searchsorted(t, times)
    samples = data[:limits[-1]+1, 2]
    lower = np.minimum.reduceat(samples, limits[:-1])
    upper = np.maximum.reduceat(samples, limits[:-1])
    axes[0].fill_between(times[:-1]*1e6, lower, upper, color=teal, alpha=.65, label="Tank envelope")
    axes[0].plot(times*1e6, np.interp(times, t, data[:, 1]), color=navy, lw=1.5, label="Supply")
    axes[0].set(xlabel="Time (µs)", ylabel="Voltage (V)", xlim=(0, stop*1e6))
    span = 4 / p["FTARGET"]
    late = t >= t[-1] - span
    for column, color, label in ((8, navy, "Mixer A"), (9, amber, "Mixer B"), (2, teal, "Tank")):
        axes[1].plot((t[late]-t[-1])*1e6, data[late, column], lw=1.35, color=color, label=label)
    axes[1].set(xlabel="Time relative to end (µs)", ylabel="Voltage (V)", xlim=(-span*1e6, 0))
    if "audio" in result:
        grid = np.linspace(.0005, .0025, 4000)
        y = np.interp(grid, t, data[:, -2])
        axes[2].plot(grid*1e3, (y - y.mean())*1e3, lw=1.15, color=navy, label="Audio, DC removed")
        axes[2].set(xlabel="Time (ms)", ylabel="Audio (mV)", xlim=(.5, 2.5))
    for axis in axes:
        axis.grid(alpha=.25)
        axis.margins(y=.16)
        axis.legend(loc="upper right", ncol=3, fontsize=8, borderaxespad=.15)
        axis.spines[["top", "right"]].set_visible(False)
    fig.suptitle(f"Stage 04   /   {result['case']}     •     LO {lo['frequency_hz']/1000:.3f} kHz"
                 f"     •     {lo['pad_vpp']:.3f} Vpp at the pad", color=navy, weight="bold")
    with plt.rc_context({"svg.fonttype": "none", "svg.hashsalt": "stage04"}):
        fig.savefig(work / "waveforms.svg", metadata={"Date": None})
    plt.close(fig)


def run(args, plot=True):
    model = bench.resolve_models(args.raw_models, args.pdk_library)
    params, signals, station = settings(args)
    if args.prepare_only:
        files, _, _ = inputs(args, params, signals, model, gui=True)
        for name, contents in files.items():
            (bench.GUI / name).write_text(contents)
        print(f"Prepared receiver_stage04_tb.sch for {args.case}, "
              f"CTUNE {params['CTUNE']*1e12:.3f} pF, target {params['FTARGET']/1e3:g} kHz")
        return
    work, nodes, stop, meta = simulate(args, params, signals, model)
    data = np.loadtxt(work / "time.dat", skiprows=1)
    if data.shape[1] != len(nodes) + 2:
        raise ValueError("Unexpected ngspice vector count")
    result = measure(data, args, params, signals, station, stop)
    result["simulation"] = meta
    bench.dump(work / "result.json", result)
    if plot:
        plot_trace(work, data, result)
    lo = result["lo"]
    print(f"{args.case}  LO {lo['frequency_hz']/1e3:.3f} kHz  "
          f"error {lo['error_hz']:+.0f} Hz  tank {lo['pad_vpp']:.3f} Vpp  "
          f"oscillating={lo['oscillating']}  within_half_band={lo['within_half_band']}")
    if "audio" in result:
        print(json.dumps(result["audio"], indent=2))
    print("Result", work / "result.json", flush=True)
    return result


def receiver_options(parser):
    """Options shared by the Stage 04 and 05 receivers."""
    parser.add_argument("--raw-models", type=Path)
    parser.add_argument("--pdk-library", type=Path)
    parser.add_argument("--ngspice", default=os.environ.get("NGSPICE", "ngspice"))
    parser.add_argument("--rf-khz", type=int, help="530–1800, interpolating the shaped tuning law between entries")
    parser.add_argument("--cap-pf", type=float, help="External tuning capacitance, excluding board stray")
    parser.add_argument("--corner", choices=CORNERS, default="tt")
    parser.add_argument("--temp", type=float, default=27)
    parser.add_argument("--vdd", type=float, default=1.8)
    parser.add_argument("--q", type=float, default=50)
    parser.add_argument("--ramp-us", type=float, default=10)
    parser.add_argument("--profile", choices=PROFILES, default="standard")
    parser.add_argument("--reuse", action="store_true")
    action = parser.add_mutually_exclusive_group()
    action.add_argument("--prepare-only", action="store_true", help="Prepare full receiver Xschem includes")
    action.add_argument("--check-netlist", action="store_true")
    action.add_argument("--netlist", action="store_true")
    parser.add_argument("--xschem", default=os.environ.get("XSCHEM", "xschem"))
    return action


def arguments(argv=None, parser=None):
    if parser is None:
        parser = argparse.ArgumentParser(description=__doc__)
        receiver_options(parser)
        parser.add_argument("--case", choices=("startup", "nominal", "three_low", "three_wanted",
                                          "three_high", "powerup", "no_rf"), default="startup")
    args = parser.parse_args(argv)
    if args.prepare_only and args.case == "startup":
        parser.error("Choose --case nominal, powerup, three_low, three_wanted, three_high or no_rf for GUI")
    if args.rf_khz is not None and args.case.startswith("three"):
        parser.error("Three-station cases select RF by station name")
    if args.rf_khz is None:
        args.rf_khz = 1000
    if not 530 <= args.rf_khz <= 1800:
        parser.error("RF tuning range is 530 to 1800 kHz")
    values = [args.vdd, args.q, args.ramp_us]
    if args.cap_pf is not None:
        values.append(args.cap_pf)
    if not np.isfinite(args.temp) or not all(np.isfinite(x) and x > 0 for x in values):
        parser.error("Check temperature, VDD, Q, ramp and capacitance")
    if args.case != "startup" and args.ramp_us > 500:
        parser.error("The receiver measurement window starts at 500 us")
    return args


if __name__ == "__main__":
    options = arguments()
    if options.netlist or options.check_netlist:
        regenerate(options.xschem, check=options.check_netlist, stage="stage04")
    else:
        measurement = run(options)
        if measurement is not None and not measurement["pass"]:
            raise SystemExit("Outside the screen. Inspect oscillator activity, tuning and audio separately.")
