"""Short AC and tolerance experiments. Never launches a switched RF transient."""
from itertools import product
import json
import re
import subprocess

import numpy as np

from antenna_stage05 import db, extract
import run_stage05 as rf

bench = rf.bench
WORK = bench.ROOT / "build/stage05b"
BASE = bench.GUI / "receiver_stage05b_tb.spice"
CONFIG = json.loads((bench.ROOT / "config/stage05b.json").read_text())

BINS = np.arange(500, 20001, 500)
POINTS = (1000, 4000, 4800, 5500, 6500, 10000, 20000)
RC = ("RA1", "RA2", "RB1", "RB2", "CFA", "CGA", "CFB", "CGB")
REFERENCE = bench.ROOT / "docs/stage05/receiver.json"


def deck(p, driver):
    """Drive matching pads. The reference branch ends at the original load."""
    text = BASE.read_text()
    top = text.split("**.ends", 1)[0].splitlines()
    lines = ["Stage 05B loaded and reference audio outputs", bench.parameters(p),
             ".temp {TEMP_C}", "VIN input 0 DC 0.709 AC 1",
             extract(text, "tt_analog_path"), extract(text, "audio_lpf_s5b"),
             extract(text, "follower_s5b"), "RBASE baseline 0 {AUDIOLOAD}"]
    for name in ("RTERM", "XLP", "RLOAD", "CLINE"):
        lines.append(next(card for card in top if card.startswith(name + " ")))
    if driver:
        lines += [".include models.inc", "VDD vdd 0 {VDDVAL}",
                  extract(text, "audio_buffer_s3")]
    for pad in ("baseline", "audio"):
        core = pad+"_core" if driver else "input"
        if driver:
            lines.append(f"XBUF_{pad} input {core} {core} vdd 0 audio_buffer_s3")
        lines.append(f"XP_{pad} {pad} {core} 0 tt_analog_path")
    lines.extend([bench.control("ac lin 2500 10 25k\n"
                                "wrdata sweep.dat v(baseline) v(audio) v(filtered)"), ".end"])
    return "\n".join(lines) + "\n"


def sweep(folder, args, p, model):
    folder.mkdir(parents=True, exist_ok=True)
    files = {"filter.spice": deck(p, model is not None)}
    if model:
        inc = bench.includes(p, {}, model, "quick", args.corner)
        files.update({"models.inc": inc["stage03_models.inc"], ".spiceinit": inc[".spiceinit"]})
    for name, content in files.items():
        (folder / name).write_text(content)
    path = folder / "sweep.dat"
    path.unlink(missing_ok=True)
    run = subprocess.run([args.ngspice, "-b", "filter.spice"], cwd=folder, text=True,
                         stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=60)
    (folder / "ngspice.log").write_text(run.stdout)
    if run.returncode or re.search(bench.BAD, run.stdout) or not path.is_file():
        raise RuntimeError(f"Filter sweep failed, see {folder/'ngspice.log'}")
    data = np.loadtxt(path, skiprows=1)
    if (data.shape != (2500, 7) or not np.isfinite(data).all()
            or not np.allclose(data[:, 0], np.arange(10, 25001, 10))):
        raise ValueError("Missing or invalid filter sweep points")
    ref, pad, out = (data[:, 1::2] + 1j*data[:, 2::2]).T
    if np.any(abs(ref) < 1e-6):
        raise ValueError("Unusable reference driver")
    return data[:, 0], pad/ref, out/ref


def transfer(hz, p):
    """Independent small-signal solution with an ideal core voltage and split pad.

    Unknowns are pad, A junction, A input, A output, B junction, B input, load.
    The core-side half of CPAD is directly across the ideal voltage source.
    The feedback amplifier drives its output through ROUT with gain A(s).
    """
    s = 2j*np.pi*np.asarray(hz)
    a = p["AOL"] / (1 + s*p["AOL"]/(2*np.pi*p["GBW"]))
    m = np.zeros(s.shape + (7, 7), dtype=complex)

    def connect(i, j, y):
        m[..., i, i] += y
        m[..., j, j] += y
        m[..., i, j] -= y
        m[..., j, i] -= y

    m[..., 0, 0] += 1/p["RPAD"] + 1/p["RTERM"] + s*p["CPAD"]/2
    for i, k in ((0, "A"), (3, "B")):
        connect(i, i+1, 1/p["R"+k+"1"])
        connect(i+1, i+2, 1/p["R"+k+"2"])
        connect(i+1, i+3, s*p["CF"+k])
        m[..., i+2, i+2] += s*(p["CG"+k]+p["CINAMP"])
        m[..., i+3, i+2] -= a/p["ROUT"]
        m[..., i+3, i+3] += (1+a)/p["ROUT"]
    m[..., 6, 6] += 1/p["AUDIOLOAD"] + s*p["CLINE"]
    rhs = np.zeros(s.shape + (7, 1))
    rhs[..., 0, 0] = 1/p["RPAD"]
    nodes = np.linalg.solve(m, rhs)[..., 0]
    reference = 1 / (1+p["RPAD"]*(1/p["AUDIOLOAD"] + s*p["CPAD"]/2))
    return nodes[..., 0]/reference, nodes[..., 6]/reference


