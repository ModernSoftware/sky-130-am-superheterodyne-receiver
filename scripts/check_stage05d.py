"""Reduced transistor bench for the two IF boosters and the level-control loop."""
import numpy as np

import run_stage05 as rf

bench = rf.bench
STAGE = "stage05d_step"
BASE = bench.GUI / "receiver_stage05d_step_tb.spice"
LOW_MV = .54
HIGH_MV = 5.4
RISE_MS = 2
FALL_MS = 10
END_MS = 32
TONE_MS = 6
BLOCK_MS = .2  # exactly 91 carrier cycles
# BP is the shared IF bias. The local PMOS replica is called pb.
GATES = {"supply": "VDD", "bias": "BP", "replica": "pb"}


def fixture(args, gui=False, *, stage=STAGE, base=BASE):
    """An ideal source replaces the output of the loaded IF network."""
    p, _, _ = rf.settings(args)
    model = bench.resolve_models(args.raw_models, args.pdk_library)
    step = args.analysis == "step"
    p["MODDEPTH"] = 0 if step else .5
    ms = END_MS if step else TONE_MS + args.delay_ms
    if step:
        drive = (f"PWL(0 {LOW_MV}m {RISE_MS}m {LOW_MV}m {RISE_MS+.02}m {HIGH_MV}m "
                 f"{FALL_MS}m {HIGH_MV}m {FALL_MS+.02}m {LOW_MV}m)")
    else:
        drive = f"DC {args.if_mv}m"
    files = bench.includes(p, {}, model, "quick", args.corner)
    files = {k.replace("stage03_", stage+"_"): v for k, v in files.items()
             if "signals" not in k}
    files[".spiceinit"] += "set num_threads=1\n"
    fine = args.profile == "fine"
    opts = "reltol=3e-5 vntol=3e-8" if fine else "reltol=1e-4 vntol=1e-7"
    files[stage+"_params.inc"] += (
        f".options {opts} abstol=1e-14 chgtol=1e-16\nVAMP amp 0 {drive}\n")
    text = base.read_text()
    nodes = ["amp", "if_out", "isolated"]
    if args.fixed_gain:
        if text.count("\nXAGC ") != 1:
            raise ValueError("Expected one gain-control cell")
        text = text.replace("\nXAGC ", "\n* XAGC ")
    else:
        nodes.append("xagc.ctrl")
        if args.floor_gate != "supply":
            original = "XFLOOR VDD VDD ctrl VGND"
            if text.count(original) != 1:
                raise ValueError("Expected the standard AGC floor gate")
            text = text.replace(original, f"XFLOOR VDD {GATES[args.floor_gate]} ctrl VGND")
    files["circuit.spice"] = text
    vectors = " ".join(f"v({node})" for node in nodes) + " i(VSUPPLY)"
    path = f"receiver_{stage}_time.dat" if gui else "time.dat"
    body = (f"save {vectors}\ntran 40n {ms}m 0 {35 if fine else 75}n\n"
            f"wrdata {path} {vectors}")
    if gui:
        body += ("\nplot v(amp)\nplot v(xagc.ctrl)\nplot v(isolated)"
                 f"\nplot v(isolated) xlimit {ms-2}m {ms}m")
    files[stage+"_control.inc"] = bench.control(body)
    return model, files, ms/1000, nodes


def envelope(t, y):
    """Translate 455 kHz to zero on a coherent 2 ms grid, keeping ±10 kHz."""
    grid = t[-1] - .002 + np.arange(65536) * (.002 / 65536)
    z = np.interp(grid, t, y)
    spectrum = np.fft.rfft(z - z.mean()) * (2 / len(z))
    baseband = np.zeros(1024, complex)
    offsets = np.arange(-20, 21)
    baseband[offsets] = spectrum[910 + offsets]
    return abs(spectrum[910]), abs(np.fft.ifft(baseband)) * len(baseband)


