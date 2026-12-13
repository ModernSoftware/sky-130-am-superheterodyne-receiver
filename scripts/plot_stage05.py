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


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=WORK/"reports/ac.csv")
    parser.add_argument("--out", type=Path, default=WORK/"reports/antenna.svg")
    args = parser.parse_args()
    args.out.parent.mkdir(exist_ok=True, parents=True)
    with plt.rc_context({"svg.fonttype": "none", "svg.hashsalt": "stage05"}):
        band_chart(args.source).savefig(args.out, metadata={"Date": None})
    print(args.out)