def projection(record, gains):
    """Scalar bin projection only. No phase, waveform reconstruction or pass flag."""
    if "raw_audio" in record:
        raise ValueError("Use an unfiltered Stage 05 file to avoid applying the filter twice")
    bins = np.asarray(record["audio"]["peaks_v_500hz_to_20khz"], dtype=float)
    if bins.shape != (40,) or not np.isfinite(bins).all() or np.any(bins < 0):
        raise ValueError("Expected 40 finite, nonnegative Stage 05 audio bins")
    selected = record["selected"]
    tone = record["signals"]["FM_"+selected]
    if tone not in BINS or record["signals"]["A_"+selected] <= 0:
        raise ValueError("Select an active station with a tone on the 500 Hz grid")
    i = int(tone/500)
    before = np.r_[0, bins]
    after = np.r_[0, bins*abs(gains)]
    return dict(case=record["case"], selected_hz=tone,
                pad_peak_v=float(before[i]), estimated_peak_v=float(after[i]),
                before=rf.strongest_other(before, i), estimated=rf.strongest_other(after, i))


def corners(p, adjacent):
    """All 256 independent endpoints for four 1% resistors and four 5% capacitors."""
    samples = []
    for signs in product((-1, 1), repeat=len(RC)):
        q = p.copy()
        for key, sign in zip(RC, signs):
            q[key] *= 1 + sign*(.01 if key.startswith("R") else .05)
        _, h = transfer(BINS, q)
        margin = projection(adjacent, h)["estimated"]["below_selected_db"]
        samples.append([*db(h[[7, 10, 12, 19]]), margin])
    labels = ("gain_4000_db", "gain_5500_db", "gain_6500_db", "gain_10000_db",
              "estimated_adjacent_margin_db")
    return {k: [float(min(v)), float(max(v))] for k, v in zip(labels, zip(*samples))}


def characterize(freq, pad, out):
    response = db(out)
    i = np.flatnonzero(response <= response[0]-10*np.log10(2))
    if not len(i) or i[0] == 0:
        raise ValueError("Missing half-power crossing")
    k = i[0]
    cutoff = np.interp(response[0]-10*np.log10(2), response[k-1:k+1][::-1], freq[k-1:k+1][::-1])
    return dict(cutoff_hz=float(cutoff), max_pad_change_db=float(max(abs(db(pad)))),
                gain_db={str(f): float(response[np.searchsorted(freq, f)]) for f in POINTS})


def check(args):
    model = None
    if args.raw_models or args.pdk_library:
        model = bench.resolve_models(args.raw_models, args.pdk_library)
    folder = WORK / ("driver_"+args.corner if model else "ac")
    p = {**json.loads((bench.ROOT/"config/stage03d.json").read_text()), **CONFIG,
         "VDDVAL": args.vdd, "TEMP_C": args.temp}
    freq, pad, out = sweep(folder, args, p, model)
    result = characterize(freq, pad, out)
    result.update(temp_c=args.temp, supply_v=args.vdd, parameters=CONFIG)
    if not model:
        x, y = transfer(freq, p)
        error = float(max(max(abs(x/pad-1)), max(abs(y/out-1))))
        if error > 1e-5:
            raise ArithmeticError(f"Nodal and ngspice responses differ by {error:g}")
        result.update(driver="ideal core", max_relative_complex_error=error)
    else:
        result.update(driver="audio_buffer_s3", corner=args.corner,
                      model={k: v for k, v in model.items() if k != "path"})
    refs = json.loads(REFERENCE.read_text())
    scenes = {name: refs[name] for name in ("nominal", "three_low", "adjacent", "blocker")}
    if args.input:
        scenes["input"] = json.loads(args.input.read_text())
    gains = out[np.searchsorted(freq, BINS)]
    result["projections"] = {name: projection(record, gains) for name, record in scenes.items()}
    result["ideal_core_rc_endpoints"] = corners(p, refs["adjacent"])
    bench.dump(folder/"result.json", result)
    from plot_stage05b import response
    response(freq, pad, out, result, folder/"response.svg")
    print(f'{result["driver"]}  |  half power {result["cutoff_hz"]:.1f} Hz  |  '
          f'max pad change {result["max_pad_change_db"]:.3f} dB')
    print("  ".join(f"{f} Hz {v:+.2f} dB" for f, v in result["gain_db"].items()))
    print("Projections from measured bins, without a new receiver transient")
    for label, item in result["projections"].items():
        print(f'{label:10} {item["selected_hz"]} Hz  {item["estimated_peak_v"]*1e3:.3f} mV  |  '
              f'margin {item["before"]["below_selected_db"]:.2f} -> '
              f'{item["estimated"]["below_selected_db"]:.2f} dB  |  '
              f'largest residual {item["estimated"]["hz"]} Hz')
    print("AC results", folder)
    return result


if __name__ == "__main__":
    options = rf.arguments(board_filter=True)
    if options.analysis != "ac" or options.netlist or options.check_netlist:
        raise SystemExit("Use run_stage05b.py for the receiver and netlist actions.")
    check(options)