def am(data):
    t = data[:, 0]
    drive, _ = envelope(t, data[:, 2])
    carrier, env = envelope(t, data[:, 3])
    bins = abs(np.fft.rfft(env)) * (2 / len(env))
    depth = bins[2] / max(env.mean(), 1e-20)
    distortion = np.linalg.norm(bins[4:11:2]) / max(bins[2], 1e-20)
    result = dict(input_peak_mv=1000*drive, output_peak_mv=1000*carrier,
                  gain_db=20*np.log10(max(carrier, 1e-20)/max(drive, 1e-20)),
                  depth_percent=100*depth, envelope_h2_h5_percent=100*distortion,
                  envelope_screen=bool(.45 <= depth <= .55 and distortion < .05))
    if data.shape[1] == 6:
        result["control_end_v"] = float(data[-1, 4])
    return result, env


def settled_ms(values, target):
    """Beginning of the final uninterrupted ±10% band, with a 1 ms hold."""
    if target <= 0:
        return None
    outside = np.flatnonzero(abs(values - target) > target*.1)
    start = int(outside[-1]) + 1 if len(outside) else 0
    return round(start*BLOCK_MS, 3) if (len(values)-start)*BLOCK_MS >= 1 else None


def step_blocks(data):
    """Uniform 0.2 ms DFTs reject DC without depending on the solver time steps."""
    n = 4096
    count = round(END_MS / BLOCK_MS)
    grid = np.arange(count*n) * (BLOCK_MS / (1000*n))
    t = data[:, 0]

    def blocks(column):
        return np.interp(grid, t, data[:, column]).reshape(count, n)

    def carrier(column):
        return abs(np.fft.rfft(blocks(column), axis=1)[:, 91]) * (2e3/n)

    return np.column_stack(((np.arange(count)+.5)*BLOCK_MS, carrier(2), carrier(3),
                            blocks(4).mean(axis=1)))


def step(blocks):
    rise = round(RISE_MS / BLOCK_MS)
    fall = round(FALL_MS / BLOCK_MS)
    before, high, after = (blocks[i-5:i].mean(axis=0) for i in (rise, fall, len(blocks)))
    if not np.allclose([before[1], high[1], after[1]], [LOW_MV, HIGH_MV, LOW_MV], rtol=.02):
        raise ValueError("Unexpected IF step stimulus")
    if before[2] <= 0 or high[2] <= 0:
        raise ValueError("Missing IF carrier")
    attack = settled_ms(blocks[rise:fall, 2], high[2])
    # Reference the original low level. A loop stuck at low gain must fail.
    recovery = settled_ms(blocks[fall:, 2], before[2])
    reduction = 20*np.log10((before[2]/before[1]) / (high[2]/high[1]))
    return dict(
        input_mv=[before[1], high[1], after[1]], output_mv=[before[2], high[2], after[2]],
        control_v=[before[3], high[3], after[3]], gain_reduction_db=reduction,
        attack_ms=attack, recovery_ms=recovery,
        step_screen=bool(attack is not None and attack <= 5 and recovery is not None
                         and recovery <= 20 and reduction >= 6 and high[3] > before[3]+.05))


def analyze(data, args):
    ms = END_MS if args.analysis == "step" else TONE_MS + args.delay_ms
    if (data.ndim != 2 or data.shape[1] != (5 if args.fixed_gain else 6)
            or len(data) < 100 or not np.isfinite(data).all() or np.any(np.diff(data[:, 0]) <= 0)
            or data[0, 0] > 1e-12 or abs(data[-1, 0] - ms/1000) > 1e-12):
        raise ValueError("Invalid or incomplete IF fixture trace")
    if args.analysis == "step":
        trace = step_blocks(data)
        result = step(trace)
    else:
        result, trace = am(data)
    result.update(analysis=args.analysis, corner=args.corner, vdd=args.vdd, temp_c=args.temp,
                  profile=args.profile, fixed_gain=args.fixed_gain, duration_ms=ms,
                  floor_gate=None if args.fixed_gain else GATES[args.floor_gate])
    if args.analysis == "am" and not np.isclose(result["input_peak_mv"], args.if_mv, rtol=.02):
        raise ValueError("Unexpected IF drive")
    return result, trace
