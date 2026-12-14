"""Review archived AGC measurements without running ngspice."""
import json

import numpy as np

from area_stage03 import inventory, report
from check_stage05d import step
from plot_stage05d import step_plot, plt, save, TEAL, NAVY, COPPER
from run_stage05d import BASE, WORK, bench

DOCS = bench.ROOT / "docs/stage05d"
LEVELS = (.054, .54, 1.7, 5.4, 17)


def area(params):
    rows = inventory(BASE.read_text(), params, "receiver_stage05d_core")
    cell = [row for row in rows if "/XAGC/" in row["instance"]]
    summary = report(rows)
    summary["agc_devices"] = cell
    summary["agc_area_um2"] = report(cell)["planning_area_um2"]
    summary["warning"] = ("Includes the oscillator and AGC. Estimated geometry and routing "
                          "allowances only. Layout, matching, wrapper and signoff remain open.")
    return summary


def range_plot(records, path):
    fig, axes = plt.subplots(1, 2, figsize=(11.6, 4.5), layout="constrained")
    fig.suptitle("455 kHz IF with 50% modulation    /    1 kHz tone",
                 color=NAVY, weight="bold", fontsize=15)
    for ax, title, key, label in (
            (axes[0], "Carrier at the isolation buffer", "output_peak_mv", "Output (mV peak)"),
            (axes[1], "Modulation retained", "depth_percent", "IF envelope depth (%)")):
        for suffix, color, name in (("fixed", COPPER, "Fixed gain"), ("", TEAL, "AGC")):
            values = [records[str(level)+suffix][key] for level in LEVELS]
            ax.plot(LEVELS, values, marker="o", lw=2.2, color=color, label=name)
        ax.set_xscale("log")
        ax.set(xticks=LEVELS, xticklabels=[str(v) for v in LEVELS],
               xlabel="Applied IF carrier (mV peak)", ylabel=label)
        ax.minorticks_off()
        ax.set_title(title, color=NAVY, weight="bold", loc="left")
    axes[0].set_yscale("log")
    axes[0].set(yticks=[5, 10, 20, 50, 100, 200, 500],
                yticklabels=["5", "10", "20", "50", "100", "200", "500"])
    axes[1].axhspan(45, 55, alpha=.08, color=TEAL)
    axes[1].set(ylim=(0, 60))
    axes[0].legend(frameon=False)
    axes[1].legend(frameon=False, loc="lower left")
    save(fig, path)


def audio_comparison(samples, records, path):
    """Show actual output shape on a common scale without any phase adjustment."""
    fig, (wave, bars) = plt.subplots(1, 2, figsize=(11.6, 4.5), layout="constrained",
                                     gridspec_kw={"width_ratios": [1.6, 1]})
    fig.suptitle("Full receiver    /    6 µV station at 1 MHz with 50% modulation",
                 color=NAVY, weight="bold", fontsize=15)
    x = np.arange(2, 6)
    for column, key, label, color, shift in (
            (1, "strong_05c", "05C fixed", COPPER, -.19), (2, "strong", "05D AGC", TEAL, .19)):
        a = records[key]["audio"]
        peak = a["stations"]["WANTED"]["audio_peak_v"]
        wave.plot(samples[:, 0], (samples[:, column]-a["audio_dc_v"])/peak,
                  color=color, lw=1.8, label=f"{label}   {1000*peak:.2f} mV peak")
        h = np.array(a["peaks_v_500hz_to_20khz"])[2*x-1]
        bars.bar(x+shift, 100*h/peak, width=.38, color=color,
                 label=f'{label}   H2–H5 {a["harmonic_ratio_percent"]:.2f}%')
    wave.set(xlabel="Time (ms)", ylabel="Filtered audio / 1 kHz amplitude",
             xlim=(1.5, 3.5), xticks=np.linspace(1.5, 3.5, 5))
    wave.set_title("Waveform with DC removed", loc="left", color=NAVY, weight="bold")
    bars.set(xlabel="Harmonic frequency (kHz)", ylabel="Amplitude relative to 1 kHz (%)", xticks=x)
    bars.set_title("Measured harmonic content", loc="left", color=NAVY, weight="bold")
    wave.margins(y=.22)
    bars.margins(y=.32)
    for ax in (wave, bars):
        ax.legend(loc="upper right", ncol=2 if ax == wave else 1, frameon=False, fontsize=9)
    save(fig, path)


def main():
    out = WORK / "review"
    out.mkdir(parents=True, exist_ok=True)
    records = json.loads((DOCS / "fixture.json").read_text())
    blocks = np.loadtxt(DOCS / "step.csv", delimiter=",", skiprows=1)
    data = json.loads((DOCS / "receiver.json").read_text())
    samples = np.loadtxt(DOCS / "strong.csv", delimiter=",", skiprows=1)
    audio_comparison(samples, data, out / "strong.svg")
    estimate = area(data["nominal"]["params"])
    bench.dump(out / "area.json", estimate)
    print(f'Core planning estimate {estimate["planning_area_um2"]:,.0f} square microns')
    print("IF in mV    Output mV, fixed / AGC     Depth %, fixed / AGC")
    for level in LEVELS:
        a, b = (records[str(level)+k] for k in ("fixed", ""))
        print(f'{level:8g}     {a["output_peak_mv"]:8.2f} / {b["output_peak_mv"]:6.2f}      '
              f'{a["depth_percent"]:8.2f} / {b["depth_percent"]:6.2f}')
    range_plot(records, out / "range.svg")
    r = records["step"] | step(blocks)
    step_plot(blocks, r, out / "step.svg")
    print(f'20 dB step   |  {r["gain_reduction_db"]:.2f} dB gain reduction  |  '
          f'attack {r["attack_ms"]} ms  |  recovery {r["recovery_ms"]} ms')
    print("FLOOR gate    FF 1.98 V, 0.54 mV in    TT attack    TT recovery")
    for prefix in ("", "bias_", "replica_"):
        case = records[prefix+"fast_high_nominal"]
        timing = records[prefix+"step"]
        print(f'{case["floor_gate"]:10s}   {case["output_peak_mv"]:8.2f} mV out        '
              f'{timing["attack_ms"]:5.1f} ms      {timing["recovery_ms"]:5.1f} ms')
    print(f'Cold TT envelope H2–H5 {records["cold"]["envelope_h2_h5_percent"]:.2f}% '
          f'  |  screen {records["cold"]["envelope_screen"]}')
    print("Complete receiver, filtered audio over 1.5–3.5 ms")
    for name, result in data.items():
        a = result["audio"]
        peak = a["stations"][result["selected"]]["audio_peak_v"]
        if "strongest_other" in a:
            metric = f'margin {a["strongest_other"]["below_selected_db"]:.2f} dB'
        else:
            metric = f'H2–H5 {a["harmonic_ratio_percent"]:.2f}%'
        print(f'{name:14s} {1000*peak:7.3f} mV  |  {metric:18s}  |  screen {result["pass"]}')
    print("Plots and area inventory", out)


if __name__ == "__main__":
    main()
