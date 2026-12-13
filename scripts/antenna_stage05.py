"""Loaded loop design and a short AC/noise cross-check using the Xschem blocks."""
import hashlib
import json
from pathlib import Path
import re
import subprocess

import run_stage03 as bench
import numpy as np
from metrics import measure_response

CONFIG = json.loads((bench.ROOT / "config/stage05.json").read_text())
BASE = bench.GUI / "receiver_stage05_tb.spice"
WORK = bench.ROOT / "build/stage05"


def load_path(f, p):
    """Admittance at the RF blocking cap and gain from antenna to gate."""
    jw = 2j * np.pi * np.asarray(f)
    gate = 1 / (1 / p["RGMIX"] + jw * (p["CPAD"]/2 + CONFIG["gate_estimate_f"]))
    pad = 1 / (jw*p["CPAD"]/2 + 1/(p["RPAD"] + gate))
    branch = pad + 1 / (jw*p["CRFEXT"])
    return 1 / branch, (pad / branch) * (gate / (gate + p["RPAD"]))


def transfer(f, p):
    """Complex RF gate voltage per volt of induced series EMF."""
    jw = 2j * np.pi * np.asarray(f)
    series = p["RANT"] + jw * p["LANT"]
    load, gain = load_path(f, p)
    y = jw * (p["CANT"] + p["CANTSTRAY"]) + 1/p["RSHUNT"] + load
    return gain / (1 + series*y)


def thermal_asd(f, p):
    """One-sided passive noise at the gate, including the pad and bias resistor."""
    jw = 2j * np.pi * np.asarray(f)
    y = (1/(p["RANT"] + jw*p["LANT"]) + 1/p["RSHUNT"]
         + jw*(p["CANT"] + p["CANTSTRAY"]))
    z_pad = 1 / (jw*p["CPAD"]/2 + 1/(1/y + 1/(jw*p["CRFEXT"])))
    z_gate = 1 / (1/(p["RPAD"] + z_pad) + 1/p["RGMIX"]
                  + jw*(p["CPAD"]/2 + CONFIG["gate_estimate_f"]))
    return np.sqrt(4 * 1.380649e-23 * (273.15+p["TEMP_C"]) * z_gate.real)


def db(ratio):
    return 20*np.log10(np.maximum(abs(ratio), 1e-30))


def extract(text, name):
    match = re.search(r"(?ms)^\.subckt " + re.escape(name) + r" .*?^\.ends\b[^\n]*", text)
    if match is None:
        raise ValueError("Missing Xschem block " + name)
    return match.group()


def deck(p, frozen=None):
    """Reuse the actual winding, blocking capacitor and split pad from the board."""
    text = BASE.read_text()
    parts = [extract(text, name) for name in ("antenna_s5", "tt_analog_path")]
    top = text.split("**.ends", 1)[0]
    for name in ("XANT", "CRFEXT"):
        parts.append(next(line for line in top.splitlines() if line.startswith(name + " ")))
    parts.append("XPAD rf_in gate 0 tt_analog_path")
    if frozen is None:
        parts += ["RBIAS gate 0 {RGMIX}", f"CGATE gate 0 {CONFIG['gate_estimate_f']}"]
    else:
        parts += [extract(text, name) for name in ("rf_mixer_s3b", "lo_buffer")]
        parts += [".include models.inc", "VSUP vdd 0 {VDDVAL}", f"VLO lo 0 {frozen}",
                  "XMIX gate lo mix_out vdd 0 rf_mixer_s3b", "CIF mix_out 0 {CINT}"]
    f = p["FTARGET"] - p["F0"]
    # Include all integer-kHz channels and the whole high-side image range.
    command = f"""ac lin 2401 400k 2800k
wrdata band.dat v(gate)
ac lin 4001 {f-100000} {f+100000}
wrdata peak.dat v(gate)
noise v(gate) VEMF lin 201 {f-5000} {f+5000}
setplot previous
wrdata noise.dat onoise_spectrum"""
    return ("Stage 05 loop and pad\n" + bench.parameters(p) + ".temp {TEMP_C}\n"
            + "VEMF src 0 DC 0 AC 1\n" + "\n".join(parts) + "\n"
            + bench.control(command) + ".end\n")


def simulate_ac(args, p, frozen=None):
    files = {"ac.spice": deck(p, frozen)}
    if frozen is not None:
        model = bench.resolve_models(args.raw_models, args.pdk_library)
        inc = bench.includes(p, {}, model, "quick", args.corner)
        files.update({"models.inc": inc["stage03_models.inc"], ".spiceinit": inc[".spiceinit"]})
    identity = hashlib.sha256(json.dumps(files, sort_keys=True).encode()).hexdigest()
    folder = WORK / ("ac" if frozen is None else "mixer") / identity[:16]
    folder.mkdir(parents=True, exist_ok=True)
    for name, contents in files.items():
        (folder / name).write_text(contents)
    for name in ("band.dat", "peak.dat", "noise.dat"):
        (folder / name).unlink(missing_ok=True)
    run = subprocess.run([args.ngspice, "-b", "ac.spice"], cwd=folder, text=True,
                         stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=60)
    (folder / "ngspice.log").write_text(run.stdout)
    if run.returncode or re.search(bench.BAD, run.stdout) or not (folder / "noise.dat").exists():
        raise RuntimeError(f"AC/noise simulation failed, see {folder}/ngspice.log")
    return folder


