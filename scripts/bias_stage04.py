"""Long supply-ramp diagnostic with the mixer clock held low and RF off."""
import re

import numpy as np

from run_stage04 import BASE, WORK, arguments, settings, inputs, bench


def main():
    args = arguments()
    if args.case != "startup" or args.netlist or args.check_netlist:
        raise SystemExit("Use the default startup case for the clock-disabled bias fixture.")
    p, signals, _ = settings(args)
    model = bench.resolve_models(args.raw_models, args.pdk_library)
    files, _, _ = inputs(args, p, signals, model)
    # Remove only the active oscillator. Keep the pad, tank, mixer input
    # coupling, all IF capacitors and the original six analog paths.
    source = "XOSC TANK lo_drive VDD VGND oscillator_s4"
    netlist = BASE.read_text()
    if netlist.count(source) != 1:
        raise ValueError("Check the oscillator hierarchy")
    files["circuit.spice"] = netlist.replace(source, "VQUIET lo_drive VGND 0")
    files["stage04_params.inc"] += ".options method=gear maxord=2 reltol=1e-3 vntol=1e-6 abstol=1e-12 chgtol=1e-14\n"
    nodes = "v(vdd) v(xic1.rf_in) v(xic1.if_drive) v(xic1.if_out) v(audio)"
    stop = p["TRAMP"] + .1
    files["stage04_control.inc"] = bench.control(
        f"save {nodes}\ntran 2u {stop:.12g} 0 5u\nwrdata bias.dat {nodes}")
    work = WORK / "bias_quick"
    work.mkdir(exist_ok=True, parents=True)
    for name, text in files.items():
        (work / name).write_text(text)
    output = work / "bias.dat"
    output.unlink(missing_ok=True)
    rc, log = bench.run_logged([args.ngspice, "-b", "circuit.spice"], work, stop_time=stop)
    if rc or re.search(bench.BAD, log) or not output.exists():
        raise RuntimeError(f"Check {work}/ngspice.log")
    data = np.loadtxt(output, skiprows=1)
    if not np.isfinite(data).all() or data[-1, 0] < stop - 1e-12:
        raise ValueError("Invalid bias trace")
    times = np.array([.1, 1, 2.5, 5, 10, 15, 20, 30, 50, 75, 100])
    values = np.column_stack([times] + [np.interp(times/1000, data[:, 0], y) for y in data.T[1:]])
    np.savetxt(work / "bias.csv", values, delimiter=",", comments="", fmt="%.9g",
               header="time_ms,supply_v,rf_gate_v,if_drive_v,if_out_v,audio_v")
    print("Bias only, RF off and mixer clock held low")
    print((work / "bias.csv").read_text())


if __name__ == "__main__":
    main()
