# SKY130 AM superheterodyne receiver

An open-source TinyTapeout receiver project with a MOS receiver on chip and tuned passive components off chip. We are building and verifying it in stages.

**Stage 05F freezes the schematic for hardware planning.** The [six-pin receiver](docs/stage05f/README.md) retains the 05E chip and the original three Australian IF transformers. Two external audio capacitors bring the settled −20 °C result from 5.28% to 4.65% H2–H5. Strong neighbors 9 kHz away remain a limitation. Use `python scripts/review_stage05f.py` to inspect [the full results](docs/stage05f/results.csv) without a new simulation.

![Final strong-station distortion and 9 kHz interference](docs/stage05f/comparison.svg)

**Stage 05E integrated the revised AGC.** [Explore the six-pin radio](xschem/receiver_stage05e_tb.sch), [compare the full receiver measurements](docs/stage05e/receiver/README.md) or [listen to the saved runs](docs/stage05e/receiver/running.md). The review runs without a new simulation. In the strong, cold receiver test, [two external capacitor changes](docs/stage05e/receiver/README.md#a-two-capacitor-board-experiment) reduce settled audio H2–H5 from 5.28% to 4.65%. Strong neighbors at 9 kHz remain a limitation.

![Strong station from the loaded IF through to filtered audio](docs/stage05e/receiver/strong.svg)

**Stage 05E checks AGC bias, distortion and noise on a short IF bench.** [Review the measured margins](docs/stage05e/README.md) or [try the cold test in Xschem](docs/stage05e/running.md). The extended 05D full receiver run passes the strong-station audio screen at 3.82% H2–H5 over 5.5–7.5 ms.

![Receiver settling and AGC bench comparisons](docs/stage05e/comparison.svg)

**Stage 05D adds automatic gain control inside the six-pin chip.** [Watch the 455 kHz IF respond to a 20 dB step](docs/stage05d/README.md) or [try the short Xschem bench](docs/stage05d/running.md). The 05C board network stays in place. The [new radio](xschem/receiver_stage05d_tb.sch) has a transistor-level feedback loop before the product detector.

![AGC attack and recovery in the short IF bench](docs/stage05d/step.svg)

**Stage 05C retunes the three IF transformers and compensates the audio response.** The six-pin chip and board wiring stay unchanged. [Compare both measurement windows](docs/stage05c/README.md) or [listen to the saved results and try the short VM checks](docs/stage05c/running.md). Stage 05C uses the same [Xschem board](xschem/receiver_stage05b_tb.sch) as 05B, with its own [component values](config/stage05c.json).

![Equal-strength interference before and after retuning](docs/stage05c/margins.svg)

**Stage 05B tests a fourth-order audio filter on the board.** The six-pin receiver stays intact. [Explore the filter in Xschem](docs/stage05b/running.md) using a short replay of measured pad signals, or run the complete receiver. [Compare the measured pad with the filtered output](docs/stage05b/README.md) for neighbors at ±9 and ±10 kHz.

**Stage 05 connects a tuned ferrite antenna to the six-pin receiver.** The RF capacitor and the external LO tank follow one dial from 530 to 1800 kHz. Open the [short VM guide](docs/stage05/running.md), [circuit and measurements](docs/stage05/README.md) or [editable Xschem board](xschem/receiver_stage05_tb.sch). To explore without a simulator, open [dial.html](docs/stage05/dial.html) locally in a browser.

![Antenna image rejection and manual gain control](docs/stage05/antenna.svg)

The [three-station trace](docs/stage05/three_low.svg) recovers 4 kHz audio from a 980 kHz carrier. The [adjacent-channel trace](docs/stage05/adjacent.svg) shows why the full audio spectrum matters. Six of nine powered runs pass the Stage 05 screen. The two interference limits and DX overload are recorded in the [results table](docs/stage05/receiver.csv).

**Stage 04 adds a one-pin LC local oscillator.** The SKY130 oscillator inside IC1 drives the existing mixer. The external tuning network uses io_a1. Start with the [oscillator results](docs/stage04/README.md) and the [short VM startup test](docs/stage04/running.md). The editable receiver is [receiver_stage04_tb.sch](xschem/receiver_stage04_tb.sch).

![Stage 04 tank startup and mixer clocks](docs/stage04/startup.svg)

**The Stage 03d baseline is on `stage/03-gain-bias`: [current-biased IF stages and startup correction](docs/stage03/bias/README.md).** It retains the three external transformer cans, six analog paths and 53 pF internal capacitance. The selected board uses a 100 pF return coupling capacitor (`CLINKVAL`); the other two external DC-blocking capacitors remain 100 nF. Open `xschem/receiver_stage03d_tb.sch` after [preparing its includes](docs/stage03/bias/running.md). See the [validation decision](docs/stage03/bias/validation.md) for completed results and open integration checks. PR #3 merged after the VM RF-off control passed. The earlier [Stage 03c rework](docs/stage03/rework/README.md) and all prior experiments are retained.

**Stage 02 adds a SKY130 MOS mixer driven by a controlled test LO to the existing three-transformer 455 kHz IF filter, MOS detector and high-impedance audio output.** Changing the LO selects a station and recovers its audio tone. This earlier experiment uses a prescribed clock and an RF source. Gain and bias limitations remain open: this is a transistor-level feasibility experiment, not a tapeout-ready design.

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

The audio output carries a DC bias and is intended for a **high-impedance amplifier input**, not an 8 Ω speaker. Through Stage 05C the receiver has fixed IF gain. Stage 05D introduces experimental IF gain control. Stages 01/02 use ideal on-chip R/C. Stage 03 instantiates PDK devices; area, variation, segmented layout, extracted parasitics and shuttle compatibility still require signoff.

Stage 05B merged into Stage 05 through PR #6. PR #5 brought both into `main`. PR #7 merged Stage 05C into `main`. PR #10 merged the 05E receiver into the AGC branch, #9 merged it into 05D and #8 brought the stack into `main`. Keep the stage branches after merging.
