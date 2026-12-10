# Stage 03d in the TinyTapeout analog VM

Run Python commands from the **repository root** with the existing virtual environment active. No new Python dependency is required.

## Prepare a single-station GUI run

```bash
python scripts/run_stage03d.py --prepare-only \
  --pdk-library "$PDK_ROOT/sky130A/libs.tech/ngspice/sky130.lib.spice"
cd xschem
xschem --rcfile xschemrc receiver_stage03d_tb.sch
```

`--rcfile` takes the Tcl configuration file `xschemrc`. The `.sch` file is the next argument. Passing a schematic directly to `--rcfile` produces the `invalid command name "v"` error you observed.

Netlist and Simulate from Xschem. The default is **only the wanted 1 MHz station**, modulated at **1 kHz**, with LO=1.455 MHz. The low/high amplitudes are zero. That clean spectrum does not measure rejection of other stations.

## Three active stations, tune the low station

Return to the repository root (`cd ..` if currently in `xschem`) and prepare:

```bash
python scripts/run_stage03d.py --prepare-only \
  --pdk-library "$PDK_ROOT/sky130A/libs.tech/ngspice/sky130.lib.spice" \
  --case three --station low --signal FM_LOW=4000 --profile precision
cd xschem
xschem --rcfile xschemrc receiver_stage03d_tb.sch
```

All three RF carriers are enabled at 30 µV peak: 980, 1000 and 1020 kHz. LO=1435 kHz places the selected 980 kHz carrier at 455 kHz; the other two become 435 and 415 kHz. The recovered selected tone should be 4 kHz. The other tones remain 1 and 3.5 kHz. The labels `low/wanted/high` name RF stations; their audio-tone frequencies do not need to be in that order.

The generated file to inspect/edit is `xschem/simulation/stage03d_signals.inc`. Preparation regenerates it, so later Python preparation overwrites manual edits there. Python results are based on `config/rf_signals.json` plus CLI overrides, not manual GUI-include changes. Stage 03c and 03d each have separate includes and outputs.

For Python plots and measurements, use the same command **without `--prepare-only`** and optionally add `--reuse`. A cached run is reused only if the circuit, settings, model identity and simulator match. `--reuse` does not skip a new experiment. A successful completed ngspice run followed by tiny FFT/fit differences is an analysis-consistency check, not a receiver pass by itself.

## Interpreting the plots

- GUI `mixer_dbc` and `if_dbc` each use their **own 455 kHz carrier** as 0 dB. Compare their relative spectral shapes; their vertical separation is not absolute insertion loss.
- Committed Python spectra use dB relative to **1 µV peak**, retaining absolute scale.
- With several stations, the printed harmonic-bin ratio is not necessarily pure distortion: an unwanted station/intermodulation product can share a harmonic bin. The receiver screen compares the selected audio tone with the other station-tone bins separately.
- The three-station example uses 20 kHz carrier spacing. It does not qualify 9/10 kHz adjacent-channel rejection or arbitrarily strong blockers.

## Faster development checks

```bash
python scripts/probe_stage03d.py --pdk-library "$PDK_ROOT/sky130A/libs.tech/ngspice/sky130.lib.spice" --full-grid --reuse
python scripts/loop_stage03d.py --pdk-library "$PDK_ROOT/sky130A/libs.tech/ngspice/sky130.lib.spice" --reuse
python scripts/probe_stage03d.py --pdk-library "$PDK_ROOT/sky130A/libs.tech/ngspice/sky130.lib.spice" --mode startup --reuse
```

The DC/AC checks avoid simulating millions of RF switching timesteps. Startup has a longer simulated time but no driven RF/LO. Read their stated limitations before using them instead of a full receiver run.

Full regression cases can be selected instead of rerunning the whole set:

```bash
python scripts/check_stage03d.py --pdk-library "$PDK_ROOT/sky130A/libs.tech/ngspice/sky130.lib.spice" --only nominal ss_low_cold three_low_4k --reuse
```

Default worker count is one, suitable for the VM. Strict RF runs can still take many minutes; no universal runtime reduction is claimed. Existing completed result plots can be reviewed without running SPICE again. `--timeout-seconds 0` (the default for the individual runner) imposes no wall-clock deadline.
