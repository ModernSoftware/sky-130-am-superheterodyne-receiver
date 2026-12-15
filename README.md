# SKY130 AM superheterodyne receiver

An open-source medium-wave radio designed for six TinyTapeout analog connections. The project started with a question about a 455 kHz filter. Could three real-world IF transformers and a small CMOS circuit select one station, recover its audio and keep the signal usable as the station gets stronger?

**Stage 05F is the frozen schematic reference for physical experiments.** At a 1 MHz dial setting the simulated receiver recovers a 1 kHz tone at **3.918 mV peak** with **0.34% H2–H5**. It meets the project targets in **13 of 16** full-receiver cases. All three misses involve a stronger station just 9 kHz away. The design has yet to be laid out, fabricated or measured on a bench.

[Listen](#listen-to-the-receiver) · [Full circuit](docs/service/receiver.svg) · [Printable schematic](docs/service/receiver.pdf) · [Parts lists](#parts-and-connections) · [Run the radio](#run-the-radio) · [Results](#receiver-results) · [Stage index](#stage-index) · [Four-tile plan](#pending-stages)

[![The complete 05F radio with wired external networks, MOS circuits, AGC and audio filter. Read clockwise from the upper left.](docs/service/receiver.svg)](docs/service/receiver.svg)

Open the **[vector drawing](docs/service/receiver.svg)** at full size to trace a wire, or print the **[four service sheets](docs/service/receiver.pdf)** in landscape. Read clockwise from the top left. Dots join wires. Crossings without dots stay separate. Blue components belong to the board. The [drawing guide](docs/service/README.md) maps each reference to its netlist instance.

## Listen to the receiver

**[Narrated MP3 · 1 min 19 s](docs/listen/05f-tour.mp3?raw=true)** · [Offline player](docs/listen/radio.html) · [Listening guide and custom audio](docs/listen/README.md)

Start at low volume. Open `docs/listen/radio.html` from a checkout or use **Download raw file** on GitHub and open the saved HTML in a browser. The audio and spectra are built in. Choose **Narrated tour** or switch between **Audio pad** and **Filtered output** under **+10 kHz**. The whistle falls from 416.3 to 4.21 µV peak. Try **+9 kHz** for a lower whistle at 5.5 kHz.

The tone comparisons replay the saved 05F transistor simulations. At **0:45**, a voice identifies *Modern Software Radio*. Hear it at the source, at the chip output and after each filter section. This speech experiment uses a simplified receiver model followed by an ngspice simulation of the board.

## How the radio works

1. **Tune the antenna and oscillator together.** A 240 µH ferrite loop receives the modeled station voltages. The 100 µH local oscillator (LO) tank tracks 455 kHz above the dial. Two CMOS inverters sustain oscillation through a single tank connection. At 1 MHz, the mixer sees a 1.455 MHz LO. A station at 1.910 MHz also mixes to 455 kHz, so the antenna must attenuate that image before mixing.
2. **Select a channel at a fixed intermediate frequency (IF).** The MOS switching mixer feeds the first IF amplifier. Its output leaves the chip through A3, passes through two coupled Mini-Kits transformers and returns on A4. The third transformer tunes the next amplifier at A5. This puts narrow, adjustable resonators on the board and keeps the active gain stages on silicon.
3. **Control gain while preserving modulation.** The first booster feeds a second booster and a linear isolation stage. The automatic gain control (AGC) senses the isolated IF, charges C15 and varies Q61 across R13. As gain falls, a large carrier is less likely to overload the detector. The loop also acts on any neighbor that has made it through the IF filter.
4. **Recover audio.** A limiter derives the carrier from the IF. The product detector combines that carrier with the isolated, amplitude-modulated signal. Two on-chip RC sections and a compensated buffer drive A2. A fourth-order external low-pass filter reduces residual beats. The output sits near 0.71 V DC at nominal conditions and needs a high-impedance amplifier input. A loudspeaker amplifier is outside the design.

### Inside Xschem

[![Xschem board view with IC1, antenna, local oscillator tank, three IF transformers and external filter](docs/service/board.svg)](xschem/receiver_stage05e_tb.sch)

The sheet says **05E** because 05F reuses that exact hierarchy. The [05F runner](scripts/run_stage05f.py) supplies the two revised board values. Open the [board](xschem/receiver_stage05e_tb.sch), descend through [IC1](xschem/receiver_stage05e_chip.sch) into [XCORE](xschem/receiver_stage05e_core.sch), then choose the [oscillator](xschem/oscillator_s4.sch), [mixer](xschem/rf_mixer_s3b.sch) or [IF chain](xschem/receiver_if_s5e.sch). Inside XIF, follow [XAGC](xschem/agc_s5e.sch) or [XDET](xschem/product_detector_s3b.sch). The [board filter](xschem/audio_lpf_s5b.sch) sits outside IC1.

<details>
<summary>See the core at symbol level</summary>

![Oscillator, mixer and IF chain inside the chip](docs/service/core.svg)

</details>

### Dial and image rejection

The [interactive dial](docs/stage05/dial.html) is a local tuning aid. Download or open it from a checkout. Changing the dial computes component settings for the next simulation. The [Stage 05 AC sweep](docs/stage05/ac.csv) gives these results for the passive DX input with coil Q = 60.

| Dial | RF tuning C | LO tuning C | LO target | Image | RF −3 dB width | Image rejection |
|---:|---:|---:|---:|---:|---:|---:|
| 530 kHz | 362.38 pF | 267.27 pF | 985 kHz | 1440 kHz | 9.28 kHz | 51.23 dB |
| 1000 kHz | 92.27 pF | 114.00 pF | 1455 kHz | 1910 kHz | 18.41 kHz | 43.16 dB |
| 1800 kHz | 19.32 pF | 41.83 pF | 2255 kHz | 2710 kHz | 37.29 kHz | 35.73 dB |

The two capacitances follow different curves. A physical dial needs tracking adjustment. At 1 MHz, switching from DX to Local places 10 kΩ across the loop. Gate gain falls from 54.26 to 5.90 V/V and bandwidth widens to 170.47 kHz. That trades selectivity for headroom. The tuning sweep covers the band. The final receiver tests concentrate on 1 MHz and the 980 kHz selection.

## Parts and connections

The reference parts lists include **[all 107 silicon instances](docs/service/silicon.csv)** with model, dimensions, multiplicity and terminals, and **[42 board and model entries](docs/service/external.csv)** with values and connections. Distinguish fitted components from loss, stray, switch and load models before building a board.

| Service refs | Silicon inventory | Implementation |
|---|---|---|
| Q01–Q61 | 40 NMOS and 21 PMOS instances | SKY130 1.8 V MOSFETs, 99 units counting multipliers |
| R01–R31 | 31 extra-high-resistance poly resistors | 0.35 µm width, including five 10 MΩ feedback or bias resistors |
| C01–C15 | 15 metal-insulator-metal capacitors, 70.5 pF total | M3 MIM devices, largest is the 12 pF AGC hold capacitor |

The [passive models](scripts/passives_stage03.py) and [device inventory](docs/stage05f/devices.csv) define nominal geometry. A0–A5 each model a 500 Ω path with 2.5 pF to ground on each side. These six interface models sit outside the core count. VDD and ground are separate. The names below are logical connections pending shuttle pin assignment.

| Pin | Function | External connection at the 1 MHz reference setting |
|---|---|---|
| A0 · io_a0 | RF input | 240 µH loop, 92.269 pF tuning, 8 pF modeled stray, 10 nF coupling |
| A1 · io_a1 | LO tank | 100 µH, 114 pF tuning, 3 pF board stray, two 4.7 kΩ bias resistors and 4.7 nF bypass |
| A2 · io_a2 | Buffered audio | 100 kΩ termination and the first filter section |
| A3 · io_a3 | IF drive | CB1, 100 nF to T1 pin 2 |
| A4 · io_a4 | IF return | CLINK, 100 pF from T2 pin 4 |
| A5 · io_a5 | Tuned IF output | CB3, 100 nF to T3 pin 1 |

**The three Australian IF transformers stay in their original arrangement.** T1 and T3 are [42IF104](xschem/can_42if104.sch) units. T2 is a [42IF106](xschem/can_42if106.sch). CC1 couples T1 and T2 at their pin 1 terminals through 1.8 pF. Pins 3 and 6 go to ground on all three. Leave T1 pin 4, T2 pin 2 and T3 pins 2 and 4 open. Check the manufacturer's physical pin orientation before wiring.

The T1/T2/T3 tuning models use 176 / 172.8 / 172.5 pF, each with 3 pF additional stray and 10 / 10 / 1 MΩ damping respectively. Account for capacitors already inside the cans and the measured wiring capacitance when aligning a real set.

**External audio filter.** Use four 33.2 kΩ resistors at ±0.1%. The first section uses CFA = 3.0 nF and CGA = 1.6 nF. The second uses CFB = 11 nF and CGB = 130 pF. Specify ±1% capacitors or select measured parts. Two [unity-gain follower models](xschem/follower_s5b.sch) drive a final 100 kΩ ∥ 100 pF load. Physical amplifier selection and validation remain open.

## Run the radio

From the repository root, inspect the saved simulations and listen to the reconstructed tones without installing a PDK or running a new transient.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python scripts/run_stage05f.py
python scripts/review_stage05f.py
```

Open `build/stage05f/review/` for the comparison plot, results, inventory and `listening.wav`. Start at low volume. The three two-second clips repeat the final 2 ms of nominal reception, an equal +9 kHz station, then a +20 dB neighbor at +9 kHz. They illustrate interference with test tones.

For the regression suite and Xschem agreement check, use the [VM setup and running guide](docs/stage05f/README.md#reproduce-the-decision).

```bash
python -m unittest discover -s tests
python scripts/run_stage05f.py --check-netlist
```

For an optional full ngspice transient with an installed SKY130A library, run

```bash
pdk="$PDK_ROOT/sky130A/libs.tech/ngspice/sky130.lib.spice"
python scripts/run_stage05f.py --scene cold_strong --pdk-library "$pdk" --reuse
```

The [GUI instructions](docs/stage05f/README.md#optional-full-simulation) cover preparation, simulation and readback. The [model notes](models/README.md) describe the pinned alternative. The [circuit lock](config/stage05f.json) records the netlist, model revision, passive wrappers, configuration hashes and capacitor changes.

## Receiver results

The reference combines [six full runs from the 05E board trial](docs/stage05e/receiver/trial) and [ten further 05F runs](docs/stage05f/measurements) with the same component set. The [results CSV](docs/stage05f/results.csv) compares both revisions. All amplitudes below are peak values. RF level means induced antenna voltage per carrier. Audio means the filtered output after removing DC.

![Settled strong-signal distortion and the effect of neighbors 9 kHz away](docs/stage05f/comparison.svg)

### What counts as a pass

| Test | Project criterion | Measurement |
|---|---|---|
| Tuning and recovery | Stable LO within 5 kHz of target, tone above 100 µV, numerical agreement within 1% | LO cycles and independent tone measurements |
| Single station | H2–H5 below 5% | Root sum of squared amplitudes of harmonics 2 through 5, divided by the fundamental. Noise is excluded. |
| Multiple stations | More than 20 dB over every other measured audio line | Wanted tone versus the largest other 500 Hz bin through 20 kHz, including beats and harmonics |
| Adjacent channels | At least 30 dB at ±9 kHz and 35 dB at ±10 kHz | Apply the stronger margin target at the corresponding spacing |
| Isolated AGC bench | At least 6 dB gain reduction, attack within 5 ms, recovery within 20 ms | A 20 dB input step produced 16.37 dB reduction, 2.8 ms attack and 9.2 ms recovery |

These are engineering targets for this project. The simulations use typical passives and zero mismatch. The tests do not establish noise-limited sensitivity, production yield or compliance with a broadcast standard.

### Signal level, process, voltage and temperature

The stimulus is a 1 MHz carrier with 50% AM at 1 kHz. TT, FF and SS mean typical, fast and slow MOS models. The powered radio is measured over 1.5–3.5 ms, except for the two 6 µV cases where the decision uses 5.5–7.5 ms.

| 05F case | MOS | VDD | Temperature | RF µV | LO error | Audio mV | H2–H5 |
|---|---|---:|---:|---:|---:|---:|---:|
| Weak | TT | 1.80 V | 27 °C | 0.06 | +17 Hz | 0.284 | 0.96% |
| Nominal | TT | 1.80 V | 27 °C | 0.60 | +17 Hz | 3.918 | 0.34% |
| Strong | TT | 1.80 V | 27 °C | 6.00 | +17 Hz | 6.019 | 2.92% |
| Cold strong | TT | 1.80 V | −20 °C | 6.00 | −1115 Hz | 7.088 | 4.65% |
| Hot | TT | 1.80 V | 85 °C | 0.60 | +652 Hz | 2.241 | 0.42% |
| Fast, high supply | FF | 1.89 V | 27 °C | 0.60 | +1095 Hz | 4.908 | 1.25% |
| Slow, low supply | SS | 1.71 V | 27 °C | 0.60 | −2246 Hz | 2.137 | 0.28% |

**Settling matters.** The early strong-signal windows still measure 6.18% at 27 °C and 6.29% at −20 °C. A cold test at operating bias answers a different question from starting at zero supply. Nominal receiver draw is 0.590 mA, about 1.06 mW at 1.8 V, excluding the external amplifiers. The [fast, high-supply run](docs/stage05f/measurements/fast_high.json) passes the audio test but reaches about 1.92 V absolute drain-to-source voltage in a monitored clock inverter. The safe supply range still needs verification.

The table samples selected operating points. In the earlier [Stage 04 oscillator sweep](docs/stage04/startup.csv), all 69 loaded runs sustained oscillation and 64 met the ±5 kHz target, counting retunes and numerical repeats. At 1800 kHz dial, the separate TT supply sweep at 27 °C gave −2071 Hz at 1.71 V and +1460 Hz at 1.89 V. At 1.8 V the temperature sweep gave −1969 Hz at −20 °C and +1263 Hz at 85 °C. The [05C AC sweep](docs/stage05c/corners.csv) and [05E isolated AGC tests](docs/stage05e/README.md) cover additional corners on their respective benches.

### Interference and the freeze decision

| 05F scene | Neighbor relative to wanted | Wanted audio | Margin | Result |
|---|---|---:|---:|---|
| Three stations, tune 980 kHz | 1000 and 1020 kHz, equal | 2.609 mV at 4 kHz | 47.05 dB | Pass |
| −10 / +10 kHz | Equal | 3.908 / 3.906 mV | 43.06 / 42.45 dB | Pass |
| −9 / +9 kHz | Equal | 3.897 / 3.896 mV | 32.80 / 32.48 dB | Pass |
| +20 kHz blocker | +20 dB | 3.912 mV | 47.98 dB | Pass |
| +9 kHz | +10 dB | 3.682 mV | 17.46 dB | Miss |
| −9 / +9 kHz | +20 dB | 2.212 / 2.125 mV | −6.19 / −7.09 dB | Miss |

With the +20 dB neighbor at +9 kHz, the wanted carrier leads by just **0.33 dB at IF_OUT**. Both carriers drive the AGC and the neighbor's 3.5 kHz modulation lies in the wanted audio band. A negative margin means an unwanted line is stronger than the selected tone. Keep these three cases in the regression suite.

The [05E cold run](docs/stage05e/receiver/README.md) exposed a different problem. The pad measured 4.82% H2–H5 and the original audio filter raised it to 5.28%. Changing **only CFA from 3.6 to 3.0 nF and CGA from 1.3 to 1.6 nF** reduced the relative gain at the second harmonic. Settled cold distortion fell to 4.65% at a cost of 0.63 dB of nominal 1 kHz output. The isolated cold IF envelope still measures about 5.04% in the complete receiver.

The [256 filter tolerance combinations](docs/stage05f/README.md#board-tolerances) project 4.58–4.71% cold distortion and 31.77–32.86 dB equal +9 kHz margin. Those calculations hold the pad spectrum fixed. The full transients above include interaction with the receiver and determine the freeze decision.

## Stage index

Each stage keeps its own assumptions and results. The older guides describe the design as it stood then. For the frozen circuit, always start with [05F](docs/stage05f/README.md). See the [branch history](docs/roadmap.md), the [original filter project](reference/README.md) and the [simulation scripts](scripts).

| Stage and files | What the experiment taught us | How to repeat it |
|---|---|---|
| [01 · IF and detector](docs/stage01-design.md) · [plots](docs/results) | The three-can chain measured 18.77 dB at 455 kHz with 10.039 kHz bandwidth. High drive and supply exposed overload. | [Results](docs/stage01-results.md) · [Run](docs/running.md) |
| [02 · Controlled LO](docs/stage02) | Selecting a station with an imposed LO recovered the correct tone. A 30 µV RF input gave 41.511 mV at 1 kHz and 1.06% harmonics. | [Results](docs/stage02/results.md) · [Run](docs/stage02/running.md) |
| [03 · Physical passives](docs/stage03) | The product detector and audio buffer brought SKY130 R/C models into the signal path. Activity with RF off exposed a coupling problem. | [Diagnosis](docs/stage03/diagnostics) · [Run](docs/stage03/running.md) |
| [03b · Direct detector](docs/stage03/rework) | Moving the RF coupling capacitor outside and resizing the low-pass sections reduced internal capacitance from 71 to 53 pF. The direct path missed the low-voltage test at 5.082%. | [Results](docs/stage03/rework/receiver_results.md) · [Run](docs/stage03/rework/running.md) |
| [03c · Isolated detector](docs/stage03/rework) | Keeping a separate linear IF path helped isolate the limiter. Combining slow MOS, −20 °C and 1.71 V still collapsed the audio to about 22 µV. | [Results](docs/stage03/rework/isolated_receiver_results.md) · [Run](docs/stage03/rework/running.md) |
| [03d · Current bias](docs/stage03/bias) | Current-mirror loads restored gain. A 100 pF return link improved startup. The slow, cold 1.71 V audit recovered 3.167 mV at 0.99%. | [Results](docs/stage03/bias/receiver-results.md) · [Run](docs/stage03/bias/running.md) |
| [04 · Local oscillator](docs/stage04) | CMOS feedback sustained an external LC tank on one pin. Stress runs identified where the tuning needed trim. | [Startup sweep](docs/stage04/startup.csv) · [Run](docs/stage04/running.md) |
| [05 · Ferrite input](docs/stage05) | The shared dial selected a 4 kHz tone on 980 kHz. Looking beyond station tones revealed a large adjacent-channel beat. | [Results](docs/stage05/receiver.csv) · [Run](docs/stage05/running.md) |
| [05B · Audio filtering](docs/stage05b) | Two Sallen-Key sections improved the +10 kHz case from 13.20 dB at the pad to 24.74 dB. The largest residual moved to 6.5 kHz. | [Results](docs/stage05b/receiver.json) · [Run](docs/stage05b/running.md) |
| [05C · Channel selectivity](docs/stage05c) | Retuning the same cans and compensating the audio response raised the +9 kHz margin from 16.96 to 31.18 dB in the same window. | [Comparison](docs/stage05c/margins.svg) · [Run](docs/stage05c/running.md) |
| [05D · AGC](docs/stage05d) | At 6 µV, early distortion fell from 23.95% with fixed gain to 6.56%. The longer run revealed the settling time. | [Step response](docs/stage05d/step.svg) · [Run](docs/stage05d/running.md) |
| [05E · Isolated AGC](docs/stage05e) | Revising the bias, shunt and sink feed cut gain loss at FF, 1.95 V from 12.38 to 0.71 dB. All 20 AM bench cases passed. | [Bench data](docs/stage05e/fixture.json) · [Run](docs/stage05e/running.md) |
| [05E · Full receiver](docs/stage05e/receiver) | Cold distortion was still 5.28% after settling. Comparing the pad with the filtered output identified the two-capacitor board change. | [Trial runs](docs/stage05e/receiver/trial) · [Run](docs/stage05e/receiver/running.md) |
| [05F · Frozen reference](docs/stage05f) | The revised board met both settled strong-signal targets. The 05E core, six pins and three IF transformers are unchanged. | [Results](docs/stage05f/results.csv) · [Run](docs/stage05f/README.md#reproduce-the-decision) |

## Pending stages

### Four-tile floorplan

Try **four tiles first**. The working rectangle is 334 × 225 µm, or 75,150 µm². The [hierarchy estimate](scripts/area_stage03.py) assigns 71,033 µm² to the 05F core including geometry and routing allowances. That leaves **4,117 µm² (5.5%)** before actual placement. The diagram below sizes the blocks by estimated area. Its gaps show the remaining budget and carry no design-rule guarantee.

[![Proposed 05F four-tile floorplan with the LO and mixer at left, AGC above the IF strip, limiter by the detector and audio at right](docs/service/four-tiles.svg)](docs/service/four-tiles.svg)

Keep the oscillator close to its tank connection and the mixer clock buffers. Keep clock routing away from the RF gate and the AGC hold node. Put the AGC beside the first IF booster to shorten the shunt feedback path. Keep the limiter beside the detector and reserve a separate path for the linear IF signal. Check these choices against the actual shuttle pad locations.

<details>
<summary>Original four-tile floorplan from Stage 04, before AGC</summary>

![Original five block reservations in the 334 by 225 micrometre planning rectangle](docs/stage04/area.svg)

The [original plan](scripts/plan_stage04.py) reserved channels around five blocks. The core estimate then was 58,986 µm². The revised AGC adds about 12,047 µm². Reusing the old whitespace as if all of it were available to route would overstate the margin.

</details>

### First physical checks

1. **Test fit in Magic.** Confirm the usable outline, keepouts and analog access. Start with C15, about 77.3 µm square, then fold R10, R12, R13, R18 and R31, each about 1.75 mm of poly. Include contacts, guards, matching space, supplies and routing. Consider six tiles only if the four-tile trial demonstrates a real constraint.
2. **Verify the layout.** Complete design-rule checks (DRC) and Netgen layout-versus-schematic (LVS) comparison. Extract parasitics and rerun the same 16 scenes. Check startup from zero supply, tracking across the dial, mismatch, noise, leakage, feedback stability and device terminal stress.
3. **Validate the board.** Measure antenna Q, transformer resonances and coupling, oscillator tracking and the real audio followers. Use the same test frequencies and loads. A discrete prototype or hand-wound coils can be separate experiments with 05F as the comparison point.
4. **Decide on fabrication.** Review the extracted results, power, pad limits, area and bench evidence before choosing a shuttle size or preparing submission files. Keep any electrical revision separate from the [frozen baseline](https://github.com/ModernSoftware/sky-130-am-superheterodyne-receiver/pull/11).
