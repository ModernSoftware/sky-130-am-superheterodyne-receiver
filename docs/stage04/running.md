# Stage 04 in the TinyTapeout analog VM

From the repository root, use the same virtual environment as Stage 03d. The new Python scripts use NumPy and Matplotlib. The branch is `stage/04-local-oscillator`.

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

Results go under `build/stage04/<case>/<profile>/<hash>/`. The printed path points to `result.json`. Open `waveforms.svg` beside it to see startup and the final four clock periods. Every run has its own log, SPICE input and `time.dat`. The hash covers the circuit, settings, model information and ngspice version. Use `--reuse` to reanalyze a completed run.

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
xschem --rcfile xschemrc receiver_stage04_tb.sch
```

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

## Reproduction and maintenance

```bash
python -m unittest discover -s tests
python scripts/run_stage04.py --check-netlist
python scripts/check_stage04.py --pdk-library "$pdk" --suite startup --reuse
python scripts/plan_stage04.py
python scripts/check_stage04.py --pdk-library "$pdk" --suite receiver --reuse
```

The suites include the deliberately stressed and early startup cases. They save the complete tables under `docs/stage04` before exiting nonzero for out-of-window results. The receiver suite can take hours on the VM. Plan for several GB of scratch space for the two suites. The planning script reads the startup table. Use `--netlist` after editing schematics to refresh the committed netlist. The Stage 04 destination is `xschem/simulation/receiver_stage04_tb.spice`.

For the pinned upstream models, replace `--pdk-library "$pdk"` with `--raw-models _deps/sky130_fd_pr` after the existing model download step. The reported experiments use that fallback with the Stage 03 passive includes.
