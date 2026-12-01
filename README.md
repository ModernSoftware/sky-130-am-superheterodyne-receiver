# SKY130 AM superheterodyne receiver

An open-source TinyTapeout receiver project with MOS active circuits on chip and tuned passive components off chip. We are building and verifying it in stages.

**Stage 03 follow-up is on `stage/03-gain-bias`: [detector and capacitor-area rework](docs/stage03/rework/README.md).** The preferred candidate retains linear IF isolation, changes the detector carrier drive and reduces internal capacitance from 71 pF to 53 pF. Open `xschem/receiver_stage03c_tb.sch` after preparing its separate includes. Initial nominal, low/high-supply and slow/cold distortion screens pass, but **the combined slow/cold/low-supply corner still fails**. The completed [validation](docs/stage03/rework/validation.md) records that failure and numerical limits; **PR #3 remains a draft**. The earlier Stage 03 experiment is preserved in `receiver_stage03_tb.sch`.

**Stage 02 adds a SKY130 MOS mixer driven by a controlled test LO to the existing three-transformer 455 kHz IF filter, MOS detector and high-impedance audio output.** Changing the LO selects a station and recovers its audio tone. The actual tracking oscillator and antenna front end are still future work. Gain and bias limitations remain open: this is a transistor-level feasibility experiment, not a tapeout-ready design.

![Wired external board and TinyTapeout chip](docs/stage02/schematics/receiver_board.svg)

Open [`xschem/receiver_rf_tb.sch`](xschem/receiver_rf_tb.sch). Descend into **IC1** to see all six analog path RC models, then **XCORE → XMIX** for the mixer or **XIF** for the unchanged IF/detector. Descend into the transformer cans to see their coupled winding models. Connections are drawn as wires; labels mostly identify power and measurement nodes. Stage 01 remains available in `xschem/receiver_tb.sch` and its retained branch.

- [Stage 02 overview and measured results](docs/stage02/README.md)
- [Run Stage 02 in the TinyTapeout VM](docs/stage02/running.md)
- [Mixer circuit, pin budget, and remaining limitations](docs/stage02/design.md)
- [Preserved Stage 01 results](docs/stage01-results.md), [running guide](docs/running.md), and [design](docs/stage01-design.md)
- [Next stages and branch history](docs/roadmap.md)
- [Model provenance](models/README.md) and [origin of the filter](reference/README.md)

The Stage 02 default recovers a 1 kHz tone from a 1 MHz RF carrier using a 1.455 MHz LO. Its three-station experiment uses 980/1000/1020 kHz RF carriers with **2.5/1/3.5 kHz audio tones**. `--station low`, `wanted`, or `high` changes the LO and selects the corresponding tone. The prior IF-only and legacy experiments remain in `run_stage01.py`.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r scripts/requirements.txt
python scripts/fetch_models.py
python scripts/run_stage02.py --raw-models _deps/sky130_fd_pr --case three --station wanted --reuse
```

This requires ngspice on PATH. Use `--pdk-library` for your installed SKY130A library instead of the pinned MOS-only fallback; see the running guide. Published plots and measurements are in `docs/stage02/results/` and the preserved Stage 01 `docs/results/`, so you do not need to rerun simulations to review them.

The audio output carries a DC bias and is intended for a **high-impedance amplifier input**, not an 8 Ω speaker. There is no AGC yet. Stages 01/02 use ideal on-chip R/C. Stage 03 instantiates PDK devices; area, variation, segmented layout, extracted parasitics and shuttle compatibility still require signoff.

Current development branch: `stage/03-gain-bias`. PR #2 merged Stage 02; PR #1 merged Stage 01; its branch `stage/01-if-envelope-detector` is retained. Keep stage branches after merging. The original filter repository is unchanged. Stage 03 is the gain/bias and PDK-passive hardening experiment before the actual oscillator and final receiver integration.
