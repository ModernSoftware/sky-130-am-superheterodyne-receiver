"""Drive the board filter from the measured pad's DC and 40 complex audio bins."""
import argparse
import json
import os
import re
import subprocess

import numpy as np

from run_stage05b import CONFIG, WORK, audio_plots, bench, rf

BASE = bench.GUI / "receiver_stage05b_replay_tb.spice"
SOURCE = bench.ROOT / "docs/stage05b/receiver.json"


def include(record, gui=False):
    pad = record["raw_audio"]
    amp = np.array(pad["peaks_v_500hz_to_20khz"])
    phase = np.array(pad["phase_rad_500hz_to_20khz"])
    if (amp.shape != (40,) or phase.shape != (40,) or (amp < 0).any()
            or not np.isfinite(np.r_[amp, phase, pad["audio_dc_v"]]).all()):
        raise ValueError("Expected 40 finite peak amplitudes and phases plus DC")
    # Preserve the editable 05B replay. For 05C, use the recorded retuned sections.
    params = {**CONFIG, "AUDIOLOAD": record["params"]["AUDIOLOAD"]}
    if record.get("variant") == "combined":
        params.update({k: record["params"][k] for k in CONFIG})
    terms = [f"{pad['audio_dc_v']:.15g}"]
    for i, (v, phi) in enumerate(zip(amp, phase), 1):
        terms.append(f"{v:.15g}*cos({2*np.pi*500*i:.15g}*t+({phi:.15g}))")
    wave = ".func af_replay(t) {" + "\n+ +".join(terms) + "}\n"
    body = "tran 488.28125n 4m 0 100n\n"
    if gui:
        body += "linearize v(audio) v(filtered)\n" + audio_plots(4096, 8191)
    else:
        body += "wrdata replay.dat v(audio) v(filtered)"
    return bench.parameters(params) + wave + bench.control(body)


def replay(record, folder, ngspice):
    folder.mkdir(parents=True, exist_ok=True)
    (folder/"stage05b_replay.inc").write_text(include(record))
    path = folder/"replay.dat"
    path.unlink(missing_ok=True)
    run = subprocess.run([ngspice, "-b", str(BASE)], cwd=folder, text=True,
                         stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=60)
    (folder/"ngspice.log").write_text(run.stdout)
    if run.returncode or re.search(bench.BAD, run.stdout) or not path.is_file():
        raise RuntimeError(f"Replay failed, see {folder/'ngspice.log'}")
    data = np.loadtxt(path, skiprows=1)
    if (data.ndim != 2 or data.shape[1] != 3 or not np.isfinite(data).all()
            or not (np.diff(data[:, 0]) > 0).all() or data[0, 0] > .002 or data[-1, 0] < .004-1e-12):
        raise ValueError("Invalid audio replay")
    t = .002 + np.arange(4096)*(.002/4096)
    tone = record["signals"]["FM_"+record["selected"]]
    index = int(tone/500)
    result = {"selected_hz": tone, "source_sha256": record["simulation"]["sha256"]}
    for i, key in ((1, "pad"), (2, "output")):
        y = np.interp(t, data[:, 0], data[:, i])
        bins = 2*abs(np.fft.rfft(y-y.mean())[:41])/len(t)
        result[key] = {"tone_v": float(bins[index]), "other": rf.strongest_other(bins, index)}
    bench.dump(folder/"result.json", result)
    return result


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stage", choices=("05b", "05c"), default="05b")
    parser.add_argument("--scene", default="plus10",
                        help="nominal, three_low, plus9, minus9, plus10, minus10, blocker")
    parser.add_argument("--prepare-only", action="store_true", help="Write just the Xschem include")
    parser.add_argument("--ngspice", default=os.environ.get("NGSPICE", "ngspice"))
    args = parser.parse_args(argv)
    source = SOURCE if args.stage == "05b" else SOURCE.parents[1]/"stage05c/receiver.json"
    scenes = json.loads(source.read_text())
    if args.scene not in scenes:
        parser.error(f"Choose a saved scene from {', '.join(scenes)}")
    record = scenes[args.scene]
    if args.prepare_only:
        (bench.GUI/"stage05b_replay.inc").write_text(include(record, gui=True))
        print(f"Prepared {args.scene}. Simulate receiver_stage05b_replay_tb.sch in Xschem.")
        return
    root = WORK if args.stage == "05b" else WORK.parent/"stage05c"
    result = replay(record, root/"replay"/args.scene, args.ngspice)
    print(f'Audio replay  |  {args.stage.upper()}  |  {args.scene}  |  selected {result["selected_hz"]} Hz')
    for name in ("pad", "output"):
        level, other = result[name]["tone_v"], result[name]["other"]
        print(f'{name}  {level*1e3:.4f} mV peak  |  {other["hz"]} Hz is '
              f'{other["below_selected_db"]:.2f} dB below selected')


if __name__ == "__main__":
    main()
