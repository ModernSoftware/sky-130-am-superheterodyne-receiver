# Circuit and integration boundaries

## What is on chip

![Mixer transistors and wired bias network](schematics/mos_mixer.svg)

`rf_mixer.sch` uses a MOS differential RF pair, a four-transistor current-switching quad, two resistive loads, and a resistor-fed MOS current reference/tail mirror. There is no ideal multiplier, ideal on-chip current source, or ideal envelope operation. One mixer output drives the existing IF input; the other has its own internal load. The added mixer and two CMOS LO inverters contain 12 MOS devices, bringing the combined design to 22 MOS devices.

The RF test generator is centered at VDD/2, connects through the RF pad model and a 10 pF internal coupling capacitor, and drives one RF gate. A 100 kΩ/100 kΩ divider establishes the RF pair's nominal 0.9 V gate bias; a 20 pF capacitor bypasses the reference gate. The tail reference uses a 360 kΩ resistor and diode-connected NMOS. These biases are **not regulated or temperature compensated**. They are a starting circuit to characterize conversion and loading.

The controlled LO is a 0–1.8 V pulse at the chip pin, with 10 ns rise/fall times. Two transistor inverters produce approximately complementary phases for the switching quad. Finite skew, switching transients and single-ended output feedthrough remain in the transistor simulation. Matched schematic devices do not establish real silicon isolation, mismatch tolerance, terminal-voltage reliability or oscillator drive requirements. The recorded LO voltage ranges include small switching overshoots; terminal stress and layout effects require a later check with the intended PDK and supply limits.

The multiplier action produces sum and difference components. At 1 MHz RF and 1.455 MHz LO, the desired difference is 455 kHz. Both mixer output loading by the IF chain and detector loading on the IF chain are present. The reported mixer conversion is **loaded voltage conversion from the test source**, not available-power gain, noise figure or receiver sensitivity. The default 30 µV carrier is a controlled test level, not an asserted minimum detectable antenna signal.

The ideal LO source is an external **test fixture** for this stage. It is not a proposed external active component for the final radio. An internal oscillator with an external passive tank remains the goal. This stage does not prove oscillator startup, amplitude regulation, one-pin feasibility or dual-gang capacitor tracking.

## Six analog connections

| Pin | Stage 02 function | Intended eventual function |
|---|---|---|
| io_a0 | Biased RF test input | Antenna tuned-circuit interface |
| io_a1 | Controlled LO test input | External tank node for the internal LO, subject to oscillator design |
| io_a2 | DC-biased audio output | High-impedance external audio amplifier input |
| io_a3 | IF drive | First external resonator network drive |
| io_a4 | IF return | Filtered return from the first two resonators |
| io_a5 | IF tuned-load node | Third resonator; internally drives the detector chain |

VDD and ground are dedicated supply connections, not additional analog signal allocations. All six modeled pad paths remain inside IC1: 500 Ω series and 5 pF shunt per path. These are the inherited exploratory analog-path assumptions, not a newly verified specification for a particular shuttle. Actual shuttle switch/pad/package parasitics must replace them before tapeout.

The external Xicon 42IF104 / 42IF106 / 42IF104 network and its tuning, coupling and blocking capacitors are unchanged. Three transformer cans do not require three pairs of signal pins: the first pair forms an external coupled filter between drive and return, while the third is a single-node tuned load. Unused taps/secondaries remain intentionally marked. The cans' primary/secondary inductances and `K` coupling statements are visible when descending into their symbols; their original assumptions and datasheet provenance remain in the Stage 01 documentation. A metal-can drawing is a symbol, not a physical footprint.

The audio load is 100 kΩ to ground in this experiment. Audio carries DC bias and needs suitable AC coupling/buffering into an amplifier. This output does not drive an 8 Ω speaker. No extra output pad is added for the mixer or detector: internal waveforms are simulator probes only.

## Station selection and the image

| RF station | Audio tone | LO selecting it | IF of 980 / 1000 / 1020 kHz RF stations |
|---|---|---|---|
| 980 kHz | 2.5 kHz | 1435 kHz | 455 / 435 / 415 kHz |
| 1000 kHz | 1 kHz | 1455 kHz | 475 / 455 / 435 kHz |
| 1020 kHz | 3.5 kHz | 1475 kHz | 495 / 475 / 455 kHz |

`LOW`, `WANTED` and `HIGH` label the original **RF carrier order**, not the audio-tone order or IF order. High-side injection reverses their order at IF. For each station, modulation creates sidebands at its carrier ± audio frequency. All three equal-strength carriers are 30 µV peak with 50% modulation in the standard selection test. This 20 kHz spacing does not establish 9/10 kHz adjacent-channel performance or strong-blocker tolerance.

At a 1455 kHz LO, **both 1000 and 1910 kHz produce 455 kHz**. The `image` case deliberately substitutes the 1910 kHz input and recovers its tone. This demonstrates a missing RF-preselector requirement, not image rejection. With a pulse LO, conversion from odd-LO-harmonic mixing paths is another future blocker test. The 530 kHz and 1800 kHz cases verify two operating points with their corresponding controlled LO frequencies; they are not a tracking or full-band performance sweep.

## What needs improvement next

1. Establish a usable IF gain range and controllable gain/attenuation. The current extra IF gain can overdrive the detector at fast process, increased supply or stronger inputs. Choose the control architecture after examining input-level, distortion and noise tradeoffs; an AGC loop is not yet implemented.
2. Improve detector and audio bias/headroom, validate the intended load, and check supply/temperature/mismatch variation. A lower nominal test amplitude does not fix those issues.
3. Replace ideal intended-on-chip resistors and capacitors with PDK devices, estimate area and simulate their parasitics/variation. The mixer adds 30 pF of ideal internal capacitance to the inherited 140 pF, plus high-value resistors. These values may require architectural changes when area is known.
4. Re-run the preserved IF-only tests and this RF-to-audio suite after each change. Add noise/sensitivity, RF input impedance, 9/10 kHz adjacent channels, stronger blockers, LO feedthrough/isolation and terminal-stress checks before relying on the circuit as a receiver.
5. Then design the internal oscillator and actual antenna interface, including tuning and tracking across the band. Pin allocation remains provisional until those circuits are demonstrated.

No layout, LVS, DRC, extracted parasitic, area or tapeout claim is made at this stage. External passives belong in the simulation/board hierarchy; eventual silicon LVS compares the intended silicon schematic against its extracted layout, with test fixtures and pad assumptions handled separately.

General references: [Analog Devices' current-switching mixer explanation](https://www.analog.com/en/resources/technical-articles/the-max2683-lowcost-highperformance-35ghz-upconverter.html) and the [ngspice FFT command documentation](https://nmg.gitlab.io/ngspice-manual/interactiveinterpreter/commands/fft_fastfouriertransformofvectors.html). Their example circuit specifications are not used as specifications for this SKY130 design.
