# Run the detector rework

Use your existing Python venv and `pip install -r scripts/requirements.txt`. Xschem and ngspice must be on PATH. Use either your installed `--pdk-library /path/to/sky130.lib.spice` or fetch the pinned fallback with `python scripts/fetch_models.py` and use `--raw-models _deps/sky130_fd_pr`. Do not pass both.

## Open the distinct circuit

For the candidate retaining linear IF isolation:

```bash
python scripts/run_stage03c.py --raw-models _deps/sky130_fd_pr --prepare-only
cd xschem
xschem --rcfile xschemrc receiver_stage03c_tb.sch
```

Netlist, then simulate in Xschem. Descend through IC1 to see the PDK-backed silicon devices and all six analog path RC models. `stage03c_signals.inc` controls RF stations/LO; `stage03c_params.inc` controls circuit parameters. Preparing again rewrites those generated includes from JSON, so use Python `--param` / `--signal` overrides or preserve your edits separately. Stage 01, Stage 02, Stage 03 and Stage 03b includes are separate.

For the direct-path comparison use `run_stage03b.py` and `receiver_stage03b_tb.sch` instead. Earlier `receiver_stage03_tb.sch` is the historical experiment, not the new candidate.

## Python experiments

```bash
python scripts/run_stage03c.py --raw-models _deps/sky130_fd_pr --case single --reuse
python scripts/run_stage03c.py --raw-models _deps/sky130_fd_pr --case three --station wanted --reuse
python scripts/run_stage03c.py --raw-models _deps/sky130_fd_pr --case three --station low --signal FM_LOW=4000 --reuse
python scripts/run_stage03c.py --raw-models _deps/sky130_fd_pr --case three --station high --reuse
python scripts/check_stage03c.py --raw-models _deps/sky130_fd_pr --only nominal low_supply high_supply ss_cold --workers 1 --reuse
```

Results and SVG plots are under `docs/stage03/rework/isolated_receiver/`; raw temporary data and live `ngspice.log` are under `build/stage03c/`. The direct-path version uses `receiver/` and `build/stage03b/`. Published plots can be viewed without rerunning the matrix.

Quick runs use a 20 ns maximum timestep, 0.5 ms settling and a 2 ms observation. Precision keeps those times and tightens tolerances. Reference uses 5 ns and 1 ms settling. All use adaptive simulator timesteps. `--reuse` reuses matching completed simulations; interrupted or changed cases run again. There is no default 300 s kill timer. Use one worker on a constrained VM; concurrent runs do not make a single simulation intrinsically faster.

## Short detector-only diagnosis

```bash
python scripts/detector_stage03.py --raw-models _deps/sky130_fd_pr --variant current --amplitude .006 --name baseline_6m
python scripts/detector_stage03.py --raw-models _deps/sky130_fd_pr --variant ideal_carrier --amplitude .006 --name ideal_6m
python scripts/detector_stage03.py --raw-models _deps/sky130_fd_pr --variant supply_phase --amplitude .006 --name physical_6m
python scripts/detector_stage03.py --raw-models _deps/sky130_fd_pr --variant envelope --amplitude .025 --name envelope_25m
```

Defaults: 455 kHz IF, 1 kHz audio, 50% modulation, 10 kΩ source resistance, 0.3 ms settling and 1 ms observation. `--amplitude` is the IF carrier peak, not RF antenna amplitude. `--rsource`, `--vdd`, `--temp`, `--corner`, `--modulation` and `--strict` expose relevant assumptions. The matched DC-bias replica and all ideal sources are test fixtures outside silicon. These short tests diagnose a mechanism; full receiver tests qualify the implemented candidate.

## Negative controls and numerical settings

The ordinary no-RF run exceeded the 1 µV/bin screen, while the completed strict no-RF and LO-off runs passed. Use `--profile precision` when interpreting small residuals or negative controls; a default-tolerance residual must not be described as receiver noise or a received station. For example:

```bash
python scripts/run_stage03c.py --raw-models _deps/sky130_fd_pr --case no_rf --profile precision --reuse
python scripts/run_stage03c.py --raw-models _deps/sky130_fd_pr --case lo_off --profile precision --reuse
```

These stricter transistor/passive simulations remain expensive. The optional Gear speed trial was stopped without a completed result after it did not show a speed advantage; no faster method is recommended on that evidence. See [the attempt record](solver_attempts.json). Published spectra and cached completed runs avoid unnecessary repetition; focused IF and DC-bias benches are the faster way to investigate a local circuit change.

The Python `--only` checker reports failures as failures, including the combined slow/cold/low-supply case. An exit status indicating failed screens is expected for that recorded limitation; it is not a missing dependency or simulator timeout.
