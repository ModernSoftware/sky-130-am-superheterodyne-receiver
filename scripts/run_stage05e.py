"""Stage 05E. Test the revised IF gain cell independently of the long RF transient."""
import argparse
import re
import shutil
import subprocess
from pathlib import Path

import numpy as np

import check_stage05d as short
import run_stage05d as radio
from netlist_stage03 import regenerate

bench = short.bench
WORK = bench.ROOT / "build/stage05e"
STAGE = "stage05e_step"
BASE = bench.GUI / "receiver_stage05e_step_tb.spice"
# Deliberate perturbations on the storage node. Positive current removes charge.
LEAK_PA = {"step_sink": 100, "step_source": -100}
# Each case fixes one measurement recipe for both circuits.
CASES = {
    "weak": ["--if-mv", "0.054"],
    "nominal": ["--if-mv", "0.54"],
    "medium": ["--if-mv", "1.7"],
    "medium_late": ["--if-mv", "1.7", "--delay-ms", "6"],
    # Approximate the carrier magnitude from the retained full-radio run.
    "radio_level": ["--if-mv", "2.8254"],
    "strong": ["--if-mv", "5.4"],
    **{corner: ["--corner", corner] for corner in ("ff", "ss", "fs", "sf")},
    "overload": ["--if-mv", "17"],
    "cold": ["--temp", "-20"],
    "cold_medium": ["--temp", "-20", "--if-mv", "1.7"],
    "cold_fine": ["--temp", "-20", "--profile", "fine"],
    "cold_late": ["--temp", "-20", "--delay-ms", "6"],
    "hot": ["--temp", "85"],
    "fast_high": ["--corner", "ff", "--vdd", "1.95", "--if-mv", "0.54"],
    "fast_strong": ["--corner", "ff", "--vdd", "1.95"],
    "slow_low": ["--corner", "ss", "--vdd", "1.62"],
    "slow_cold": ["--corner", "ss", "--vdd", "1.62", "--temp", "-20"],
    "step": [],
    **{case: [] for case in LEAK_PA},
    "noise": [],
}


