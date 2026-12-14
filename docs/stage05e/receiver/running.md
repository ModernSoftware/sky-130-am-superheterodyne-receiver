# Explore the Stage 05E receiver

[Measurements](README.md) · [Receiver schematic](../../../xschem/receiver_stage05e_tb.sch) · [Isolated AGC guide](../running.md)

Use the existing virtual environment from the **repository root**. The short IF fixture and the receiver have separate scripts, schematics and generated files.

## Start with the saved runs

```bash
python scripts/review_stage05e_receiver.py
python scripts/run_stage05e_receiver.py --check-netlist
python -m unittest discover -s tests
```

The review compares the [16 baseline runs](measurements) and [six full-radio filter trials](trial) without a PDK or a new transient. The second command needs Xschem. Look in `build/stage05e/receiver/review/`.

| File | What to look for |
|---|---|
| `strong.svg`, `cold_strong.svg` | Watch the same 6 µV station at 27 °C and −20 °C. Follow the incoming IF, control voltage, regulated IF and filtered audio. The shaded intervals mark 1.5–3.5 and 5.5–7.5 ms. |
| `neighbors.svg` | Compare the raw pad and filtered output. A negative margin means another spectral line exceeds the wanted tone. |
| `listening.wav` | **Start at low volume.** Each example lasts two seconds. Listen to the 1 kHz station alone, with an equal neighbor at +9 kHz, then with that neighbor 20 dB stronger. All three clips use one gain setting. |

The audio repeats a reconstruction of the final 2 ms using measured amplitudes and phases at 500 Hz intervals through 20 kHz. This demonstrates relative tone and beat levels. It omits DC, startup, random noise and changes between cycles.

## One optional live experiment

The baseline cold run is an expected screen miss. Look for about 7.63 mV peak and 5.28% filtered H2–H5 after settling. For a direct comparison with the cold bench, run **one** full radio transient at −20 °C. The board now drives the IF chain. The 6 µV value is peak carrier EMF in the antenna. The bench's 5.4 mV was an independently specified IF stimulus. Even with the same temperature the two drives will differ.

```bash
pdk="$PDK_ROOT/sky130A/libs.tech/ngspice/sky130.lib.spice"
radio=(--emf-uv 6 --temp -20 --delay-ms 4 --pdk-library "$pdk")
python scripts/run_stage05e_receiver.py "${radio[@]}" --prepare-only
(
  cd xschem
  xschem --rcfile xschemrc -N receiver_stage05e_gui.spice receiver_stage05e_tb.sch
)
python scripts/run_stage05e_receiver.py "${radio[@]}" --read-gui
```

In Xschem, descend through **IC1 → XCORE → XIF → XAGC** to inspect the transistors. Return to **receiver_stage05e_tb.sch** before generating the netlist and running the simulation. Wait for completion and close Xschem without generating another netlist. The subshell returns you to the repository root. The last command checks the top-level netlist, parameters, file times and waveform columns before measuring the run.

The full 7.5 ms run can take a long time. The display shows the control voltage and IF during startup and the final 2 ms of audio and spectra. Zoom in on `v(xic1.xcore.xif.isolated)` to resolve the individual 455 kHz cycles. The other useful traces are `v(xic1.if_out)`, `v(xic1.xcore.xif.xagc.ctrl)`, `v(audio)` and `v(filtered)`. The readback writes `result.json`, `receiver.svg`, `trajectory.svg` and `trajectory.csv` to the printed folder. GUI output for the same case name is replaced on the next readback. Save a copy before comparing different options for that case.

For **batch** use the same two shell variables and run just the command below. It reuses matching complete batch data. GUI and batch data are independent.

```bash
python scripts/run_stage05e_receiver.py "${radio[@]}" --reuse
```

A single-run command exits nonzero after saving the results if the final receiver screen or adjacent target fails. A failing early window alone does not cause an error. A simulation or readback error requires investigation before interpreting any numbers.

## Other experiments

For another batch experiment, start with `python scripts/run_stage05e_receiver.py --reuse --pdk-library "$pdk"` and append **one** option set below. These are independent recipes. The default stop is 3.5 ms. Adding `--delay-ms 4` retains startup and moves the final measurement to 5.5–7.5 ms in both Xschem and batch.

| Options | Scene |
|---|---|
| Default, or `--emf-uv 0.06` | 0.6 or 0.06 µV at 1 MHz, 1 kHz modulation |
| `--emf-uv 6 --delay-ms 4` | Strong station at room temperature |
| `--case three_low` | 980 kHz with a 4 kHz tone among three stations |
| `--case adjacent --spacing-khz -9` | Equal carrier 9 kHz below. Also try 9, −10 or 10 |
| `--case adjacent --spacing-khz 9 --interferer-db 20` | Deliberately severe +9 kHz test. Use `-9` for the other side |
| `--case blocker` | Same 20 dB advantage at +20 kHz |
| `--corner ff --vdd 1.89`, `--corner ss --vdd 1.71`, `--temp 85` | Three separate checks at nominal RF level |

The set of 16 baseline runs is optional and can take hours and several GB. Run `python scripts/review_stage05e_receiver.py --sweep --pdk-library "$pdk"` to collect all cases under `build/stage05e/receiver/review/measurements/`. Add `--with-trial` to also simulate the six loaded board variants. The sweep retains screen misses for comparison and stops on a simulator or measurement error. It leaves the published data unchanged. To use the pinned models after running `python scripts/fetch_models.py`, substitute `--raw-models _deps/sky130_fd_pr` for the library option.

## Quick filter experiment

This pair of short ngspice replays uses the last 2 ms of the saved cold pad signal. Both run without a PDK.

```bash
python scripts/replay_stage05b.py --stage 05e --scene cold_strong
python scripts/replay_stage05b.py --stage 05e --scene cold_strong --trial-filter
```

Expect roughly **5.27% → 4.64%** at the filter output, with the same 4.82% pad signal. Try `--scene three_low` to see the cost at 4 kHz. The same scenes work with `--prepare-only` on the existing `receiver_stage05b_replay_tb.sch` replay fixture. The replay uses the measured pad's DC and 40 complex audio bins as a fixed source. It does not run the receiver.

To include the changed load, add `--trial-filter` to a complete radio run. Use the same option for both preparation and readback. The trial results go in the separate `build/stage05e/receiver/trial_filter/` tree. The default always retains the 05C board.

For an optional independent check of the **loaded** cold result, run this command from the root in Bash. It takes the full 7.5 ms. This is the most useful single live check if the original board result is already available.

```bash
pdk="$PDK_ROOT/sky130A/libs.tech/ngspice/sky130.lib.spice"
python scripts/run_stage05e_receiver.py --emf-uv 6 --temp -20 --delay-ms 4 \
  --trial-filter --reuse --pdk-library "$pdk"
```

Expect the early screen to miss at about 6.29%, then a final filtered tone near **7.09 mV peak at 4.65% H2–H5**. The IF envelope near 5.04% and the filtered audio are separate measurements. To use Xschem instead, add `--trial-filter` to the `radio` array in the live experiment above. Pick one path to avoid running this twice.

The [additional isolated control](cold_level.json) is reproducible with the existing Stage 05E fixture. It changes the carrier setting of the cold bench to the measured IF carrier amplitude.

```bash
PYTHONPATH=scripts python - <<'PY'
import run_stage05e as fixture
args = fixture.arguments(["--case", "cold", "--reuse"])
args.if_mv = 3.386
fixture.run(args)
PY
```

This last example uses the pinned models. For an installed PDK add `"--pdk-library", "/path/to/sky130.lib.spice"` to the Python argument list.
