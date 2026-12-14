"""Compare saved switched runs and listen to level-matched tone reconstructions."""
import json
import wave

import numpy as np

from check_stage05b import BINS, transfer
from plot_stage05b import NAVY, TEAL, COPPER, plt, save
from run_stage05c import ROOT, WORK

NEIGHBORS = ("minus10", "minus9", "plus9", "plus10")
RATE = 48000


def tone(record):
    """Two seconds, 40 measured magnitudes and pad phases shifted by the board model."""
    if record["signals"]["FM_"+record["selected"]] != 1000:
        raise ValueError("The comparison requires a selected 1 kHz tone")
    peaks = np.asarray(record["audio"]["peaks_v_500hz_to_20khz"])
    phase = np.asarray(record["raw_audio"]["phase_rad_500hz_to_20khz"])
    if (peaks.shape != (40,) or phase.shape != peaks.shape or (peaks < 0).any()
            or not np.isfinite(peaks+phase).all() or peaks[1] <= 0):
        raise ValueError("Expected a valid 1 kHz reference and 40 audio bins")
    pad, out = transfer(BINS, record["params"])
    phase = phase + np.angle(out/pad)
    phase -= phase[1] * BINS/1000
    n = RATE//500
    spectrum = np.zeros(n//2+1, dtype=complex)
    spectrum[1:41] = (n/2)*.1*peaks/peaks[1]*np.exp(1j*phase)
    y = np.tile(np.fft.irfft(spectrum), 1000)
    ramp = np.sin(np.linspace(0, np.pi/2, RATE//25))**2
    gap = RATE//10
    y[:len(ramp)] *= ramp
    y[-gap-len(ramp):-gap] *= ramp[::-1]
    y[-gap:] = 0
    if np.max(abs(y)) >= 1:
        raise ValueError("Comparison would clip")
    return np.rint(y*32767).astype("<i2")


def compare(old, new, folder):
    folder.mkdir(parents=True, exist_ok=True)
    levels = []
    for name in NEIGHBORS:
        a, b = old[name], new[name]
        if (a["signals"] != b["signals"] or a["selected"] != b["selected"]
                or a["window_start_ms"] != b["original_window"]["window_start_ms"]):
            raise ValueError("Different scene or measurement window for " + name)
        values = [r["audio"]["strongest_other"]["below_selected_db"]
                  for r in (a, b["original_window"], b)]
        print(f"{name:7s}  05B {values[0]:5.2f}  |  05C same window {values[1]:5.2f}  |  "
              f'05C later {values[2]:5.2f} dB  |  target {b["target_db"]} dB')
        levels.append(values)
    fig, ax = plt.subplots(figsize=(10.6, 4.6), layout="constrained")
    fig.suptitle("Stage 05C    /    Equal-strength adjacent carriers",
                 weight="bold", color=NAVY, fontsize=15)
    x = np.arange(len(NEIGHBORS))
    labels = ("05B   0.5–2.5 ms", "05C   0.5–2.5 ms", "05C   1.5–3.5 ms")
    for i, (label, color) in enumerate(zip(labels, (COPPER, NAVY, TEAL))):
        bars = ax.bar(x+(i-1)*.245, np.asarray(levels)[:, i], width=.225, label=label, color=color)
        ax.bar_label(bars, fmt="%.1f", fontsize=9, padding=3, color=color)
    targets = [new[k]["target_db"] for k in NEIGHBORS]
    ax.scatter(x+.405, targets, color=NAVY, marker="D", label="Design target", s=32)
    ax.set(xticks=x, xticklabels=["−10", "−9", "+9", "+10"],
           ylim=(0, max(np.max(levels), max(targets))*1.26), xlabel="RF offset (kHz)",
           ylabel="1 kHz tone over strongest other line (dB)")
    ax.legend(ncol=4, frameon=False, loc="upper center")
    save(fig, folder/"margins.svg")
    with wave.open(str(folder/"comparison.wav"), "wb") as stream:
        stream.setparams((1, 2, RATE, 0, "NONE", "not compressed"))
        for key in ("plus9", "plus10"):
            for record in (old[key], new[key]):
                stream.writeframes(tone(record).tobytes())
    print("Illustrative tones, two seconds each. Start at low volume.")
    print("+9 kHz 05B then 05C, +10 kHz 05B then 05C. Files in", folder)


if __name__ == "__main__":
    records = [json.loads((ROOT/"docs"/stage/"receiver.json").read_text())
               for stage in ("stage05b", "stage05c")]
    compare(*records, WORK/"review")
