"""Generate RF tuning and gain charts from check_stage05 CSV measurements."""
import argparse
import csv
from pathlib import Path

import numpy as np
from antenna_stage05 import WORK, bench

plt = bench.plt
NAVY, TEAL, COPPER = "#14343a", "#127779", "#b74821"


def band_chart(path):
    with path.open() as stream:
        rows = list(csv.DictReader(stream))
    def column(name, gain):
        return np.array([float(r[name]) for r in rows if r["gain"] == gain])

    fig, axes = plt.subplots(1, 2, figsize=(11, 4.2), layout="constrained")
    for gain, color in (("dx", TEAL), ("local", COPPER)):
        x = column("rf_khz", gain)
        for axis, y in zip(axes, [column("image_db", gain), column("gate_v_per_v", gain)]):
            axis.plot(x, y, lw=2.2, color=color, label=gain.upper() if gain=="dx" else "Local")
            points = np.isin(x, [530, 1000, 1800])
            axis.scatter(x[points], y[points], color=color, s=18, zorder=3)
            for f, value in zip(x[points], y[points]):
                axis.annotate(f"{value:.1f}", (f, value), xytext=(0, 8), textcoords="offset points",
                              color=color, weight="bold", ha="center", fontsize=9)
    for axis, title, units, upper in zip(
            axes, ["Image rejection", "Voltage gain to the mixer gate"], ["dB", "V/V"], [62, 67]):
        axis.set(xlim=(460, 1870), ylim=(0, upper), xticks=[530, 750, 1000, 1250, 1500, 1800],
                 xlabel="Tuned RF (kHz)", ylabel=units)
        axis.set_title(title, loc="left", weight="bold", color=NAVY, fontsize=12, pad=10)
        axis.grid(axis="y", alpha=.22)
        axis.spines[["top", "right"]].set_visible(False)
        axis.tick_params(colors=NAVY)
    axes[0].legend(frameon=False, loc="lower left", ncol=2)
    fig.suptitle("Ferrite loop    /    240 µH    •    Q = 60    •    passive AC model",
                 fontsize=14, color=NAVY, weight="bold")
    return fig


def receiver_plot(data, result, path):
    """Compare the spectra on either side of the antenna and the IF strip."""
    t = data[:, 0]
    grid = .0005 + np.arange(bench.COUNT) * (.002/bench.COUNT)
    window = np.hanning(len(grid))
    freq = np.fft.rfftfreq(4*len(grid), .002/len(grid))/1000

    def spectrum(column):
        y = np.interp(grid, t, data[:, column])
        mag = 2 * abs(np.fft.rfft((y-y.mean())*window, n=4*len(grid))) / window.sum()
        return 20*np.log10(np.maximum(mag, 1e-12)/1e-6)

    p, signals = result["params"], result["signals"]
    dial = (p["FTARGET"]-p["F0"])/1000
    carriers = [signals["FC_"+n]/1000 for n in result["rf"]] or [dial]
    fig, axes = plt.subplots(2, 2, figsize=(11.4, 6), layout="constrained")
    rf, intermediate, scope, audio = axes.flat

    def band(axis, low, high, series, title):
        mask = (freq >= low) & (freq <= high)
        top = -120
        for column, color, label in series:
            y = spectrum(column)[mask]
            top = max(top, max(y))
            axis.plot(freq[mask], y, color=color, lw=1.2, label=label)
        axis.set_ylim(top-85, top+6)
        axis.set(xlim=(low, high), xlabel="Frequency (kHz)", ylabel="dB re 1 µV peak")
        axis.set_title(title, loc="left", color=NAVY, weight="bold", fontsize=11)
        if len(series)>1:
            axis.legend(loc="lower left", ncol=2, fontsize=8, framealpha=.95)

    band(rf, min(dial, min(carriers))-25, max(dial, max(carriers))+25,
         [(11, COPPER, "Induced EMF"), (14, TEAL, "Mixer gate")], "RF input")
    band(intermediate, 400, 510, [(10, COPPER, "Mixer"), (12, TEAL, "Filtered IF")],
         "Frequency conversion")
    bins = np.asarray(result["audio"]["peaks_v_500hz_to_20khz"])
    centers = np.arange(1, len(bins)+1)*.5
    level = 20*np.log10(np.maximum(bins, 1e-12)/1e-6)
    colors = [TEAL if f*1000 == signals["FM_"+result["selected"]] else COPPER for f in centers]
    floor = max(level) - 95
    audio.bar(centers, np.maximum(level-floor, 0), bottom=floor, width=.28, color=colors)
    audio.set(xlim=(0, 20.5), ylim=(floor, max(level)+6), xticks=range(0, 21, 2),
              xlabel="Frequency (kHz)", ylabel="dB re 1 µV peak")
    audio.set_title("Audio spectrum   /   500 Hz bins", loc="left", color=NAVY, weight="bold", fontsize=11)
    times = np.linspace(.0005, .0025, 2400)
    waveform = np.interp(times, t, data[:, -2]) - result["audio"]["audio_dc_v"]
    scope.plot(times*1e3+result["window_start_ms"]-.5, waveform*1000, color=NAVY, lw=1.25)
    scope.set(xlabel="Time (ms)", ylabel="Audio (mV)")
    scope.margins(x=0)
    scope.set_title("Audio with DC removed", loc="left", color=NAVY, weight="bold", fontsize=11)
    for axis in axes.flat:
        axis.grid(alpha=.2)
        axis.spines[["top", "right"]].set_visible(False)
    fig.suptitle(f'Stage 05   /   {result["case"].replace("_", " ")}   •   {dial:g} kHz   •   '
                 f'LO {result["mean_lo_hz"]/1000:.3f} kHz   •   {result["gain"].upper()}',
                 color=NAVY, weight="bold")
    with plt.rc_context({"svg.fonttype": "none", "svg.hashsalt": "stage05"}):
        fig.savefig(path, metadata={"Date": None})
    plt.close(fig)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=WORK/"reports/ac.csv")
    parser.add_argument("--out", type=Path, default=WORK/"reports/antenna.svg")
    args = parser.parse_args()
    args.out.parent.mkdir(exist_ok=True, parents=True)
    with plt.rc_context({"svg.fonttype": "none", "svg.hashsalt": "stage05"}):
        band_chart(args.source).savefig(args.out, metadata={"Date": None})
    print(args.out)
