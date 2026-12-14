"""Stage 05E receiver with the same AGC as the short IF fixture."""
from copy import copy

import numpy as np

from netlist_stage03 import regenerate
from plot_stage05b import comparison
from plot_stage05e_receiver import HEADER, plot_trajectory, trajectory
import run_stage05d as radio

STAGE = "stage05e"
bench = radio.bench
BASE = bench.GUI / "receiver_stage05e_tb.spice"
WORK = bench.ROOT / "build/stage05e/receiver"
TRIAL_FILTER = {"CFA": 3.0e-9, "CGA": 1.6e-9}


def arguments(argv=None):
    return radio.rf.arguments(argv, receiver_only=True)


def setup(args, gui=False):
    # Extend the run and move the Xschem FFT slices together. Keep t=0 so the
    # same trace also answers the original 05D startup question.
    source = copy(args)
    source.delay_ms = 0
    return radio.setup(source, gui, stage=STAGE, base=BASE, extra_ms=1+args.delay_ms,
                       board_changes=TRIAL_FILTER if args.trial_filter else None)


def simulate(args):
    p, signals, station, model, files, stop, nodes = setup(args, args.read_gui or args.prepare_only)
    root = WORK / "trial_filter" if args.trial_filter else WORK
    return radio.acquire(args, STAGE, BASE, root, model, files, stop, nodes, (p, signals, station))


def if_envelope(samples, carrier):
    """Measure a 1 kHz AM envelope around the measured IF, which can fall between bins."""
    spectrum = np.fft.fft((samples - samples.mean()) * carrier) * (2 / len(samples))
    offsets = np.arange(-20, 21)  # Same ±10 kHz band as the isolated 05E bench.
    baseband = np.zeros(1024, complex)
    baseband[offsets] = spectrum[offsets]
    env = abs(np.fft.ifft(baseband)) * len(baseband)
    bins = abs(np.fft.rfft(env)) * (2 / len(env))
    return {
        "carrier_peak_mv": float(1e3 * abs(spectrum[0])),
        "depth_percent": float(100 * bins[2] / max(env.mean(), 1e-20)),
        "h2_h5_percent": float(100 * np.linalg.norm(bins[4:11:2]) / max(bins[2], 1e-20)),
    }


def diagnostics(data, window):
    """Save phase for listening and distinguish IF distortion from recovered audio."""
    grid = window["window_start_ms"] / 1000 + np.arange(bench.COUNT)*(.002/bench.COUNT)
    signal = np.interp(grid, data[:, 0], data[:, 16])
    coeff = np.fft.rfft(signal-signal.mean())[1:41]
    window["audio"]["phase_rad_500hz_to_20khz"] = np.angle(coeff).tolist()
    stations = window["audio"].get("stations", {})
    if len(stations) == 1 and window["lo"]["oscillating"]:
        line = stations[window["selected"]]
        if line["tone_hz"] == 1000:
            carrier = np.exp(-2j * np.pi * line["if_hz"] * (grid - grid[0]))
            for key, column in (("if_out", 12), ("isolated", 18)):
                samples = np.interp(grid, data[:, 0], data[:, column])
                window["agc"][key] = if_envelope(samples, carrier)


def analyze(data, args, p, signals, station, stop):
    """Keep the established two-window screen and compare against 1.5–3.5 ms."""
    if (data.ndim != 2 or data.shape[1] != 20 or len(data) < 100
            or abs(data[0, 0]) > 1e-12 or abs(data[-1, 0] - stop) > 1e-12
            or abs(stop - (.0035 + .001*args.delay_ms)) > 1e-12):
        raise ValueError("Expected a complete Stage 05E receiver trace from t=0")
    result = radio.analyze(data, args, p, signals, station, stop)
    result["variant"] = "agc_s5e"
    if args.trial_filter:
        result["trial_filter"] = TRIAL_FILTER
    diagnostics(data, result)
    if args.delay_ms:
        # Keep both ends of the integration interval even for adaptive timesteps.
        cut = .0035
        i = np.searchsorted(data[:, 0], cut)
        edge = [np.interp(cut, data[:, 0], y) for y in data.T]
        early = copy(args)
        early.delay_ms = 0
        first = radio.analyze(np.vstack((data[:i], edge)), early, p, signals, station, cut)
        diagnostics(data, first)
        result["reference_window"] = {k: first[k] for k in (
            "window_start_ms", "audio", "raw_audio", "pass", "raw_pass", "agc", "mean_lo_hz",
            "target_db", "meets_target") if k in first}
    return result


def run(args):
    if args.netlist or args.check_netlist:
        regenerate(args.xschem, check=args.check_netlist, stage=STAGE)
        return
    simulation = simulate(args)
    if simulation is None:
        return
    return measure(*simulation, args)


def measure(work, path, meta, stop, receiver, args):
    data = np.loadtxt(path, skiprows=1)
    result = analyze(data, args, *receiver, stop)
    result["simulation"] = meta
    trace = trajectory(data, result)
    work.mkdir(exist_ok=True, parents=True)
    np.savetxt(work / "trajectory.csv", trace, delimiter=",", header=HEADER, comments="", fmt="%.9g")
    bench.dump(work / "result.json", result)
    plot_trajectory(trace, result, work / "trajectory.svg")
    windows = [result["reference_window"], result] if args.delay_ms else [result]
    for window in windows:
        start = window["window_start_ms"]
        print(f'{start:g}–{start+2:g} ms   mean LO {window["mean_lo_hz"]/1e3:.3f} kHz')
        if "isolated" in window["agc"]:
            before, after = (window["agc"][k] for k in ("if_out", "isolated"))
            print(f'IF_OUT → isolated   {before["carrier_peak_mv"]:.3f} → '
                  f'{after["carrier_peak_mv"]:.3f} mV peak   envelope H2–H5 '
                  f'{before["h2_h5_percent"]:.2f}% → {after["h2_h5_percent"]:.2f}%')
        radio.report_receiver(window, result["selected"])
    comparison(data, result, work / "receiver.svg", title="Stage 05E")
    print("Measurements and plots", work)
    return result


if __name__ == "__main__":
    record = run(arguments())
    if record and (record["pass"] is False or record.get("meets_target") is False):
        raise SystemExit("Outside the final receiver screen or adjacent-channel target. Inspect result.json.")
