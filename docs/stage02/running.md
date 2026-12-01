# Running Stage 02

Keep your existing virtual environment and dependencies. From the repository root, with your local edits saved:

```bash
git fetch origin
git switch stage/02-rf-mixer
git pull --ff-only
source .venv/bin/activate
python -m pip install -r scripts/requirements.txt
```

Published results use ngspice 44.2, Xschem 3.4.4, and the pinned upstream MOS models documented in `models/README.md`. To reproduce that model set:

```bash
python scripts/fetch_models.py
python scripts/run_stage02.py --raw-models _deps/sky130_fd_pr --case single --reuse
```

Alternatively, supply your VM's installed library with `--pdk-library "$PDK_ROOT/sky130A/libs.tech/ngspice/sky130.lib.spice"`. Installed PDK results can differ; that route was not used for the published results. Add the chosen model argument to the commands below. Without an explicit argument, a configured installed PDK takes preference. `--ngspice /path/to/ngspice` and `--xschem /path/to/xschem` override executable locations.

## Select a station

```bash
python scripts/run_stage02.py --case three --station wanted --reuse
python scripts/run_stage02.py --case three --station low --reuse
python scripts/run_stage02.py --case three --station high --reuse
```

All three RF stations remain present; only the LO setting changes. Inspect `docs/stage02/results/three_wanted/`, `three_low/`, and `three_high/`. Each includes `spectra.svg` (RF, loaded mixer output, filtered IF), `audio.svg` (recovered waveform and spectrum), CSV spectral lines, and JSON with parameters, amplitudes, bias ranges and model provenance. The waveform covers a full 2 ms; the JSON distinguishes peak amplitude from DC bias.

`config/rf_signals.json` sets RF carriers, carrier amplitudes in **peak volts**, modulation depths and audio frequencies. Change `FM_WANTED` to change that station's audio tone. `--station` computes `FLO = selected RF carrier + 455000`; the named cases apply their documented overrides. Keep frequencies on a 500 Hz grid for the current coherent 2 ms analysis. Arbitrary music or non-grid tones need a different observation/window strategy. The script rejects incompatible grids.

Other short experiments:

```bash
python scripts/run_stage02.py --case no_rf --reuse
python scripts/run_stage02.py --case lo_off --reuse
python scripts/run_stage02.py --case image --reuse
python scripts/run_stage02.py --case band_low --reuse
python scripts/run_stage02.py --case band_high --reuse
```

The image case **is expected to recover audio** because there is no antenna preselector yet. `no_rf` and `lo_off` should have negligible wanted-tone output. Numerical residuals below the reporting floor are not circuit noise: these transient simulations do not include transient noise.

## Explore the real schematic in Xschem

```bash
python scripts/run_stage02.py --case three --station wanted --prepare-only
cd xschem
xschem --rcfile xschemrc receiver_rf_tb.sch
```

Prepare creates `rf_params.inc`, `rf_signals.inc`, `rf_models.inc`, and `rf_control.inc` in `xschem/simulation/`. The Stage 01 includes are separate. Then netlist and simulate in Xschem. The control commands request an audio waveform, RF spectrum, mixer/IF spectra normalized to their own 455 kHz carrier, and audio spectrum. Graphs appear after the transient/FFT finishes; a headless ngspice installation can instead use the Python SVGs. The GUI writes `receiver_rf.raw`, `receiver_rf_time.dat` and `receiver_rf_fft.dat` locally.

Descend IC1 → XCORE → XMIX for the mixer or XIF for the existing IF/detector. The small LO buffers are transistor subcircuits too. The pulse-source value is hidden in the top drawing to keep the wiring readable; edit its properties to inspect the full expression. The chip drawing's pin positions are for readability, not a package footprint.

After a manual schematic edit, regenerate the Python runner's netlist from the root:

```bash
python scripts/netlist_stage02.py
python scripts/run_stage02.py --case three
```

`--netlist` on the runner does the same first. `--check-netlist` or `python scripts/netlist_stage02.py --check` detects schematic/netlist drift. The default runner uses the checked-in netlist and does not automatically overwrite it. Do not run `build_stage02_schematics.py` after manually editing the drawings unless you intend to recreate them; it is an authoring aid, not part of normal simulation.

## Runtime and validation

The quick profile uses a 20 ns maximum timestep, 0.5 ms settling and 2 ms analysis. Reference uses 5 ns maximum and 1 ms settling; fine uses 2.5 ns and 1 ms settling. The later-window check uses quick resolution with 2.5 ms settling. `fine` also tightens `reltol` to 1e-5, `vntol` to 1e-8, `abstol` to 1e-14 and `chgtol` to 1e-16; `precision` uses those same tolerances with the quick timing. Tightening timestep alone produced a misleading distortion estimate during development, so both timestep and solver tolerance are checked. See `results/solver_investigation.json`.

The 131072-point uniform FFT grid is interpolation after the adaptive transistor simulation, not an ideal behavioral shortcut. Independent integration of the adaptive waveform checks the mixer/IF amplitudes; an audio tone fit checks recovered audio.

LO edges force extra simulator steps, so the Stage 01 speedup does not carry over unchanged. The report lists measured times on the execution host; your VirtualBox VM may take longer. Start with one quick case. You do not need to run every validation suite routinely. Saved plots are already available for inspection.

`--reuse` skips only a completed run with matching netlist, includes, simulator version and model identity. Raw traces are cached under ignored `build/stage02/`. Installed-library identity hashes only the top-level library file; omit `--reuse` after changing included model files. The pinned upstream checkout must be clean. Analysis and plots still regenerate on a cache hit.

There is no default five-minute timeout. Progress prints every 30 seconds with the latest simulated time; `--timeout-seconds 1800` is an optional deadline. Ctrl+C stops the simulator and keeps its log. The default analysis uses one BLAS thread to avoid expensive threading overhead in small fits.

For deliberate validation, rather than routine tinkering:

```bash
python scripts/check_stage02.py --group core --reuse
python scripts/check_stage02.py --group numerical --reuse
python scripts/check_stage02.py --group screens --reuse
python scripts/check_stage02.py --group limit --reuse
python scripts/verify_stage02_gui.py --reuse
python -m unittest discover -s tests -v
python scripts/netlist_stage02.py --check
python scripts/summarize_stage02.py
python scripts/export_stage02.py
```

`screens` is exploratory: it records excessive distortion rather than certifying that every corner passes a receiver specification. Revalidate timesteps, settling and spectrum extraction after major circuit or stimulus changes. The final autonomous oscillator will need its own startup and longer-duration checks.
