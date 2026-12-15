"""Compact synchronized views of the loaded IF, AGC and demodulated audio."""
import numpy as np

from plot_stage05b import plt, save, TEAL, NAVY, COPPER

HEADER = "time_ms,if_out_pp_mv,isolated_pp_mv,control_v,filtered_ac_mv"


def trajectory(data, result):
    """10 µs buckets for display only. All screens use the original samples."""
    t = data[:, 0]
    edges = np.linspace(0, t[-1], round(t[-1] * 1e5) + 1)
    idx = np.searchsorted(t, edges)
    idx[-1] = len(t)
    if np.any(np.diff(idx) < 2):
        raise ValueError("Missing IF samples in a 10 µs interval")
    mid = (edges[1:] + edges[:-1]) / 2

    def swing(column):
        x = data[:, column]
        return 1e3 * (np.maximum.reduceat(x, idx[:-1]) - np.minimum.reduceat(x, idx[:-1]))

    ctrl = np.interp(mid, t, data[:, 17])
    af = np.interp(mid, t, data[:, 16]) - result["audio"]["audio_dc_v"]
    return np.column_stack((mid*1e3, swing(12), swing(18), ctrl, af*1e3))


def plot_trajectory(trace, result, path):
    """Visualize the attack and modulation in physical time on the same axis."""
    fig, axes = plt.subplots(4, 1, figsize=(10.6, 7.6), sharex=True, layout="constrained")
    t, drive, sense, ctrl, audio = trace.T
    start = result["window_start_ms"]
    end = start + 2
    p = result["params"]
    freq = (p["FTARGET"] - p["F0"]) / 1000
    fig.suptitle(f'Stage 05E     /     {freq:g} kHz dial     •     {result["corner"].upper()}'
                 f'     •     {p["VDDVAL"]:g} V     •     {p["TEMP_C"]:g} °C',
                 color=NAVY, weight="bold", fontsize=15)
    for ax, y, title, unit, color in (
            (axes[0], drive, "Loaded IF at the booster input", "mV pp", NAVY),
            (axes[1], ctrl, "AGC control voltage", "V", COPPER),
            (axes[2], sense, "Regulated IF at the isolation buffer", "mV pp", TEAL),
            (axes[3], audio, "Audio after the board filter, final DC removed", "mV", NAVY)):
        ax.plot(t, y, lw=1.6, color=color)
        ax.set_title(title, fontsize=11, weight="bold", loc="left", color=NAVY)
        ax.set(ylabel=unit, xlim=(0, end))
        ax.axvspan(start, end, color=TEAL, alpha=.08)
        if "reference_window" in result:
            ax.axvspan(1.5, 3.5, color=COPPER, alpha=.06)
    axes[0].set_title(f"Final window    {start:g}–{end:g} ms", loc="right",
                      fontsize=10, color=TEAL)
    axes[-1].set_xlabel("Time (ms)    •    IF traces show peak-to-peak swing in 10 µs intervals")
    save(fig, path)
