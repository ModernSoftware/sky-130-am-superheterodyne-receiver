"""Sideband and audio comparisons for Stage 05C."""
import numpy as np

from antenna_stage05 import db
from plot_stage05b import NAVY, TEAL, COPPER, plt, save


def response_plot(offsets, curves, audio, path):
    fig, (ax, zoom) = plt.subplots(1, 2, figsize=(12.0, 4.9), layout="constrained")
    fig.suptitle("Stage 05C    /    Loaded IF response and estimated audio",
                 weight="bold", color=NAVY, fontsize=15)
    ax.set_title("IF at the detector input", loc="left", color=NAVY, weight="bold")
    ax.set(xlim=(-12, 12), ylim=(-28, 2), xticks=range(-12, 13, 3),
           xlabel="Offset from 455 kHz (kHz)", ylabel="Gain relative to carrier (dB)")
    for key, color in (("05B", COPPER), ("05C", TEAL)):
        h = curves[key][0]
        ax.plot(offsets/1000, db(h/h[len(h)//2]), color=color, lw=2.1, label=key)
    for side in (-1, 1):
        ax.axvspan(side*5.5, side*6.5, alpha=.08, color=NAVY)
    ax.text(0, -22, "Shading marks the nearest sidebands\nof the ±9 and ±10 kHz neighbors",
            ha="center", color=NAVY, size=9)
    ax.legend(frameon=False, ncol=2, loc="lower center")
    zoom.set_title("IF sidebands combined with board filter", loc="left", color=NAVY, weight="bold")
    zoom.set(xlim=(0, 7), ylim=(-39, 5), xlabel="Modulation frequency (kHz)",
             ylabel="Gain relative to 1 kHz (dB)")
    for i, (label, color, style) in enumerate((("05B", COPPER, "-"),
                                             ("IF only", NAVY, "--"), ("05C", TEAL, "-")), 1):
        zoom.plot(audio[:, 0]/1000, audio[:, i], color=color, label=label, ls=style, lw=2)
    for hz, y in ((4000, -9), (5500, -29), (6500, -36)):
        level = audio[np.searchsorted(audio[:, 0], hz), -1]
        zoom.scatter(hz/1000, level, color=TEAL, zorder=3)
        zoom.annotate(f"{hz/1000:g} kHz\n{level:.1f} dB", xy=(hz/1000, level),
                      xytext=(hz/1000-(.45 if hz == 6500 else .2), y), ha="right", color=NAVY, fontsize=9,
                      arrowprops={"arrowstyle": "-", "color": TEAL})
    zoom.legend(frameon=False, loc="lower left")
    save(fig, path)
