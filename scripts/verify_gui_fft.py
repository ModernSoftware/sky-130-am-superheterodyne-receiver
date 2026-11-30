"""Exercise the actual GUI controls headlessly and compare ngspice FFT with fitted tones."""
import argparse
import json
import re
import shutil

from run_stage01 import (ROOT, OUT, PROFILES, DURATION, DT, scenario, gui_control,
                         execute, analyze, dump, np, resolve_models)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--raw-models", type=__import__("pathlib").Path)
    p.add_argument("--pdk-library", type=__import__("pathlib").Path)
    p.add_argument("--ngspice", default="ngspice")
    p.add_argument("--timeout-seconds", type=float, default=0)
    p.add_argument("--reuse", action="store_true")
    a = p.parse_args()
    params = json.loads((ROOT / "config/stage01.json").read_text())
    signals = scenario("three", json.loads((ROOT / "config/signals.json").read_text()))
    model = resolve_models(a.raw_models, a.pdk_library)
    body = gui_control("quick").split(".control\n", 1)[1].split(".endc", 1)[0]
    body = re.sub(r"(?m)^plot .*\n", "", body)  # Display alone is disabled.
    work, meta = execute("gui/three", params, signals, model, a, body,
                         stop=PROFILES["quick"]["start"]+DURATION-DT)
    shutil.copyfile(work / "receiver_stage01_time.dat", work / "time.dat")
    r, _ = analyze(work, params, signals, "quick", meta)
    fft = np.loadtxt(work / "receiver_stage01_fft.dat", skiprows=1)
    carrier = next(x for x in r["rf_tones"] if x["frequency_hz"] == 455000)
    errors = []
    for tone in r["rf_tones"]:
        row = fft[np.argmin(abs(fft[:, 0] - tone["frequency_hz"]))]
        for col, key in ((1, "input_peak_v"), (2, "if_peak_v")):
            expected = 20*np.log10(tone[key]/carrier[key])
            errors.append(abs(float(row[col])-expected))
    wanted = fft[np.argmin(abs(fft[:, 0]-signals["FM_WANTED"]))]
    audio_error = abs(float(20*np.log10(wanted[3]/r["audio_peak_v"])))
    result = {"rf_dbc_vs_fit_max_error_db": max(errors),
              "audio_peak_vs_fit_error_db": audio_error,
              "native_fft_bins": len(fft), "bin_spacing_hz": float(fft[1, 0]-fft[0, 0]),
              "pass": bool(max(errors)<0.05 and audio_error<0.05), "provenance": meta}
    dump(OUT / "gui_fft_validation.json", result)
    print(json.dumps(result, indent=2))
    if not result["pass"]:
        raise AssertionError("Native GUI FFT differs from measured transient tones")


if __name__ == "__main__":
    main()
