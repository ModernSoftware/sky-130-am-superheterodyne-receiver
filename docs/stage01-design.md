# Stage 01: IF filter to recovered audio

The first new experiment answers a concrete question: can our three-pin IF network feed a transistor-level detector and produce useful audio without another IF pin? The detector takes its input from an **internal** node. Only the audio output leaves the chip.

## Where the components live

| Drawing | Contents | Fabrication meaning |
|---|---|---|
| `receiver_tb.sch` | IC1, three transformer cans, tuning/coupling/blocking capacitors, load, test generator and supply | External board and simulation bench |
| `receiver_chip.sch` | Six `tt_analog_path` instances and XCORE | Simulation wrapper for the chip and its analog connections |
| `receiver_core.sch` | IF gain stages, feedback/coupling R/C and detector | Intended custom silicon circuit |
| `envelope_detector.sch` | NMOS detector, RC smoothing and PMOS output follower | Intended custom silicon circuit |
| `can_42if104.sch`, `can_42if106.sch` | Coupled inductors, loss resistors and stray-capacitance model | External transformer equivalent circuits |

The wrapper's 500 Ω series resistance and total 5 pF shunt capacitance per analog path retain the previous approximate pad/switch model. These are **simulation assumptions**, not extra RC networks to fabricate or a verified model of a particular future shuttle. The core has no ideal amplifier or behavioral rectifier. Its MOSFETs use SKY130 models; its ideal R/C elements are provisional silicon values.

![Chip hierarchy](schematics/chip_hierarchy.svg)

## Six analog connections

| Pin | Stage 01 connection | Intended full receiver function |
|---|---|---|
| `io_a0` | Biased 455 kHz test injection | Tuned antenna/RF input |
| `io_a1` | Grounded in this testbench; unused inside the core | External LO tank connection, topology still to be proven |
| `io_a2` | DC-biased audio output | Audio to an external high-impedance amplifier |
| `io_a3` | First IF network drive | Mixer/IF drive interface |
| `io_a4` | Return from second can's secondary | IF amplifier input |
| `io_a5` | Final IF resonant load, driven and sensed internally | Same shared IF load/sense connection |
| Dedicated VDD/GND | 1.8 V supply and ground | Supply and ground; do not consume analog signal pins |

This proves a three-pin **IF interface**, not that the eventual LO necessarily needs only one pin. Proving a one-pin oscillator with an external tank and tracking it with the antenna tuning capacitor is a later design gate. No oscillator functionality is hidden behind `io_a1`.

## Filter and new gain stages

T1 is a 42IF104 tapped-primary drive tank. Its full-primary node couples through 3.3 pF to T2, a 42IF106. T2's secondary returns to the chip. T3 is another 42IF104, using its full primary as the last IF stage's resonant load. T3's secondary and tap are intentionally unused. The transformer-can graphics are electrical symbols, **not a physical pin-placement drawing**.

The previous filter's hypothetical detector load is replaced by the actual next-stage input. The last external tuning capacitance is set to 172.3 pF in this experiment to account for the new loading. The added input test pad also makes this bench slightly different from the original IF-only experiment. All three stages' loading is included in the simulation.

The old filter output is too small to usefully drive a simple MOS envelope detector at the selected 100 µV input carrier. Two additional, AC-coupled, resistively self-biased CMOS inverter gain cells provide the required swing. Their gain is finite and nonlinear; they can overload. This first stage does not include gain control.

![Silicon signal connections](schematics/silicon_core.svg)

## How the MOS detector works

![Detector transistor circuit](schematics/envelope_detector.svg)

`MDET` is an NMOS with its drain at VDD, gate driven by amplified IF, and source connected to the envelope capacitor. On a positive IF crest it charges the capacitor; between crests the 200 kΩ discharge path lets the envelope fall. Its conduction depends on threshold, body effect and signal level, so it is not an ideal diode or an exact absolute-value function.

`RDET × CDET = 200 kΩ × 30 pF = 6 µs`. This is longer than the 455 kHz carrier period (about 2.2 µs) but short compared with an audio cycle. It is an initial compromise between RF ripple and envelope tracking. A subsequent 200 kΩ / 80 pF low-pass has a nominal isolated corner near 10 kHz; the actual combined response includes loading and transistor behavior.

A PMOS source follower then provides a modest output drive. Its source is biased through 10 kΩ from VDD, its drain is grounded and its body is at VDD. This raises the output DC level; the nominal 100 kΩ load is part of the experiment. An external amplifier normally needs suitable input AC coupling. This circuit is not a loudspeaker power amplifier.

At the nominal operating level the added gain is useful. A much larger signal can clip before detection; a much smaller signal encounters detector nonlinearity. The result report quantifies both limitations. Later work should address gain control and/or a better detector before claiming broad receiver dynamic range.

## What the simulations do and do not establish

AC analysis measures the **IF node before the nonlinear detector**, including its real loading. Audio recovery requires transient analysis; ordinary small-signal AC cannot perform AM demodulation about a no-carrier DC operating point.

The three-station tests inject IF carriers directly. They demonstrate IF selection and envelope recovery, not RF tuning, image rejection, LO startup, mixer conversion gain, oscillator tracking or reception sensitivity. A 10 kHz total IF passband corresponds approximately to ±5 kHz of audio sidebands. Wider audio modulation tests intentionally probe its skirts.

The transformer parameters retain the original model assumptions: finite Q represented by series loss at 455 kHz, assumed magnetic coupling and estimated strays. They are not a measured hardware fit. See the linked source experiment and the winding drawings. Numerical convergence of the simulator does not remove component-model uncertainty.

## Before layout and LVS

First replace ideal silicon R/C elements with selected SKY130 devices and estimate area. In particular the multi-megohm feedback resistors and roughly 140 pF of explicit silicon capacitance deserve an early area and parasitic check. Convert the schematic symbols/netlist to the chosen layout PDK's device representation and verify bias, signal range, mismatch and noise.

The future LVS reference is the custom silicon core and its intended ports. The external transformer circuits and simulation-only analog-path RC models are not part of the custom layout. Preserve the wrapper as the post-layout system testbench, replacing XCORE with the extracted core. No Magic layout, DRC, LVS, extraction, GDS or shuttle signoff is claimed by this branch.
