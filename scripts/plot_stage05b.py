"""Plots for the loaded AF bench and saved switched measurements."""
import numpy as np

from plot_stage05 import plt, TEAL, COPPER, NAVY
from antenna_stage05 import db


def save(fig, path):
    for ax in fig.axes:
        ax.spines[["top", "right"]].set_visible(False)
        ax.grid(axis="y", alpha=.2)
        ax.set_axisbelow(True)
    with plt.rc_context({"svg.fonttype": "none", "svg.hashsalt": "stage05b",
                         "path.simplify_threshold": .35}):
        fig.savefig(path, metadata={"Date": None})
    plt.close(fig)


def response(freq, pad, out, result, path):
    fig, (ax, bars) = plt.subplots(1, 2, figsize=(11.8, 4.5), layout="constrained")
    fig.suptitle(f'Stage 05B    /    AC response with {result["driver"]}    •    '
                 f'half power at {result["cutoff_hz"]/1000:.3f} kHz',
                 fontsize=14, color=NAVY, weight="bold")
    ax.set_title("Signal relative to the original pad", loc="left", weight="bold", color=NAVY)
    ax.plot(freq/1000, db(pad), color=COPPER, label="Pad with filter attached", lw=1.4)
    ax.plot(freq/1000, db(out), color=TEAL, label="Loaded filter output", lw=2)
    ax.set(xlim=(0, 20.4), ylim=(-54, 5), xlabel="Frequency (kHz)", ylabel="Gain (dB)")
    for f, v in result["gain_db"].items():
        x = int(f)/1000
        if x in (4, 5.5, 6.5, 10):
            ax.scatter(x, v, c=TEAL, s=24)
            ax.annotate(f"{x:g} kHz    {v:.1f} dB", xy=(x, v), xytext=(9, -6),
                        textcoords="offset points", fontsize=9, color=NAVY)
    ax.legend(frameon=False, loc="lower left", fontsize=9)
    bars.set_title("Projected audio margin from saved bins", loc="left", weight="bold", color=NAVY)
    projections = result["projections"]
    labels = [k.replace("_", " ").title() for k in projections]
    x = np.arange(len(labels))
    for key, shift, color, label in (("before", -.18, COPPER, "Stage 05"),
                                     ("estimated", .18, TEAL, "AC estimate")):
        margins = [v[key]["below_selected_db"] for v in projections.values()]
        rects = bars.bar(x+shift, margins, color=color, width=.34, label=label)
        bars.bar_label(rects, fmt="%.1f", padding=3, fontsize=9, color=color)
    bars.axhline(20, color=NAVY, ls="--", lw=.9, label="20 dB screen")
    bars.set(xticks=x, xticklabels=labels, ylabel="Wanted over largest other bin (dB)")
    bars.margins(y=.23)
    bars.legend(frameon=False, ncol=3, loc="upper center", fontsize=9)
    save(fig, path)


def comparison(data, result, path, *, title="Stage 05B"):
    """Compare simultaneous pad and load measurements with no phase alignment."""
    fig, (ax, bars) = plt.subplots(2, 1, figsize=(10.8, 6), layout="constrained")
    sig = result["signals"]
    dial = result["params"]["FTARGET"] - result["params"]["F0"]
    name = result["case"].replace("_", " ")
    if name in ("adjacent", "blocker"):
        name += f' {(sig["FC_HIGH"]-dial)/1000:+g} kHz'
    fig.suptitle(f'{title}    /    {name}    •    tuned to {dial/1000:g} kHz    •    '
                 f'LO {result["mean_lo_hz"]/1000:.3f} kHz',
                 weight="bold", color=NAVY, fontsize=14)
    start = result["window_start_ms"]
    t = np.linspace(start, start+2, 2001)
    x = np.arange(1, 41)/2
    ax.set_title("Simultaneous audio, DC removed", loc="left", color=NAVY, weight="bold")
    ax.set(xlim=(start, start+2), xlabel="Time (ms)", ylabel="Audio (mV)")
    bars.set_title("Peak amplitude in each 500 Hz bin", loc="left", color=NAVY, weight="bold")
    magnitude = max(result[k]["largest_audio_bin_v"] for k in ("raw_audio", "audio"))
    top = float(db(magnitude/1e-6)) + 8
    floor = top-95
    for column, key, shift, color, label in (
            (15, "raw_audio", -.10, COPPER, "Audio pad"),
            (16, "audio", .10, TEAL, "Filter output")):
        a = result[key]
        signal = np.interp(t/1000, data[:, 0], data[:, column])
        ax.plot(t, 1e3*(signal-a["audio_dc_v"]), c=color, label=label, lw=1.5)
        levels = db(np.array(a["peaks_v_500hz_to_20khz"])/1e-6)
        margin = a.get("strongest_other")
        if margin:
            label += f'    {margin["below_selected_db"]:.1f} dB margin'
        bars.bar(x+shift, np.maximum(0, levels-floor), width=.19, bottom=floor,
                 color=color, label=label)
    bars.set(xlim=(0, 20.5), ylim=(floor, top), xticks=range(0, 21),
             xlabel="Frequency (kHz)", ylabel="dB re 1 µV peak")
    for a in (ax, bars):
        a.legend(frameon=False, loc="lower right", bbox_to_anchor=(1, 1), ncol=2, fontsize=9)
    save(fig, path)