def read_ac(path, count):
    result = np.loadtxt(path, skiprows=1)
    if (result.shape != (count, 3) or not np.isfinite(result).all()
            or not (np.diff(result[:, 0]) > 0).all()):
        raise ValueError(f"Incomplete AC sweep in {path}")
    return result[:, 0], result[:, 1] + 1j*result[:, 2]


def characterize(freq, response, dial, image):
    """Peak and rejection relative to the dial, even on a mistuned board."""
    reference = abs(response[np.argmin(abs(freq - dial))])
    other = abs(response[np.argmin(abs(freq - image))])
    summary = dict(gate_v_per_v=float(reference), image_rejection_db=float(db(reference/other)))
    bounds = measure_response(freq, response, dial)
    summary.update(peak_hz=bounds["peak_hz"], bandwidth_hz=bounds["bandwidth_hz"],
                   rejection_db=bounds["rejection_db_relative_455k"])
    return summary


def inspect_ac(folder, p, frozen=None):
    dial = p["FTARGET"] - p["F0"]
    image = dial + 2*p["F0"]
    band, vband = read_ac(folder/"band.dat", 2401)
    peak, vpeak = read_ac(folder/"peak.dat", 4001)
    outside = (band < peak[0]) | (band > peak[-1])
    freq = np.r_[band[outside], peak]
    values = np.r_[vband[outside], vpeak]
    order = np.argsort(freq)
    freq, values = freq[order], values[order]
    noise = np.loadtxt(folder/"noise.dat", skiprows=1)
    if (noise.shape != (201, 2) or not np.isfinite(noise).all() or np.any(noise[:, 1] < 0)
            or not np.allclose(noise[:, 0], np.linspace(dial-5000, dial+5000, 201))):
        raise ValueError("Invalid noise sweep")
    fn, density = noise.T
    variance = (density[1:]**2 + density[:-1]**2)/2
    noise_v = float(np.sqrt(np.sum(np.diff(fn)*variance)))
    m = characterize(freq, values, dial, image)
    m.update(rf_hz=dial, image_hz=image, loop_pf=p["CANT"]*1e12, lo_pf=p["CTUNE"]*1e12,
             frozen_lo_v=frozen, shunt_ohm=p["RSHUNT"], noise_v_rms_10khz=noise_v,
             input_equivalent_v_rms=noise_v / m["gate_v_per_v"])
    if frozen is None:
        m["max_complex_relative_error"] = float(max(abs(values/transfer(freq, p) - 1)))
        m["max_noise_relative_error"] = float(max(abs(density/thermal_asd(fn, p) - 1)))
        if m["max_complex_relative_error"] > 1e-5 or m["max_noise_relative_error"] > 1e-4:
            raise ValueError("Check the antenna, pad and noise model against the netlist")
    bench.dump(folder / "result.json", m)
    return m, freq, values


def plot_ac(folder, m, freq, values):
    plt = bench.plt
    f = m["rf_hz"]
    image = m["image_hz"]
    y = db(values / m["gate_v_per_v"])
    fig, (left, right) = plt.subplots(1, 2, figsize=(11, 4), layout="constrained")
    left.plot(freq/1e6, y, color="#176270")
    left.scatter([f/1e6, image/1e6], [0, -m["image_rejection_db"]], color="#c8532b", zorder=3)
    left.set(xlabel="RF frequency (MHz)", ylabel="Gain relative to dial (dB)",
             title=f'Image at {image/1e6:g} MHz   /   {m["image_rejection_db"]:.1f} dB rejection')
    right.axvspan(-5, 5, color="#d8ece8")
    right.plot((freq-f)/1e3, y, color="#176270")
    right.axhline(-3, color="#c8532b", ls="--")
    local = abs(freq-f) <= 50000
    right.set(xlim=(-50, 50), ylim=(min(-4, y[local].min()-1), max(1, y[local].max()+1)),
              xlabel="Offset from dial (kHz)", title=f'RF bandwidth   /   {m["bandwidth_hz"]/1e3:.1f} kHz')
    for axis in (left, right):
        axis.grid(alpha=.2)
        axis.spines[["top", "right"]].set_visible(False)
    label = "Passive input" if m["frozen_lo_v"] is None else f'Mixer LO held at {m["frozen_lo_v"]} V'
    fig.suptitle(f'{label}   •   {f/1e3:g} kHz dial   •   {m["loop_pf"]:.2f} pF RF   /   {m["lo_pf"]:.2f} pF LO',
                 weight="bold", color="#163851")
    with plt.rc_context({"svg.fonttype": "none", "svg.hashsalt": "stage05"}):
        fig.savefig(folder/"response.svg", metadata={"Date": None})
    plt.close(fig)


def run_ac(args, p):
    for state in ([None] if args.analysis == "ac" else [0., args.vdd]):
        folder = simulate_ac(args, p, state)
        m, freq, values = inspect_ac(folder, p, state)
        plot_ac(folder, m, freq, values)
        label = "Passive" if state is None else f"LO fixed at {state:g} V"
        print(f'{label} | RF peak {m["peak_hz"]/1e3:.2f} kHz | BW {m["bandwidth_hz"]/1e3:.2f} kHz'
              f' | gate {m["gate_v_per_v"]:.2f} V/V | image rejection {m["image_rejection_db"]:.2f} dB')
        print(f'Gate noise in 10 kHz: {m["noise_v_rms_10khz"]*1e6:.3f} µV RMS')
        for offset in (9000, 10000, 20000):
            print(f'+{offset/1000:g} kHz rejection: {m["rejection_db"][str(offset)]:.2f} dB')
        print("RF sweep", folder/"response.svg")
