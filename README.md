# SKY130 AM superheterodyne receiver

An open-source TinyTapeout receiver project with MOS active circuits on chip and tuned passive components off chip. We are building and verifying it in stages.

**Stage 01 implements the three-transformer 455 kHz IF filter, additional IF gain, a MOS envelope detector, and a high-impedance audio output.** Nominal tone recovery works, but corner and strong-input tests expose excessive-gain distortion that needs correction before integration. The RF mixer and tracking local oscillator are not implemented yet. This is a transistor-level feasibility experiment, not a tapeout-ready design.

![Wired external board and TinyTapeout chip](docs/schematics/receiver_board.svg)

Open [`xschem/receiver_tb.sch`](xschem/receiver_tb.sch). Descend into **IC1** to see all six analog path RC models, then **XCORE** for the intended silicon. Descend into the transformer cans to see their coupled winding models. Connections are drawn as wires; labels mostly identify power and measurement nodes.

- [Measured results and limitations](docs/stage01-results.md)
- [Run the experiments in the TinyTapeout VM](docs/running.md)
- [Circuit explanation, pin budget, and silicon boundary](docs/stage01-design.md)
- [Next stages and branch history](docs/roadmap.md)
- [Model provenance](models/README.md) and [origin of the filter](reference/README.md)

The default experiment recovers a 1 kHz tone from a 455 kHz carrier. The three-station experiment uses 435/455/475 kHz carriers with **2.5/1/3.5 kHz modulation tones**, so you can identify which station reaches the audio output. A separate `legacy` case preserves the previous 10/5/10 kHz modulation experiment.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r scripts/requirements.txt
python scripts/fetch_models.py
python scripts/run_stage01.py --case three --reuse
```

This requires ngspice on PATH. Use `--pdk-library` for your installed SKY130A library instead of the pinned MOS-only fallback; see the running guide. Published plots and measurements are already in `docs/results/`, so you do not need to rerun long simulations to review them.

The audio output carries a DC bias and is intended for a **high-impedance amplifier input**, not an 8 Ω speaker. There is no AGC yet. Ideal on-chip R/C values must still be converted to PDK devices and checked for area, variation, layout parasitics and shuttle compatibility.

Development branch: `stage/01-if-envelope-detector`. Keep stage branches after merging. The original filter repository is unchanged.
