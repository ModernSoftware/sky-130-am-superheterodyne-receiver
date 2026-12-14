# Stage 05B in the TinyTapeout VM

Start in the repository root with the existing Python environment active. The first two experiments require ngspice and the usual Python packages. Only the schematic checks and the GUI require Xschem. The full receiver transient is optional.

## 1. Check the circuit and try the fast experiment

```bash
python scripts/run_stage05b.py --check-netlist
python -m unittest discover -s tests
python scripts/run_stage05b.py
python scripts/replay_stage05b.py --scene plus10
```

Expect two netlist agreement messages, one for each editable bench. The default AC sweep takes the same filter, output load and split pad from the full netlist and drives the core end of the pad with an ideal voltage. Look for a **4.845 kHz** half-power point, about **−0.68 dB at 4 kHz**, **−10.83 dB at 6.5 kHz** and **−25.46 dB at 10 kHz**. The response plot is under `build/stage05b/ac/`. The replay runs a short transient of the filter alone. Compare the strongest unwanted component at the pad with the one at the filter output.

To use the transistor-level SKY130 output buffer in the AC sweep, include the PDK. If you kept a Stage 05 GUI measurement, you can also project it through the measured AC response.

```bash
pdk="$PDK_ROOT/sky130A/libs.tech/ngspice/sky130.lib.spice"
python scripts/run_stage05b.py --pdk-library "$pdk" \
  --input build/stage05/gui/three_low/result.json
```

Omit the entire `--input` line if the file is unavailable. The four built-in cases always use [the Stage 05 reference measurements](../stage05/receiver.json). The extra row labelled `input` uses your file. A 2.894 mV peak pad tone at 4 kHz should project to about 2.676 mV. Open `build/stage05b/driver_tt/response.svg`. These estimates use the saved peak amplitudes. They cannot recover phase or change a receiver pass flag.

## 2. Explore the beats in Xschem without simulating RF

```bash
python scripts/replay_stage05b.py --scene plus10 --prepare-only
(
  cd xschem
  xschem --rcfile xschemrc -N receiver_stage05b_replay_gui.spice receiver_stage05b_replay_tb.sch
)
```

Netlist and simulate. The subshell returns you to the repository root. The input is the measured **loaded pad** from the saved Stage 05B switched run, reconstructed from its DC value and the amplitudes and phases of all 40 audio bins. The voltage source fixes this waveform while the actual filter and load solve in ngspice.

- Open **XLP**, then **XFA** or **XFB** to see the two sections and the board follower models.
- In the time plot compare the ripple on the wanted 1 kHz sine wave before and after filtering. The phase shift is real. The plotted signals have their means removed separately.
- In the spectrum compare 1, 3.5, 6.5 and 10 kHz. The vertical unit is dB relative to 1 µV peak. Subtract levels in the same trace to read margin.
- Prepare `plus9` instead and simulate again. Look at **5.5 kHz**. Then try `three_low` to check preservation of 4 kHz audio. Other scenes are `minus9`, `minus10`, `blocker` and `nominal`.

The replay runs 4 ms and measures the last 2 ms. Its time origin differs from the original RF transient. It omits RF ripple, startup, components outside 500 Hz–20 kHz and any changes to the pad caused by modifying the filter. The [complete switched runs](README.md) are the reference for receiver decisions.

## 3. Optional full receiver

For a single long run from Python, use the following command. `--reuse` checks the input hash and only reuses matching complete data on this machine. The checked-in measurements do not populate that cache.

```bash
python scripts/run_stage05b.py --analysis receiver --case adjacent \
  --spacing-khz 10 --pdk-library "$pdk" --reuse
```

For Xschem instead, use the full bench. Each simulation can take tens of minutes and hundreds of MB. There is no need to run the same case from both interfaces.

```bash
python scripts/run_stage05b.py --prepare-only --case adjacent --spacing-khz 10 --pdk-library "$pdk"
(
  cd xschem
  xschem --rcfile xschemrc -N receiver_stage05b_gui.spice receiver_stage05b_tb.sch
)
python scripts/run_stage05b.py --read-gui --case adjacent --spacing-khz 10 --pdk-library "$pdk"
```

Netlist and simulate before leaving Xschem. Inspect **IC1 → XCORE** for the transistor-level receiver. **XLP** is outside the chip, connected to the audio pad. Use the same options to read the saved trace before preparing another scene. The reader checks the generated netlist, includes, file times and waveform columns. It writes `result.json` and `receiver.svg` under `build/stage05b/gui/adjacent/`. The Stage 05 and Stage 05B GUI traces have separate filenames.

Choose `--spacing-khz -10`, `-9`, `9` or `10` with `--case adjacent`. For `--case nominal`, `--case three_low` or `--case blocker`, omit the spacing option. The blocker is a +20 dB carrier at +20 kHz. A full run outside the screen exits nonzero **after** writing results. Compare `raw_pass` and `raw_audio` at the pad with `pass` and `audio` at the filter output. A failed interference screen can coexist with a converged simulation.

The published runs used `--raw-models _deps/sky130_fd_pr` in place of `--pdk-library "$pdk"`. See [model setup](../../models/README.md). Small differences in the weakest bins are expected across model installations.
