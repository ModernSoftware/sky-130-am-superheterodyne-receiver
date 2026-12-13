"""Floorplan budgets and dual-gang tracking model for the Stage 04 candidate."""
import csv
import json
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

from area_stage03 import inventory, report
from run_stage04 import BASE, ROOT, bench, rf_section, shaped_section

OUT = ROOT / "docs/stage04"
LO = json.loads((ROOT / "config/stage04.json").read_text())
plt.rcParams.update({"svg.fonttype": "none", "svg.hashsalt": "stage04",
                     "font.size": 10, "text.color": "#18304a", "axes.edgecolor": "#c3d2dd",
                     "axes.labelcolor": "#18304a", "xtick.color": "#425b70", "ytick.color": "#425b70"})


def save(fig, filename):
    fig.savefig(OUT / filename, bbox_inches="tight", metadata={"Date": None})
    plt.close(fig)


def area_plan():
    params = json.loads((ROOT / "config/stage03d.json").read_text()) | LO
    devices = inventory(BASE.read_text(), params, root="receiver_stage04_core")
    plan = report(devices)
    plan["warning"] = "Block allocation only. Actual pad access, matching, isolation, routing and design rules require layout verification."
    # x, y, width and height in micrometres, within the 334 x 225 planning rectangle.
    blocks = {"LO": (5, 142, 60, 78), "Mixer": (70, 142, 60, 78),
              "Limiter": (135, 142, 73, 78), "IF and bias": (5, 5, 203, 132),
              "Detector and audio": (214, 5, 115, 215)}
    grouped = {name: [] for name in blocks}
    for d in devices:
        path = d["instance"].split("/")
        name = {"XOSC": "LO", "XMIX": "Mixer"}.get(path[1])
        if path[1] == "XIF":
            name = {"XLIMIT": "Limiter", "XDET": "Detector and audio"}.get(path[2], "IF and bias")
        grouped[name].append(d)
    fig, ax = plt.subplots(figsize=(8.8, 6))
    ax.set(xlim=(0, 334), ylim=(0, 225), aspect="equal", xlabel="µm", ylabel="µm")
    ax.set_title("Four-tile area budget     /     block reservations", loc="left", pad=14, weight="bold")
    colors = ["#0b6b70", "#165383", "#536289", "#253e58", "#376986"]
    plan["blocks"] = {}
    for (name, (x, y, w, h)), color in zip(blocks.items(), colors):
        estimate = report(grouped[name])["planning_area_um2"]
        plan["blocks"][name] = dict(x_um=x, y_um=y, width_um=w, height_um=h,
                                    budget_um2=w*h, estimate_um2=estimate)
        ax.add_patch(Rectangle((x, y), w, h, color=color))
        ax.text(x+w/2, y+h/2+8, name, color="white", ha="center", weight="bold")
        ax.text(x+w/2, y+h/2-9, f"{estimate:,.0f} / {w*h:,}", color="white", ha="center", fontsize=9)
    fig.text(.18, .005, "Estimated / reserved area (µm²)    •    White space allows for channels and edge clearance", fontsize=9)
    save(fig, "area.svg")
    bench.dump(OUT / "area.json", plan)


def tank_pf(lo_khz):
    # L in series with the divider bypass, neglecting loss. Active loading
    # and stray/pad contributions are fitted together as effective capacitance.
    return 1e12 / ((2*np.pi*lo_khz*1e3)**2 * LO["LTANK"] - 1/LO["CBYPASS"])


def tracking():
    anchors = np.array([530, 1000, 1800])
    target = anchors + 455
    caps = np.array([LO["tuning_pf"][str(rf)] for rf in anchors])
    coeff = np.polyfit(1000/target, tank_pf(target) - caps, 2)
    rf = np.arange(530, 1801)
    wanted = rf + 455
    # Assumed antenna model: 240 uH in parallel with 15 pF fixed plus the RF gang.
    section = rf_section(rf)
    def tuned_cap(lo_khz):
        return tank_pf(lo_khz) - np.polyval(coeff, 1000/lo_khz)

    def error(actual):
        axis = np.linspace(2450, 850, 32001)
        if actual.min() < tuned_cap(axis[0]) or actual.max() > tuned_cap(axis[-1]):
            raise ValueError("Tracking curve outside inversion range")
        return np.interp(actual, tuned_cap(axis), axis) - wanted

    # Illustrative padder and trimmer fits. No oscillator model runs here.
    same = error(26.32 + section * 998.69 / (section + 998.69))
    gang = 1.2604 * section
    scaled = error(20.88 + gang * 519.67 / (gang + 519.67))
    shaped = error(shaped_section(rf, LO["tuning_pf"]))
    candidates = []
    for i, f in enumerate(rf):
        if f % 10 == 0:
            candidates.append((f, section[i], tuned_cap(wanted[i]), same[i], scaled[i], shaped[i]))
    with (OUT / "tracking.csv").open("w", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(["rf_khz", "rf_section_pf", "required_lo_pf", "equal_error_khz", "scaled_error_khz", "shaped_error_khz"])
        for row in sorted(candidates):
            writer.writerow([round(float(x), 5) for x in row])
    with (OUT / "startup.csv").open() as stream:
        dial = [r for r in csv.DictReader(stream) if r["group"] in ("dial", "midpoint")]
    fig, (left, right) = plt.subplots(1, 2, figsize=(12, 4.2), layout="constrained")
    left.plot(rf, section, label="RF gang", color="#185886", lw=2)
    left.plot(rf, tuned_cap(wanted), label="Required LO tuning", color="#087869", lw=2)
    left.set(title="Required tuning law", ylabel="Capacitance (pF)")
    right.axhspan(-5, 5, color="#d5ece9", label="±5 kHz window")
    right.plot(rf, same, color="#a14c18", label="Equal sections")
    right.plot(rf, scaled, color="#185886", lw=2, label="Scaled LO section")
    right.plot(rf, shaped, color="#087869", label="Shaped LO section")
    right.scatter([float(r["rf_khz"]) for r in dial], [float(r["error_hz"])/1e3 for r in dial],
                  s=17, color="#087869", label="SPICE, shaped section", zorder=3)
    right.set(title="Tracking with fixed padding and trim", ylabel="LO − RF − 455 kHz (kHz)")
    for ax in (left, right):
        ax.set(xlabel="RF frequency (kHz)", xlim=(530, 1800))
        ax.grid(color="#d4dee6", alpha=.6)
        ax.legend(frameon=False, fontsize=9)
    save(fig, "tracking.svg")
    print("Worst absolute errors (kHz)", abs(same).max(), abs(scaled).max(), abs(shaped).max())


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True, parents=True)
    area_plan()
    tracking()
