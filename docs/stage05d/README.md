# Stage 05D · Automatic gain control in the IF chain

[Try it on the VM](running.md) · [Xschem radio](../../xschem/receiver_stage05d_tb.sch) · [Gain-control cell](../../xschem/agc_s5d.sch) · [IF bench data](fixture.json) · [Receiver data](receiver.json)

**Can we protect the detector on a strong station without suppressing the modulation?** At 455 kHz a tenfold rise in carrier amplitude takes the short bench from about 40 to 56 mV peak with AGC. The original fixed-gain circuit reaches 368 mV and compresses the modulation. Both benches use the same SKY130 boosters, isolation stage and shared bias.

![Carrier compression and retained AM depth at five levels](range.svg)

## Where the loop closes

Open **IC1 → XCORE → XIF → XAGC** in the [radio](../../xschem/receiver_stage05d_tb.sch), or open **XAGC** directly in the [short bench](../../xschem/receiver_stage05d_step_tb.sch). The RF tuning, LO, three IF cans, audio sections and six analog connections retain the [05C values](../../config/stage05c.json).

1. **Sense the IF before limiting.** The 1 pF capacitor couples the isolation buffer output to the gate of PS. A 10 MΩ resistor returns this gate to the diode-connected PR bias. The product detector still uses the limiter for its switching reference. The limiter output would give a poor indication of signal level.
2. **Detect level.** FEED borrows the existing PMOS bias. MIRROR scales it down for REF and SINK. SINK uses six unit devices to REF's five. Small signals leave little net charging current. Larger negative IF excursions increase PS current nonlinearly and its cycle average rises.
3. **Store the correction.** The excess current charges H, a 12 pF MIM capacitor on `ctrl`. FLOOR sources current when the voltage falls too far. A useful scale check is \(I=C\,\Delta V/\Delta t\). A 0.22 V change in 2.6 ms corresponds to about 1 nA net, averaged over that interval. The actual currents vary over the cycle and during attack. Leakage and mismatch matter at this scale.
4. **Reduce gain.** FB is an NMOS across the first booster's 10 MΩ feedback resistor. Raising its gate voltage increases local negative feedback. The loop can reduce downstream gain only. It cannot undo mixer overload or distinguish a strong interfering carrier that gets through the IF network.

The AGC cell contains eight MOS instances, one physical poly resistor and two physical MIM capacitors. Only the testbench generates ideal input signals. No new tuning voltage or external capacitor pin is required.

## Short bench measurements

The fixture drives IF_OUT from an ideal 455 kHz voltage source biased at 0.65 V. The nominal 0.54 mV peak approximates the [previous full receiver](../stage05c/receiver.json) at 0.60 µV antenna EMF. The source impedance, earlier stages, limiter and product detector are absent. The numbers below describe the isolated IF. Audio measurements follow separately.

**Modulation.** Apply 50% AM at 1 kHz for 6 ms. Translate the last 2 ms of isolated IF to complex baseband, retaining ±10 kHz, and take its magnitude. Depth is the 1 kHz envelope amplitude divided by its mean. H2–H5 is the root-sum-square of the next four harmonics divided by the fundamental. Our project screen asks for 45–55% depth and under 5% envelope harmonics. A fixed-gain comparison removes XAGC, including the sense load.

| Applied mV peak | Fixed output mV | AGC output mV | Fixed depth | AGC depth | AGC H2–H5 |
|---:|---:|---:|---:|---:|---:|
| 0.054 | 4.05 | 4.04 | 50.00% | 50.00% | <0.01% |
| 0.54 | 40.49 | 40.17 | 49.96% | 49.96% | 0.04% |
| 1.7 | 126.79 | 55.64 | 49.61% | 51.15% | 2.13% |
| 5.4 | 367.76 | 56.05 | 41.98% | 50.56% | 2.12% |
| 17 | 571.92 | 59.99 | 5.57% | 49.51% | 1.15% |

**Level step.** Remove modulation. Step from 0.54 to 5.4 mV at 2 ms and back at 10 ms, with 20 µs edges. The first 0.2 ms block after the rise measures about **241 mV** at the output. The loop needs time to react. The output settles near 58 mV and briefly dips below 7 mV after the fall.

![Input carrier, control voltage and output including overshoot](step.svg)

[The 0.2 ms measurements](step.csv) use 91 IF periods each. The three levels are averages over 1–2, 9–10 and 31–32 ms. Gain reduction compares output/input at the first two levels. Time starts at the beginning of each source transition. We report the first block of the final uninterrupted ±10% band, requiring at least 1 ms in band. Attack references the late high-level output. Recovery references the original low-level output, so a loop stuck at lower gain fails.

| MOS corner | Gain reduction | Attack | Recovery |
|---|---:|---:|---:|
| SS | 16.87 dB | 3.6 ms | 15.4 ms |
| TT | 16.77 dB | 2.6 ms | 10.2 ms |
| FF | 15.67 dB | 1.8 ms | 6.4 ms |

The step screen calls for at least 6 dB gain reduction, a control rise over 50 mV, attack within 5 ms and recovery within 20 ms. These are engineering targets for this experiment. The overshoot and the dip are visible even when the screen passes.

## Complete receiver

The signal path includes the antenna, oscillator, mixer, loaded IF cans, detector, chip audio buffer and external filter. The main comparison uses 1.5–3.5 ms of each 3.5 ms radio simulation. This window overlaps AGC attack. Each record also contains the 0.5–2.5 ms result. The same 6 ns maximum time step and 05C screen apply to both designs.

![Full receiver comparison at six microvolts](strong.svg)

