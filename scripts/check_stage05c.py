"""Stage 05C loaded IF and audio sweeps. Only a switched run can pass the receiver."""
from itertools import product
import re
import subprocess

import numpy as np

import check_stage05b as audio
import run_stage05b as board
from antenna_stage05 import db

# Include both IF sidebands for each audio or interfering frequency.
OFFSETS = np.arange(-20000, 20001, 50)
TANKS = ("tank_a", "tank_b", "tank_load")
CAPS = ("CTA1", "CTB1", "CTL", "CCOUP")
MEASURE = (1000, 4000, 5500, 6500, 9000, 10000, 20000)


def fixture(text, ports):
    """Replace the switching front end with the Stage 03d 100 kohm IF source."""
    changes = {
        "XOSC TANK lo_drive VDD VGND oscillator_s4": "RRF RF_IN VGND 1Meg",
        "XMIX RF_IN lo_drive mix_out VDD VGND rf_mixer_s3b":
            "VIF probe VGND DC 0 AC 1\nRIF probe mix_out {RMIX}",
    }
    if ports:
        control = ".include stage05b_control.inc"
        drives = [f"ITest{i} 0 {node} dc 0 ac 0" for i, node in enumerate(TANKS)]
        changes[control] = "\n".join(drives + [control])
    for old, new in changes.items():
        if text.count(old) != 1:
            raise ValueError("Unknown IF board topology at " + old)
        text = text.replace(old, new)
    return text


def sweep(folder, args, p, signals, model, *, ports=False):
    """Measure the actual loaded circuit, optionally extracting three driving ports."""
    files, _, _ = board.inputs(args, p, signals, model)
    files["circuit.spice"] = fixture(files["circuit.spice"], ports)
    nodes = TANKS + ("xic1.if_out", "xic1.xcore.xif.isolated")
    vectors = " ".join(f"v({node})" for node in nodes)
    freq = p["F0"] + OFFSETS
    commands = []
    count = 4 if ports else 1
    for i in range(count):
        if i:
            previous = "v.xic1.xcore.vif" if i == 1 else f"itest{i-2}"
            commands += [f"alter @{previous}[acmag] = 0", f"alter @itest{i-1}[acmag] = 1"]
        commands += [f"ac lin {len(freq)} {freq[0]:g} {freq[-1]:g}",
                     f"wrdata port{i}.dat {vectors}"]
    files["stage05b_control.inc"] = board.bench.control("\n".join(commands))
    folder.mkdir(parents=True, exist_ok=True)
    paths = [folder/f"port{i}.dat" for i in range(count)]
    for path in paths:
        path.unlink(missing_ok=True)
    for name, content in files.items():
        (folder/name).write_text(content)
    run = subprocess.run([args.ngspice, "-b", "circuit.spice"], cwd=folder, text=True,
                         stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=120)
    (folder/"ngspice.log").write_text(run.stdout)
    if (run.returncode or re.search(board.bench.BAD, run.stdout)
            or not all(path.is_file() for path in paths)):
        raise RuntimeError(f"IF sweep failed, see {folder/'ngspice.log'}")
    data = np.stack([np.loadtxt(path, skiprows=1) for path in paths], axis=-1)
    if (data.shape != (len(freq), 1 + 2*len(nodes), count) or not np.isfinite(data).all()
            or not np.allclose(data[:, 0], freq[:, None], rtol=0, atol=.001)):
        raise ValueError("Incomplete IF sweep")
    return data[:, 1::2] + 1j*data[:, 2::2]


def retune(response, p, q, offsets):
    """Solve (I + ΔY Z) I_load = ΔY V_open at each frequency.

    The source column and three unit-current columns come from ngspice.
    All external tuning elements terminate on grounded windings at DC.
    Keep the biased devices, winding losses and pad network in the matrix.
    """
    delta = {k: q[k]-p[k] for k in CAPS}
    c = np.diag([delta[k] for k in CAPS[:3]])
    c[:2, :2] += delta["CCOUP"] * np.array([[1, -1], [-1, 1]])
    y = 2j*np.pi*(p["F0"]+offsets[:, None, None])*c
    y[:, 2, 2] += 1/q["RDL"] - 1/p["RDL"]
    v = response[:, :3, :1]
    z = response[:, :3, 1:]
    current = np.linalg.solve(np.eye(3) + y @ z, y @ v)
    return (response[:, :, :1] - response[:, :, 1:] @ current)[:, :, 0]


def sidebands(h, offsets, hz):
    """Gain relative to the carrier, in lower then upper IF sideband order."""
    index = np.searchsorted(offsets, [-hz, 0, hz])
    if index[-1] >= len(offsets) or not np.array_equal(offsets[index], [-hz, 0, hz]):
        raise ValueError("Missing measurement frequency")
    return db(h[index[[0, 2]]] / h[index[1]])


def if_metrics(h):
    center = np.searchsorted(OFFSETS, 0)
    relative = db(h/h[center])
    return {"gain_455_v_per_v": float(abs(h[center])),
            "peak_offset_hz": int(OFFSETS[np.argmax(relative)]),
            "sidebands_db": {str(hz): sidebands(h, OFFSETS, hz).tolist() for hz in MEASURE}}


def am_response(h):
    """Coherent envelope estimate. Retain the phase of both sidebands."""
    center = len(h)//2
    upper = h[center:]/h[center]
    lower = h[center::-1]/h[center]
    return (upper + np.conj(lower))/2


