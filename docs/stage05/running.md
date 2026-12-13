# Stage 05 in the TinyTapeout VM

Start in the repository root with your existing virtual environment. This guide has three independent paths. Only the last one runs the complete receiver transient.

## 1. Explore the dial offline

Open [dial.html](dial.html) from your checkout in Firefox. It contains the reference RF data and works offline.

- Start at **1000 kHz** with **DX**. A +20 dB station 20 kHz higher arrives at the mixer about 12.4 dB stronger than the wanted station. The IF filter still has work to do.
- Choose **Image**. The same +20 dB input is now at 1910 kHz and arrives about 23.2 dB below the wanted carrier. Both carriers translate to 455 kHz at the target LO.
- Choose **Local**. The wanted voltage drops and the passband widens. Select DX again and move to 530 or 1800 kHz to see both capacitor sections track the dial.

## 2. Check your installation and the RF input

```bash
source .venv/bin/activate
python scripts/run_stage05.py --check-netlist
python -m unittest discover -s tests
python scripts/run_stage05.py
```

Expect `Xschem/netlist agreement checked.`, an `OK` test result, and a short ngspice AC/noise sweep. At 1 MHz the predicted peak is close to 1000.05 kHz, bandwidth 18.41 kHz and image rejection 43.16 dB. Open the printed `response.svg` in Firefox. The default sweep uses the Xschem loop, coupling capacitor, split pad and a linear gate estimate. No PDK is required for this path.

Try any of these independent experiments.

```bash
python scripts/run_stage05.py --rf-khz 530
python scripts/run_stage05.py --rf-khz 1800
python scripts/run_stage05.py --trim-pf 1
python scripts/run_stage05.py --coil-q 30
python scripts/run_stage05.py --gain local
```

Positive trim lowers the RF resonance without changing the LO. Lower winding Q broadens the response. The 10 kΩ local shunt drops nominal gain from 54.26 to 5.90 V/V. `--q` changes the LO tank Q in the full receiver. `--coil-q` changes the antenna winding.

To replace the estimated gate load with the physical SKY130 mixer in each static switch state, use the installed PDK.

```bash
pdk="$PDK_ROOT/sky130A/libs.tech/ngspice/sky130.lib.spice"
python scripts/run_stage05.py --analysis mixer --pdk-library "$pdk"
```

Expect about 54.18 V/V at 1 MHz in both states. The LO is held at 0 or 1.8 V for this loading test. Neither short sweep computes recovered audio.

## 3. Explore the receiver in Xschem

This is the long experiment. One run is enough to explore the hierarchy and measure the saved waveform.

```bash
pdk="$PDK_ROOT/sky130A/libs.tech/ngspice/sky130.lib.spice"
python scripts/run_stage05.py --prepare-only --case three_low --pdk-library "$pdk"
cd xschem
xschem --rcfile xschemrc -N receiver_stage05_gui.spice receiver_stage05_tb.sch
```

Preparation writes the Stage 05 includes. Use the GUI netlist name shown above to keep the tracked netlist intact. Open **XANT** for the winding and RF capacitor, **XTANK** for the LO section and **IC1 → XCORE → XMIX** for the switching transistors. IC1 still uses its Stage 04 symbol.

Netlist and simulate in Xschem. The three carriers each induce 0.60 µV peak in the winding. Check the antenna waveform, the LO startup, the filtered IF and the final audio. The spectral plots show uncalibrated FFT magnitudes. Use the numerical measurements for peak amplitudes.

| GUI case | Tuned RF | RF capacitor | LO target | Selected audio |
|---|---:|---:|---:|---:|
| `three_low` | 980 kHz | 96.62 pF | 1435 kHz | 4 kHz |
| `three_wanted` | 1000 kHz | 92.27 pF | 1455 kHz | 1 kHz |
| `three_high` | 1020 kHz | 88.17 pF | 1475 kHz | 3.5 kHz |

In the reference `three_low` case, expect roughly 32.6 µV peak for the 980 kHz carrier at the gate, a 1435 kHz LO, a 455 kHz IF and about 2.89 mV peak at 4 kHz. The audio should show eight cycles across the last two milliseconds. [View the saved trace](three_low.svg).

Back in the repository root, measure the saved GUI data without another simulation.

```bash
cd ..
python scripts/run_stage05.py --read-gui --case three_low --pdk-library "$pdk"
```

Use the same options as preparation. The reader checks the netlist, includes, modification times, column order and time range. It rejects a stale or incomplete trace. It writes `result.json` and a four-panel `receiver.svg` under `build/stage05/gui/`. Read it before preparing another GUI case. GUI data and Python simulation caches are separate.

## Optional batch work

For a full transient from Python, choose one case. A 2.5 ms switched simulation can take tens of minutes and hundreds of MB. The second command below sets up a different test.

```bash
python scripts/run_stage05.py --analysis receiver --case nominal --pdk-library "$pdk" --reuse
python scripts/run_stage05.py --analysis receiver --case adjacent --spacing-khz -9 --interferer-db 20 --pdk-library "$pdk" --reuse
```

`--rf-khz` selects an integer dial setting for single-station and interference cases. The three-station scenes select their own dial position. `--emf-uv` is induced carrier peak voltage in microvolts. `--cap-pf` overrides the LO section. `--trim-pf` offsets the RF section.

- `image` adds an equal carrier at RF + 910 kHz. `image_only` removes the wanted carrier and reports leakage without a wanted-audio pass criterion.
- `adjacent` adds an equal +10 kHz neighbor by default. Choose ±9 or ±10 kHz. `blocker` adds a +20 dB carrier 20 kHz higher. The added station carries 3.5 kHz audio.
- `no_rf` removes every RF signal while the LO continues to run.
- `powerup` starts from 0 V. Add `--delay-ms 20` for a 20.5–22.5 ms observation window. This simulates the entire delay and saves just the tail. It can take hours. The normal powered cases are appropriate for station selection.

The following commands regenerate reports under `build/stage05/reports`. The last command starts any missing full receiver cases and reuses matching completed runs. Selecting cases explicitly avoids an accidental full campaign.

```bash
python scripts/check_stage05.py
python scripts/dial_stage05.py
python scripts/plot_stage05.py
python scripts/check_stage05.py --suite mixer --pdk-library "$pdk"
python scripts/check_stage05.py --suite receiver --only nominal image --pdk-library "$pdk"
```

For the upstream-model alternative, substitute `--raw-models _deps/sky130_fd_pr` after the [pinned model setup](../../models/README.md). A failed receiver screen exits nonzero and preserves its measurements. Inspect the case and criteria before interpreting the exit status.

To reproduce the [reference cases](receiver.csv) on another system, the exact scene names are `nominal three_low image adjacent blocker weak strong local no_rf`. Reproducing all nine requires several GB. To do that, list those names after `--only`. The DX overload case and the two interference cases with strong beat components are deliberate limits. They return a nonzero status after saving the report. The optional filter estimate never changes this result.