The overlay uses [samples from the same time window in both runs](strong.csv), with DC removed and each trace divided by its own measured fundamental. It preserves the relative phase. The harmonic bars come from the full-resolution records. At 6 µV EMF the filtered audio improves from **23.95% to 6.56% H2–H5**. The pad reads 4.64% with AGC, but the loaded output misses the 5% limit in this window. At 0.60 µV the filtered tone changes from 4.226 to 3.938 mV, a loss of about 0.61 dB.

| Single station at 1 MHz | Filtered 1 kHz peak | Audio H2–H5 | Filtered screen |
|---|---:|---:|---|
| 0.06 µV | 0.287 mV | 1.16% | Pass |
| 0.60 µV | 3.938 mV | 0.55% | Pass |
| 6.00 µV, 05C reference | 13.997 mV | 23.95% | Miss |
| 6.00 µV, 05D | 6.861 mV | 6.56% | Miss |

The mixer IF carrier at 6 µV changes by less than 1% (689 to 690 µV peak). At the loaded IF_OUT node it falls from 5.347 to 2.825 mV peak. The new feedback changes loading as well as booster gain. The stiff-source AM fixture cannot model this interaction. The short bench's envelope percentage and the full receiver's audio percentage measure different quantities.

| Multiple stations | Selected peak | Largest other bin | Margin | Filtered screen |
|---|---:|---:|---:|---|
| Three stations, tuned to 980 kHz | 2.839 mV at 4 kHz | 500 Hz | 40.31 dB | Pass |
| Equal carrier at +9 kHz | 3.911 mV at 1 kHz | 5.5 kHz | 31.90 dB | Pass |
| Equal carrier at +10 kHz | 3.925 mV at 1 kHz | 3.5 kHz | 40.72 dB | Pass |
| +20 dB carrier at +20 kHz | 3.930 mV at 1 kHz | 500 Hz | 42.49 dB | Pass |
| +20 dB carrier at +9 kHz | 1.820 mV at 1 kHz | 3.5 kHz | −9.78 dB | Miss |

The wanted EMF here is 0.60 µV peak. Margin measures the selected audio line over the largest other 500 Hz bin through 20 kHz. This includes beats, distortion and settling. Both equal-strength adjacent tests meet the 05C goals of 30 and 35 dB after filtering. Their raw pad readings still fail the 20 dB basic screen, so retain the board filter. The earlier 05C tests on negative offsets do not qualify 05D at those offsets.

**Where reception breaks down.** With the 20 dB stronger neighbor only 9 kHz away, its translated carrier is already 507 µV at IF_OUT compared with 475 µV for the wanted carrier. Its recovered 3.5 kHz tone reaches 5.61 mV, above the wanted 1.82 mV. Both carriers share the same controlled gain. Further rejection must come before detection, where the receiver can still separate the two stations.

## Limits and follow-up

The reference runs use ngspice 44.2 and the pinned upstream SKY130 models, typical R/C and zero mismatch. Unless varied explicitly, supply is 1.8 V, temperature 27 °C and MOS corner TT. Each record includes the input digest and model provenance. Time-domain signals here are deterministic. These tests do not establish sensitivity in noise.

- **Strong input.** At 5.4 mV, all five MOS corners meet the short AM screen at 27 °C. At TT the finer 35 ns maximum step gives 50.57% depth and 2.13% harmonics versus 50.56% and 2.12% at 75 ns.
- **Cold distortion.** TT at −20 °C misses the 5% envelope target. The standard result is 5.32%, the finer run 5.33%, and a 12 ms run 5.38%. Check the feedback device's signal swing and rectifier bias before freezing the circuit.
- **Nominal input.** At 0.54 mV peak the five MOS corners at 27 °C and 1.8 V give 30.3–40.2 mV peak. The combination of FF and 1.98 V exposes a much greater loss. See the comparison below.
- **Area.** The [hierarchy inventory](area.json) estimates 70,994 µm² including about 12,007 µm² for AGC. That leaves only 4,156 µm² of the 75,150 µm² four-tile planning rectangle. The capacitor total rises by 13 pF to 70.5 pF. Resistor segmentation, device matching, guard rings, wrapper clearance and routing need a real placement check.
- **Next measurements.** Check control leakage and mismatch, cold power-on, sustained fades and two-sided strong adjacent channels. Check the gain below the 1 kHz test tone for modulation tracking. Keep 05C as the fixed-gain control until the circuit and the available area are verified.

## Why the floor voltage needs another look

The envelope can look clean while gain is too low. In a combined FF, 1.98 V stress test at 27 °C, the 0.54 mV input produced 48.0 mV peak at fixed gain. With FLOOR's gate connected to VDD it produced only 7.9 mV, a loss of about 15.7 dB. This is consistent with a supply-dependent control floor turning FB on too early.

The short batch bench lets you change just that gate connection. BP is the shared IF bias. The local PR diode node is named pb. These two nodes are physically distinct. The full radio and both Xschem drawings retain the VDD connection.

| FLOOR gate | FF at 1.98 V, 0.54 mV in | TT at 1.8 V, 1.7 mV in | TT at 1.8 V, 5.4 mV in | TT attack | TT recovery |
|---|---:|---:|---:|---:|---:|
| Supply VDD | 7.9 mV | 55.6 mV | 56.1 mV | 2.6 ms | 10.2 ms |
| Shared bias BP | 47.9 mV | 126.7 mV | 56.4 mV | 3.2 ms | 10.2 ms |
| Local replica pb | 47.9 mV | 125.5 mV | 56.0 mV | 3.0 ms | 10.2 ms |

The carrier readings use 4–6 ms of each AM transient. Lowering the floor restores gain at high supply but delays the response at 1.7 mV. The 5.4 mV step alone would miss that behavior. Both alternatives still exceed 5% envelope harmonics at −20 °C. Next, test an intermediate bias that tracks the booster operating point and verify it at intermediate levels before changing the full schematic.
