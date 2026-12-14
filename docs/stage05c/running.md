# Run Stage 05C in the TinyTapeout VM

Run the Python commands **from the repository root** with the project's virtual environment active. [Results and design](README.md) · [Board values in SI units](../../config/stage05c.json)

## First look with zero simulations

```bash
python scripts/review_stage05c.py
```

This reads the saved Stage 05B and 05C full receiver results. Open `build/stage05c/review/margins.svg`. Start at low volume for `comparison.wav`. The wanted 1 kHz tone stays at −20 dBFS peak throughout.

| Time | Equal-strength neighbor | Board |
|---|---|---|
| 0–2 s | +9 kHz | 05B |
| 2–4 s | +9 kHz | 05C |
| 4–6 s | +10 kHz | 05B |
| 6–8 s | +10 kHz | 05C |

These are repeated 2 ms tone reconstructions from the 40 measured output magnitudes. The phase estimate uses measured pad phases and the complex filter transfer. The recording omits DC, atmospheric noise, speech, fading and speaker response. Listen for the high whistle at 5.5 or 6.5 kHz. A level-matched comparison hides differences in absolute output voltage.

## Short checks

```bash
pdk="$PDK_ROOT/sky130A/libs.tech/ngspice/sky130.lib.spice"
python scripts/run_stage05c.py --check-netlist
python -m unittest discover -s tests
python scripts/run_stage05c.py --pdk-library "$pdk"
```

The two checks cover the receiver and replay schematics. The default experiment runs small-signal sweeps only. With the pinned upstream models, use `--raw-models _deps/sky130_fd_pr` in place of `--pdk-library "$pdk"`. See [model setup](../../models/README.md). The two model sources can give slightly different numbers.

Open `build/stage05c/ac/tt_1.8_27/response.svg`. The original and retuned IF curves should peak close to 455 kHz. The second panel should show about −2.0, −4.4 and −1.8 dB at 4 kHz for 05B, the IF change alone and both changes together. The script also writes `ac.json` and `envelope.csv`. The three-port check compares complex AC voltages against a second ngspice run of the retuned circuit. Agreement within 0.01% verifies this calculation only.

For the slow/cold case try `--corner ss --vdd 1.71 --temp -20`. The other settings are listed in [corners.csv](corners.csv).

## Short Xschem experiment

```bash
python scripts/replay_stage05b.py --stage 05c --scene plus9
python scripts/replay_stage05b.py --stage 05c --scene plus9 --prepare-only
(cd xschem && xschem --rcfile xschemrc -N receiver_stage05b_replay_gui.spice receiver_stage05b_replay_tb.sch)
```

Expect about 4.20 mV peak and 32.27 dB margin for the +9 kHz replay, compared with 32.46 dB on the complete board. Netlist and simulate. Open XLP to see the two filters. Use `--stage 05b` to inspect the previous board with its own recorded input. The replay reconstructs the measured pad voltage and drives only the board audio filter. Settling and small spectral components can differ from the complete receiver. For a change to IF components, use the AC sweep or the full simulation below.

## Optional full receiver

Both stages use the **same wired board**. Its component values come from the prepared includes. Descend into IC1, XCORE and XIF for the transistor-level IF, or inspect XT1 through XT3 and XLP on the board. Prepare one stage and case at a time. Preparing another one replaces the active includes. Read the previous waveform first.

```bash
python scripts/run_stage05c.py --prepare-only --case adjacent --spacing-khz 9 \
  --pdk-library "$pdk"
(cd xschem && xschem --rcfile xschemrc -N receiver_stage05b_gui.spice receiver_stage05b_tb.sch)
```

In Xschem, netlist and simulate. Wait for the output plots. The FFT uses the final 2 ms after 1.5 ms of settling. Then close Xschem and run this with the **same options**. Do not prepare or netlist again before reading the result.

```bash
python scripts/run_stage05c.py --read-gui --case adjacent --spacing-khz 9 \
  --pdk-library "$pdk"
```

Read `result.json` and `receiver.svg` in the printed directory. The next GUI measurement of the same case and variant replaces this report. The pad and loaded output have independent screens. A failed raw pad screen is expected with a close neighbor. Check the filtered screen and the stricter channel-spacing target separately.

For a batch simulation, skip the GUI steps and run

```bash
python scripts/run_stage05c.py --analysis receiver --case adjacent --spacing-khz 9 \
  --pdk-library "$pdk" --reuse
```

The batch runner caches complete traces by inputs, model provenance and simulator version. A GUI run has a different output grid and is read with `--read-gui`. A full transient can take tens of minutes and hundreds of MB. Pick one case if you just want to check your installation.

| Experiment | Options after `--analysis receiver` |
|---|---|
| Adjacent | `--case adjacent --spacing-khz 9` or `-9`, `10`, `-10` |
| Retuned IF and original audio | Add `--if-only` to the same receiver or GUI command |
| Single station at 1 MHz | `--case nominal` |
| Preserve 4 kHz audio at 980 kHz | `--case three_low` |
| +20 dB neighbor at +20 kHz | `--case blocker` |

Each trace covers both 0.5–2.5 and 1.5–3.5 ms. The earlier window lives under `original_window` for direct comparison with 05B. Top-level `pass` uses the existing receiver screen on the later window. For adjacent scenes, `meets_target` additionally requires ≥30 dB at ±9 kHz or ≥35 dB at ±10 kHz. A missed design target remains visible even when the basic screen passes.
