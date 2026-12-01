# Run Stage 03

Read [validation status](validation.md) before interpreting results: low-supply/slow-cold distortion fails the chosen screen, and no-input behavior remains unresolved. It has not been established that all residuals are numerical.

Open **`xschem/receiver_stage03_tb.sch`** for this experiment. The older `receiver_rf_tb.sch` is Stage 02 and intentionally retains its original detector. Each stage has separate generated GUI includes.

## Setup and a first run

From the repository root in the TinyTapeout VM:

```bash
source .venv/bin/activate
python -m pip install -r scripts/requirements.txt
python scripts/fetch_models.py
python scripts/run_stage03.py --raw-models _deps/sky130_fd_pr --case three --station wanted --reuse
cd xschem
xschem --rcfile xschemrc receiver_stage03_tb.sch
```

Use **Netlist**, then **Simulate** in Xschem. The default GUI control opens the audio waveform, RF spectrum, mixer/IF spectra and audio spectrum. These plots use the same transistor hierarchy as the Python runner. If you prefer your installed PDK, replace `--raw-models ...` with `--pdk-library "$PDK_ROOT/sky130A/libs.tech/ngspice/sky130.lib.spice"`. The pinned upstream option is the one used for published results; an installed PDK can have different model preparation/corner definitions and needs its own regression.

For GUI use without an additional Python transient:

```bash
python scripts/run_stage03.py --raw-models _deps/sky130_fd_pr --case three --station low --prepare-only
```

Then edit **`xschem/simulation/stage03_signals.inc`**:

- `FLO=1435000` selects 980 kHz; its tone is `FM_LOW` (default 2500 Hz).
- `FLO=1455000` selects 1000 kHz; its tone is `FM_WANTED` (default 1000 Hz).
- `FLO=1475000` selects 1020 kHz; its tone is `FM_HIGH` (default 3500 Hz).
- `A_LOW`, `A_WANTED`, `A_HIGH` are RF carrier peak amplitudes, normally `3e-5` V for the three-station experiment. Zero disables a station.

You can set `FM_LOW=4000` to reproduce the recent four-cycles-per-ms test. Run Netlist/Simulate again. Editing an include does not change the current plot until a new simulation completes. Python preparation regenerates the includes from JSON/CLI arguments, so it overwrites manual include edits. Keep permanent defaults in the Stage 03 JSON or pass overrides:

```bash
python scripts/run_stage03.py --raw-models _deps/sky130_fd_pr --case three --station low --signal FM_LOW=4000 --name three_low_4k --reuse
python scripts/run_stage03.py --raw-models _deps/sky130_fd_pr --param AUDIOLOAD=10000 --name load_10k --reuse
```

The Python script verifies a coherent 2 ms FFT window. Use RF, LO and audio frequencies on a 500 Hz grid for these quantitative spectra. The circuit itself is not limited to those frequencies; that grid is an FFT-test requirement. Plot amplitudes are peak volts, not peak-to-peak volts. Audio sits on a DC bias; the Python audio plot removes DC for readability.

## Short checks and longer checks

```bash
python -m unittest discover -s tests -v
python scripts/netlist_stage03.py --check
python scripts/check_audio_stage03.py --raw-models _deps/sky130_fd_pr
python scripts/area_stage03.py
python scripts/check_stage03.py --raw-models _deps/sky130_fd_pr --group core --reuse
python scripts/check_stage03.py --raw-models _deps/sky130_fd_pr --group screens --only vdd_high --reuse
python scripts/check_stage03.py --raw-models _deps/sky130_fd_pr --group numerical --only single_wanted --reuse
```

Only the requested measurement vectors are saved in ngspice, reducing memory consumption compared with saving every internal PDK node. The buffer-only check is much faster than full RF-to-audio runs. Full transient simulations now contain physical resistor parasitics and MIM series resistance. Do not assume the previous ideal-passive runtime. The runner prints elapsed time and simulated time when ngspice reports it. It has no default timeout; `--timeout-seconds 900` sets an optional limit. A timeout is not itself evidence of a convergence failure.

`--reuse` reuses only a completed result whose netlist, includes, model revision and simulator version match. It does not reuse an incomplete simulation. A build with KLU is detected and used automatically; older ngspice builds use their available default solver. Results still need the numerical comparisons on the machine/model configuration used for design decisions.

Published plots and JSON measurements live in `docs/stage03/results/`; large raw traces remain in ignored `build/stage03/`. You do not need to rerun the full matrix to inspect a waveform or read the results. Simulation does not rerun the schematic authoring scripts or overwrite earlier-stage circuits.

## Numerical diagnostic controls

Use separate result names to preserve failed and comparison runs:

```bash
python scripts/run_stage03.py --raw-models _deps/sky130_fd_pr --case no_rf --profile precision --name no_rf_precision
python scripts/run_stage03.py --raw-models _deps/sky130_fd_pr --case lo_off --profile precision --name lo_off_precision
python scripts/run_stage03.py --raw-models _deps/sky130_fd_pr --case single --profile precision --name nominal_precision
python scripts/run_stage03.py --raw-models _deps/sky130_fd_pr --case no_rf --solver sparse --name no_rf_sparse
python scripts/run_stage03.py --raw-models _deps/sky130_fd_pr --case no_rf --profile gear --name no_rf_wanted
python scripts/summarize_stage03.py
```

`precision` tightens voltage/current/charge tolerances without changing the circuit. It can take substantially longer. `gear` changes the integration method and is a diagnostic, not a license to ignore disagreement. Each profile has its own plot directory. Functional screens are recorded separately from FFT/fit consistency.

Carrier-restoration variants have a separate [diagnostic runner and documented commands](diagnostics/README.md#carrier-restoration-probes). They do not change the checked-in Xschem implementation and have not passed its full acceptance matrix.
