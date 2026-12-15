"""Measured IF and control trajectories for Stage 05D."""
import numpy as np

from plot_stage05b import plt, save, TEAL, NAVY, COPPER
from check_stage05d import RISE_MS, FALL_MS, END_MS


def step_plot(blocks, result, path):
    fig, axes = plt.subplots(3, 1, figsize=(10, 6.7), layout="constrained", sharex=True,
                             gridspec_kw={"height_ratios": [1, 1.25, 1.6]})
    fig.suptitle("455 kHz carrier    /    IF gain control during a 20 dB step",
                 color=NAVY, weight="bold", fontsize=15)
    t, drive, output, control = blocks.T
    for ax, y, label, color in zip(axes, (drive, control, output),
                                  ("Input (mV peak)", "Control (V)", "Output (mV peak)"),
                                  (NAVY, COPPER, TEAL)):
        ax.axvspan(RISE_MS, FALL_MS, color=NAVY, alpha=.055)
        ax.plot(t, y, color=color, lw=2)
        ax.set(ylabel=label, xlim=(0, END_MS))
        ax.margins(y=.18)
    axes[0].set_title(f'{result["corner"].upper()}    /    {result["vdd"]:g} V    /    '
                      f'{result["temp_c"]:g} °C     •     {result["gain_reduction_db"]:.2f} dB gain reduction',
                      color=NAVY, loc="left", fontsize=11)
    ax = axes[2]
    for left, right, goal, label, key in (
            (RISE_MS, FALL_MS, result["output_mv"][1], "Attack", "attack_ms"),
            (FALL_MS, END_MS, result["output_mv"][0], "Recovery", "recovery_ms")):
        ax.fill_between([left, right], .9*goal, 1.1*goal, color=TEAL, alpha=.18)
        duration = result[key]
        if duration is not None:
            ax.axvline(left+duration, ls="--", color=TEAL, lw=1)
        status = "outside band" if duration is None else f"{duration:.1f} ms"
        ax.text((left+right)/2+1, .83, f"{label}   {status}",
                transform=ax.get_xaxis_transform(), ha="center", color=NAVY,
                bbox=dict(facecolor="white", edgecolor="none", alpha=.9))
    ax.set_xlabel("Time (ms)     •     0.2 ms carrier measurements, shaded bands show ±10%")
    save(fig, path)


def fixture_plot(data, result, trace, path):
    if result["analysis"] == "step":
        step_plot(trace, result, path)
        return
    fixed = result["fixed_gain"]
    fig, axes = plt.subplots(1 if fixed else 2, 1, figsize=(10, 3.4 if fixed else 5.8),
                             layout="constrained", squeeze=False)
    mode = "Fixed gain" if fixed else "Automatic gain control"
    fig.suptitle(f'{mode}    /    {result["input_peak_mv"]:.3g} mV peak IF drive',
                 color=NAVY, weight="bold", fontsize=15)
    if not fixed:
        ax = axes[0, 0]
        ax.plot(data[:, 0]*1000, data[:, 4], color=COPPER)
        ax.set(xlabel="Time (ms)", ylabel="Control (V)")
        ax.set_title("IF feedback bias", loc="left", color=NAVY)
    ax = axes[-1, 0]
    t = data[-1, 0]*1000 - 2 + np.arange(len(trace))*2/len(trace)
    ax.plot(t, 1000*trace, color=TEAL, lw=2)
    ax.set_title(f'Isolated IF envelope    •    {result["depth_percent"]:.2f}% depth    •    '
                 f'H2–H5 {result["envelope_h2_h5_percent"]:.2f}%', loc="left", color=NAVY)
    ax.set(xlabel="Time (ms)", ylabel="Envelope (mV)")
    save(fig, path)