def trim_experiment(response, p, q):
    """Small alignment sweep at selected frequencies, including residual trim errors."""
    keep = np.isin(abs(OFFSETS), [0, *MEASURE])
    offsets, z = OFFSETS[keep], response[keep]

    def sample(setting):
        h = retune(z, p, setting, offsets)[:, -1]
        center = np.searchsorted(offsets, 0)
        return [float(db(h[center]/z[center, -1, 0])),
                *(float(max(sidebands(h, offsets, f))) for f in (4000, 5500, 6500, 10000)),
                float(min(sidebands(h, offsets, 4000)))]

    # Keep CTA1+CCOUP and CTB1+CCOUP fixed as coupling changes.
    rows = []
    for pf, kohm in product((1.5, 1.8, 2.2, 2.7, 3.3), (270, 470, 1000, 2200)):
        dc = pf*1e-12 - q["CCOUP"]
        trial = dict(q, CTA1=q["CTA1"]-dc, CTB1=q["CTB1"]-dc,
                     CCOUP=pf*1e-12, RDL=kohm*1000)
        rows.append([pf, kohm, *sample(trial)])
    trials = [sample(q | {k: q[k]+s*.2e-12 for k, s in zip(CAPS, signs)})
              for signs in product((-1, 1), repeat=len(CAPS))]
    fields = ["center_change_db", "higher_4k_db", "higher_5k5_db",
              "higher_6k5_db", "higher_10k_db", "lower_4k_db"]
    return {"columns": ["coupling_pf", "load_kohm", *fields], "sweep": rows,
            "plus_minus_0p2pf": {k: [min(a), max(a)] for k, a in zip(fields, zip(*trials))}}


def endpoints(p, rtol, ctol):
    """Independent R/C endpoints of both audio sections using the ideal-core fixture."""
    rows = []
    for signs in product((-1, 1), repeat=len(audio.RC)):
        q = p | {k: p[k]*(1 + s*(rtol if k.startswith("R") else ctol))
                 for k, s in zip(audio.RC, signs)}
        _, h = audio.transfer([1000, 4000, 5500, 6500], q)
        rows.append(db(h[1:]/h[0]))
    return {str(k): [float(min(a)), float(max(a))]
            for k, a in zip((4000, 5500, 6500), zip(*rows))}


def check(args, config, work):
    p, signals, _ = board.rf.settings(args)
    p.update(board.CONFIG)
    q = p | config["if"] | config["audio"]
    model = board.bench.resolve_models(args.raw_models, args.pdk_library)
    folder = work / "ac" / f"{args.corner}_{args.vdd:g}_{args.temp:g}"
    response = sweep(folder/"baseline", args, p, signals, model, ports=True)
    direct = sweep(folder/"retuned", args, q, signals, model)[:, :, 0]
    predicted = retune(response, p, q, OFFSETS)
    error = float(np.max(abs(predicted/direct - 1)))
    if not np.isfinite(error) or error > 1e-4:
        raise ArithmeticError(f"Three-port solution disagrees with ngspice by {error:g}")
    result = {"corner": args.corner, "temp_c": args.temp, "vdd_v": args.vdd,
              "models": {k: v for k, v in model.items() if k != "path"},
              "ngspice": next(s.strip("* ") for s in subprocess.check_output(
                  [args.ngspice, "--version"], text=True).splitlines() if "ngspice-" in s),
              "board_changes": config, "max_complex_relative_error": error,
              "alignment": trim_experiment(response, p, q),
              "audio_db_re_1k_1pct_R_5pct_C": endpoints(q, .01, .05),
              "audio_db_re_1k_0p1pct_R_1pct_C": endpoints(q, .001, .01)}
    curves = {}
    freq = OFFSETS[OFFSETS > 0]
    for name, par, data in (("05B", p, response[:, :, 0]), ("05C", q, direct)):
        hz, pad, out = audio.sweep(folder/("audio_"+name), args, par, model)
        stage = {"if_out": if_metrics(data[:, -2]), "detector": if_metrics(data[:, -1]),
                 "audio": audio.characterize(hz, pad, out)}
        result[name] = stage
        h = data[:, -1]
        af = out[np.searchsorted(hz, freq)]
        curves[name] = (h, am_response(h)[1:], af)
        print(name, " |  Detector sidebands in dB relative to 455 kHz (lower, upper)")
        for k, (low, high) in stage["detector"]["sidebands_db"].items():
            print(f"  ±{int(k)/1000:4g} kHz   {low:+6.2f}  {high:+6.2f}")
    columns = [freq]
    print("Estimated audio relative to 1 kHz, excluding RF and detector nonlinearity")
    for name, key1, key2 in (("05B", "05B", "05B"), ("IF only", "05C", "05B"),
                             ("05C", "05C", "05C")):
        h = curves[key1][1] * curves[key2][2]
        gain = db(h/h[np.searchsorted(freq, 1000)])
        columns.append(gain)
        levels = {str(f): float(gain[np.searchsorted(freq, f)]) for f in MEASURE}
        result.setdefault("am_estimate_db_re_1k", {})[name] = levels
        print(f'{name:8s}  4 kHz {levels["4000"]:+.2f} dB  |  5.5 kHz {levels["5500"]:+.2f} dB')
    board.bench.dump(folder/"ac.json", result)
    np.savetxt(folder/"envelope.csv", np.column_stack(columns), delimiter=",",
               header="hz,05b_db,if_only_db,05c_db", comments="", fmt="%.7g")
    from plot_stage05c import response_plot
    response_plot(OFFSETS, curves, np.column_stack(columns), folder/"response.svg")
    print(f"Three-port check {error:.2g}  |  {folder}")
