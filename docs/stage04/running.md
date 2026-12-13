# Stage 04 in the TinyTapeout analog VM

From the repository root, use the same virtual environment as Stage 03d. The new Python scripts use NumPy and Matplotlib. The branch is `stage/04-local-oscillator`.

## Quick check after a pull

If you already saw startup and recovered audio, these two checks are enough to verify the scripts and schematic on your VM. Neither starts an ngspice transient.

```bash
python scripts/run_stage04.py --check-netlist
python -m unittest discover -s tests
```

Expect `Xschem/netlist agreement checked.` and `OK`. The checker compares a fresh netlist in `build/netlist-stage04` with the working copy in `xschem/simulation`. It ignores local directories in Xschem path comments and joins SPICE `+ ` continuations on X instances before comparison. If it reports drift, inspect the printed diff before regenerating anything. A changed mixer pin, model or device parameter matters.

## First check • loaded startup

```bash
source .venv/bin/activate
pdk="$PDK_ROOT/sky130A/libs.tech/ngspice/sky130.lib.spice"
python scripts/run_stage04.py --pdk-library "$pdk" --reuse
```

This starts from 0 V with a 10 µs supply ramp. It includes the physical LO, board tank, analog pad and mixer. The mixer output sees a 10 pF test load. Expect the last line of measurements to look roughly like this.

```text
startup  LO 1455.015 kHz  error +15 Hz  tank 0.731 Vpp  oscillating=True  within_half_band=True
```

Read `oscillating` first, then `within_half_band`. The former checks sustained tank and switch activity. The latter compares frequency with the ±5 kHz engineering window. A band error can occur while the oscillator runs normally. Model versions and solver tolerances matter. The nominal run took about 11 seconds on the development host. The VM may take longer.

Results go under `build/stage04/<case>/<profile>/<hash>/`. The printed path points to `result.json`. Open `waveforms.svg` beside it to see startup and the final four clock periods. Every run has its own log, SPICE input and `time.dat`. Use `--reuse` to reanalyze a completed Python run. It can match a run that differs only in Xschem paths or instance wrapping. The saved input hash must still match the original circuit text combined with the current settings, model information and ngspice version. An interrupted transient has no completion record and will start over.

## Try the tuning control

```bash
python scripts/run_stage04.py --pdk-library "$pdk" --rf-khz 530 --reuse
python scripts/run_stage04.py --pdk-library "$pdk" --rf-khz 1800 --reuse
python scripts/run_stage04.py --pdk-library "$pdk" --rf-khz 650 --reuse
```

| RF selection | Target LO | Expected loaded startup, standard settings |
|---|---|---|
| 530 kHz | 985 kHz | About 985.005 kHz, 0.524 Vpp |
| 1800 kHz | 2255 kHz | About 2255.111 kHz, 0.953 Vpp |
| 650 kHz | 1105 kHz | About 1107.169 kHz using the interpolated LO section |

The 650 kHz example sits halfway between calibration points. Try `--cap-pf 207.1` to set the tuning section directly. This replaces the calculated value. Board stray capacitance and the pad remain separate. For a fixed RF setting, increasing capacitance lowers the LO frequency. The RF selection sets the target and the coil-loss reference. The LO frequency comes from the circuit.

For a deliberate out-of-band example, compare these two commands. The first records a failed tuning check and exits nonzero. The second changes the board capacitor.

```bash
python scripts/run_stage04.py --pdk-library "$pdk" --rf-khz 1800 --corner ss --vdd 1.71 --temp -20 --reuse
python scripts/run_stage04.py --pdk-library "$pdk" --rf-khz 1800 --corner ss --vdd 1.71 --temp -20 --cap-pf 41.39 --reuse
```

Expect roughly −9.66 kHz and +0.23 kHz error respectively. Add `--profile fine` to compare time steps and tolerances. The retuned fine run gave +0.93 kHz.

## Full receiver in Xschem

The full bench takes much longer. The saved [nominal trace](nominal.svg) and [receiver results](reception.json) are available for review.

```bash
python scripts/run_stage04.py --pdk-library "$pdk" --case three_low --prepare-only
cd xschem
xschem --rcfile xschemrc -N receiver_stage04_gui.spice receiver_stage04_tb.sch
```

The `-N` option gives the GUI its own netlist in `xschem/simulation`. This keeps Xschem from overwriting the tracked `receiver_stage04_tb.spice` with machine-specific paths or line breaks. If you used the previous command, review any local changes to the tracked file before committing.

Netlist and simulate. Open **XTANK** to inspect the coil, loss, split supply bias and capacitor. Descend through **IC1 → XCORE → XOSC** for the two inverters and feedback. The two additional inverters inside **XMIX** drive the mixer switches. The board connects the tuning network and io_a1 through the shared `pad` label.

The 980, 1000 and 1020 kHz sources are all on. Expect a tank oscillation near 1.435 MHz, a selected component near 455 kHz, other carriers near 435 and 415 kHz, and a 4 kHz audio tone around 2.91 mV peak. The audio rides on about 0.71 V DC. GUI spectra use a Hann window and display the magnitude of each transform in dB. For calibrated peak amplitudes use the Python measurements. The live oscillator can fall between FFT bins.

Return to the repository root with `cd ..` before another Python command. Preparation writes `stage04_*.inc` in `xschem/simulation` and overwrites manual edits there. Python uses [the Stage 04 settings](../../config/stage04.json), the existing Stage 03d device parameters and the selected case. The default three-station frequencies are fixed by the case. To change an audio tone for a GUI experiment, edit its `FM_*` parameter in `stage04_signals.inc` after preparation.

## Full receiver from Python

```bash
python scripts/run_stage04.py --pdk-library "$pdk" --case nominal --reuse
python scripts/run_stage04.py --pdk-library "$pdk" --case three_low --reuse
```

Each command runs a complete 2.5 ms transient. The first starts with the 1 MHz station and 1 kHz modulation. The second reproduces the GUI station selection. Use `three_wanted` and `three_high` for the other two selections. Use `--case nominal --rf-khz 1800` for the upper endpoint. The `no_rf` control leaves the oscillator active. These use a powered DC solution and a 100 µV supply change over 10 µs.

The separate `powerup` case starts the entire receiver at 0 V. Its early audio window fails while the IF coupling capacitors charge. To inspect the underlying bias ramp over 100 ms with RF and mixer clock disabled, run `python scripts/bias_stage04.py --pdk-library "$pdk"`. It saves `build/stage04/bias_quick/bias.csv`.

## Optional full reproduction

```bash
python scripts/check_stage04.py --pdk-library "$pdk" --suite startup --reuse
python scripts/plan_stage04.py
python scripts/check_stage04.py --pdk-library "$pdk" --suite receiver --reuse
```

The 69 startup cases include deliberate stress tests. The eight receiver cases start at 530 kHz RF, then 1000 and 1800 kHz. A completed 1000 kHz nominal case can be reused when the suite reaches it. The GUI and Python save results separately. The receiver suite can take hours on the VM. Allow several GB of disk space.

These commands update the published results under `docs/stage04`. At the reference settings the suites exit nonzero after writing their tables because five startup points miss the tuning window and the cold receiver misses the early audio threshold. See the [measurements and limitations](README.md). Run the planning script after the startup table is complete. Use `--netlist` only to refresh `xschem/simulation/receiver_stage04_tb.spice` after an intentional schematic change.

For the pinned upstream models, replace `--pdk-library "$pdk"` with `--raw-models _deps/sky130_fd_pr` after the existing model download step. The reported experiments use that fallback with the Stage 03 passive includes.