def arguments(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--case", choices=CASES, default="noise")
    parser.add_argument("--variant", choices=("05d", "05e", "fixed"), default="05e")
    parser.add_argument("--pdk-library", type=Path)
    parser.add_argument("--raw-models", type=Path)
    parser.add_argument("--ngspice")
    parser.add_argument("--xschem")
    action = parser.add_mutually_exclusive_group()
    for mode in ("check-netlist", "netlist", "prepare-only", "read-gui", "reuse"):
        action.add_argument("--" + mode, action="store_true")
    opts = parser.parse_args(argv)
    if opts.variant == "fixed" and opts.case.startswith("step"):
        parser.error("The step measurement needs an AGC control node")
    if (opts.read_gui or opts.prepare_only) and (
            opts.case == "noise" or opts.case in LEAK_PA or opts.variant != "05e"):
        parser.error("Select a Stage 05E transient case for Xschem, e.g. --case cold")
    if opts.case == "noise" and opts.reuse:
        parser.error("The short noise sweep always runs fresh. Omit --reuse")
    args = ["--analysis", "step" if opts.case.startswith("step") else "am", *CASES[opts.case]]
    for key in ("pdk_library", "raw_models", "ngspice", "xschem"):
        value = getattr(opts, key)
        if value is not None:
            args.extend(["--" + key.replace("_", "-"), str(value)])
    if opts.variant == "fixed":
        args.append("--fixed-gain")
    if opts.reuse:
        args.append("--reuse")
    config = radio.arguments(args)
    config.measurement = opts.case
    config.variant = opts.variant
    for key in ("check_netlist", "netlist", "prepare_only", "read_gui"):
        setattr(config, key, getattr(opts, key))
    return config


def setup(args):
    gui = args.read_gui or args.prepare_only
    stage, base = (STAGE, BASE) if args.variant == "05e" else (short.STAGE, short.BASE)
    model, files, stop, nodes = short.fixture(args, gui, stage=stage, base=base)
    if args.measurement in LEAK_PA:
        files["circuit.spice"] = add_leak(files["circuit.spice"], LEAK_PA[args.measurement])
    return stage, base, model, files, stop, nodes


def add_leak(text, pa):
    """Only in the batch experiment, inject a signed DC offset beside the hold capacitor."""
    marker = "\nXH ctrl VGND stage03_cap "
    if text.count(marker) != 1:
        raise ValueError("Expected one AGC storage capacitor")
    return text.replace(marker, f"\nITEST ctrl VGND DC {pa}p" + marker)


def simulate(args):
    stage, base, model, files, stop, nodes = setup(args)
    root = WORK / args.variant / args.measurement
    if args.measurement == "noise":
        return noise(args, stage, files, model, root)
    if args.prepare_only or args.read_gui:
        files.pop("circuit.spice")
        if args.prepare_only:
            for name, text in files.items():
                (bench.GUI / name).write_text(text)
            print(f"Prepared {args.measurement}. From xschem/ run")
            print(f"xschem --rcfile xschemrc -N receiver_{stage}_gui.spice receiver_{stage}_tb.sch")
            return
        path = radio.rf.read_gui(bench.GUI, files, nodes, base, stage=stage)
        folder = root / "gui"
        folder.mkdir(exist_ok=True, parents=True)
        meta = {"source": "Xschem", "models": {k: v for k, v in model.items() if k != "path"}}
    else:
        folder, _, _, meta = radio.rf.lo.simulate_files(
            args, files, nodes, stop, model, root, stage+"_params.inc")
        path = folder / "time.dat"
    data = np.loadtxt(path, skiprows=1)
    result, trace = short.analyze(data, args)
    if args.variant == "05e":
        result["floor_gate"] = "floor_bias"
    result.update(simulation=meta, variant=args.variant, measurement=args.measurement,
                  initial_supply_ua=float(-1e6*data[0, -1]))
    if args.measurement in LEAK_PA:
        result["test_sink_pa"] = LEAK_PA[args.measurement]
    if not args.fixed_gain:
        result["initial_control_v"] = float(data[0, 4])
    return folder, result, (data, trace)


def measure_noise(gain, spectra):
    """Integrate one-sided power densities. Cross-check input referral against AC gain."""
    grid = np.linspace(450e3, 460e3, 201)
    for sweep in (gain, spectra):
        if (sweep.shape != (len(grid), 3) or not np.isfinite(sweep).all()
                or not np.allclose(sweep[:, 0], grid, rtol=0, atol=1e-5)):
            raise ValueError("Incomplete 450–460 kHz sweep")
    transfer = np.hypot(gain[:, 1], gain[:, 2])
    out, inp = spectra[:, 1:].T
    if np.any(transfer <= 0) or np.any(inp <= 0) or np.any(out <= 0):
        raise ValueError("Missing gain or noise spectral density")
    error = np.max(abs(out / (inp * transfer) - 1))
    if error > 1e-4:
        raise ValueError("Noise input referral disagrees with AC gain")

    def rms_uv(asd):
        power = asd**2
        return float(1e6 * np.sqrt(np.sum(np.diff(grid) * (power[:-1] + power[1:]) / 2)))

    return dict(gain_v_per_v=float(transfer[100]), input_uv_rms=rms_uv(inp),
                output_uv_rms=rms_uv(out), referral_max_relative_error=float(error),
                band_hz=[450000, 460000])


def noise(args, stage, files, model, root):
    """Zero-carrier small-signal test. Keep the IF input at the transient's DC bias."""
    text, count = re.subn(r"(?m)^BIF if_out 0 .*$", "VIF if_out 0 DC 0.65 AC 1",
                          files["circuit.spice"])
    if count != 1:
        raise ValueError("Expected one IF stimulus")
    files["circuit.spice"] = text
    files[stage + "_control.inc"] = bench.control("""ac lin 201 450k 460k
wrdata gain.dat v(isolated)
noise v(isolated) VIF lin 201 450k 460k
setplot previous
wrdata noise.dat onoise_spectrum inoise_spectrum""")
    program = shutil.which(args.ngspice)
    if not program:
        raise FileNotFoundError(args.ngspice)
    program = str(Path(program).resolve())
    version = subprocess.check_output([program, "--version"], text=True)
    provenance = {k: v for k, v in model.items() if k != "path"}
    provenance.update(bench.passives_stage03.provenance(model))
    digest = radio.rf.lo.input_digest(files, version, provenance)
    folder = root / digest[:16]
    folder.mkdir(parents=True, exist_ok=True)
    for name, contents in files.items():
        (folder / name).write_text(contents)
    for name in ("noise.dat", "gain.dat", "result.json"):
        (folder / name).unlink(missing_ok=True)
    rc, log = bench.run_logged([program, "-b", "circuit.spice"], folder, timeout=90)
    if rc or re.search(bench.BAD, log) or not all(
            (folder / x).is_file() for x in ("gain.dat", "noise.dat")):
        raise RuntimeError(f"AC/noise simulation failed, see {folder}/ngspice.log")
    result = measure_noise(np.loadtxt(folder / "gain.dat", skiprows=1),
                           np.loadtxt(folder / "noise.dat", skiprows=1))
    result.update(variant=args.variant, measurement="noise", analysis="noise",
                  corner=args.corner, vdd=args.vdd, temp_c=args.temp,
                  simulation=dict(sha256=digest, models=provenance,
                                  ngspice=next(x.strip("* ") for x in version.splitlines()
                                               if "ngspice-" in x)))
    return folder, result, None


def run(args):
    if args.netlist or args.check_netlist:
        regenerate(args.xschem, check=args.check_netlist, stage=STAGE)
        return
    simulation = simulate(args)
    if simulation is None:
        return
    folder, result, waveforms = simulation
    bench.dump(folder / "result.json", result)
    print(f'{args.variant}   {args.measurement}   {args.corner.upper()}   '
          f'{args.vdd:g} V   {args.temp:g} °C')
    if waveforms is None:
        print(f'IF gain {result["gain_v_per_v"]:.2f} V/V at 455 kHz')
        print(f'450–460 kHz noise at zero carrier   IF input {result["input_uv_rms"]:.3f} µV RMS'
              f'   isolated output {result["output_uv_rms"]:.2f} µV RMS')
    else:
        from plot_stage05d import fixture_plot
        data, trace = waveforms
        fixture_plot(data, result, trace, folder / "agc.svg")
        if args.analysis == "step":
            print(f'Gain reduction {result["gain_reduction_db"]:.2f} dB   '
                  f'attack {radio.duration(result["attack_ms"])}   '
                  f'recovery {radio.duration(result["recovery_ms"])}')
            print("Step screen", result["step_screen"])
        else:
            print(f'IF output {result["output_peak_mv"]:.2f} mV peak   '
                  f'depth {result["depth_percent"]:.2f}%   '
                  f'envelope H2–H5 {result["envelope_h2_h5_percent"]:.2f}%')
            print("Envelope screen", result["envelope_screen"])
    print("Results", folder)
    return result


if __name__ == "__main__":
    record = run(arguments())
    if record and (record.get("step_screen") is False or record.get("envelope_screen") is False):
        raise SystemExit("Outside the screen. Inspect result.json.")
