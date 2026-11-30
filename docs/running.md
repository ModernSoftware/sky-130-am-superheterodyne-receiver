# Running and exploring Stage 01

## Tools and model setup

Use Python 3.10+, ngspice and Xschem. Published runs used ngspice 44.2 and Xschem 3.4.4. A Python virtual environment is a good way to keep plotting dependencies separate from the TinyTapeout VM.

```bash
git clone https://github.com/ModernSoftware/sky-130-am-superheterodyne-receiver.git
cd sky-130-am-superheterodyne-receiver
git switch stage/01-if-envelope-detector
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r scripts/requirements.txt
```

Choose one model route:

```bash
# Reproduce the published MOS-only model revision:
python scripts/fetch_models.py
python scripts/run_stage01.py --raw-models _deps/sky130_fd_pr --case single --reuse

# Or use your VM's complete installed PDK (adjust this path):
python scripts/run_stage01.py --pdk-library "$PDK_ROOT/sky130A/libs.tech/ngspice/sky130.lib.spice" --case single --reuse
```

If `PDK_ROOT` is set, the scripts prefer that installed library unless `--raw-models` is explicit. To reproduce the checked-in results exactly, use the pinned raw-model route. Installed libraries are supported but their output may differ; the installed-library route was not used for the published results.

## Start with the saved plots

Read `docs/stage01-results.md` and open `docs/results/three/if_spectrum.svg` and `audio.svg` in a browser. The plots are already computed. JSON files contain parameters, stimuli, model provenance, timings and measured amplitudes. CSV files contain selected spectral lines and audio spectra. Raw simulator traces remain in ignored `build/` locally because they are large.

## Small, useful experiments

```bash
# Fast linear IF response, including the detector's loading:
python scripts/run_stage01.py --ac-only --reuse

# Recover one 1 kHz audio tone:
python scripts/run_stage01.py --case single --reuse

# Distinguish three stations by their recovered audio tones:
python scripts/run_stage01.py --case three --reuse

# Prior experiment: 435/455/475 kHz, modulated at 10/5/10 kHz:
python scripts/run_stage01.py --case legacy --reuse

# Harder cases: carriers 10 kHz away, or outer carriers 20 dB stronger:
python scripts/run_stage01.py --case adjacent --reuse
python scripts/run_stage01.py --case blocker --reuse
```

Add your chosen model argument to these commands if required. Use `--ngspice /path/to/ngspice` if it is not on PATH. `config/stage01.json` contains component values; `config/signals.json` contains carrier amplitudes (peak volts), modulation depths and frequencies. The named cases apply their documented overrides. The committed SPICE is generated from the actual editable schematic, not a separate hand-written equivalent.

`--reuse` skips ngspice only when the netlist, includes, model identity, simulator version and requested control commands match a completed local run. Analysis and plots are regenerated. Installed-library provenance hashes the top-level file only: if an included model file changes, omit `--reuse` or clear `build/stage01/`. Pinned raw models must have a clean checkout.

## Open it in Xschem

From the repository root:

```bash
python scripts/run_stage01.py --case three --prepare-only
cd xschem
xschem --rcfile xschemrc receiver_tb.sch
```

The preparation command creates the model, parameter, stimulus and control includes in `xschem/simulation/`. It does not simulate. In Xschem, netlist the top-level drawing and then simulate. After the transient completes, the control section requests audio, IF-spectrum and audio-spectrum plots. In a VM without a graphical ngspice display, use the Python-generated SVGs instead. The GUI also writes `receiver_stage01.raw`, `receiver_stage01_time.dat` and `receiver_stage01_fft.dat` in the simulation directory.

Select IC1 and use Xschem's **Descend** command to see the wrapper. Descend into XCORE for the silicon and into XDET for the MOS detector. The same works for the transformer cans. The receiver symbol's bottom pins are arranged for readability, not as a package footprint. White-background exports are provided; you can continue using your preferred Xschem theme.

After editing a schematic, regenerate the runner's checked-in netlist:

```bash
cd ..  # if still in xschem/
python scripts/netlist_receiver.py
python scripts/run_stage01.py --case three
```

Or use `run_stage01.py --netlist ...`. The runner otherwise uses the checked-in netlist, so editing a drawing alone will not change Python results. `python scripts/netlist_receiver.py --check` detects this drift. `scripts/build_schematics.py` is an authoring aid that **overwrites drawings**; it is never called by the normal simulation workflow. Do not run it after manually editing drawings unless you intend to recreate them.

## Why the default is quicker

The `quick` profile limits the transient timestep to 20 ns, allows 0.5 ms settling, and analyzes the next 2 ms. `reference` uses 5 ns and 1 ms settling. `fine` uses 2.5 ns and 1 ms settling. A separate `settled` check uses the quick timestep with 2.5 ms settling, comparing complete 2 ms windows. These are the same transistor circuits and stimulus equations, not an ideal envelope shortcut. A larger maximum timestep and shorter validated observation setup reduce the number of device evaluations.

All supplied modulation frequencies and IF carriers are on a 500 Hz grid, making the 2 ms spectrum coherent. Arbitrary music, non-grid tones or closely spaced audio tones require a longer window and/or a suitable window function; this script rejects incompatible tone grids rather than reporting a misleading FFT. The 65536-point uniform grid is for plotting/FFT after ngspice; it does not replace the adaptive transistor simulation. Least-squares amplitudes on actual timestamps cross-check the FFT.

```bash
# A finer run of one case:
python scripts/run_stage01.py --case three --profile reference --reuse

# Deliberately slower: validate four cases at three resolutions plus a later settling window:
python scripts/run_stage01.py --validate --reuse

# Extra exploratory corners, amplitudes, Q, loading and audio-frequency sweep:
python scripts/run_stage01.py --screens --reuse

# Confirm the high-supply overload with the finer reference timestep:
python scripts/run_stage01.py --confirm-limit --reuse
```

The report gives measured timing and numerical differences. VM timings depend on the machine; there is no promise of the same seconds on another computer. There is no default 300-second timeout. Progress is printed every 30 seconds; `--timeout-seconds 1800` imposes an optional deadline. Ctrl+C stops the running simulator and retains its log.

The quick settings are validated for these specific experiments. Recheck them after major circuit, stimulus or parameter changes. Longer startup, narrow beat frequencies, oscillator startup and final RF-to-audio verification will require fresh validation.

## Rebuild reports and check the hierarchy

```bash
python -m unittest discover -s tests -v
python scripts/netlist_receiver.py --check
python scripts/summarize_results.py
python scripts/export_schematics.py
```

The report script requires the completed validation, screen and named case results. `export_schematics.py` requires Xschem; it does not alter the circuits. Run `python scripts/verify_gui_fft.py --reuse` (with your model argument if needed) to check native ngspice FFT output without requiring a display.
