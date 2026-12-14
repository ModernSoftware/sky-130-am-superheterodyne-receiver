# Stage 05E · IF gain and distortion margins

[Running guide](running.md) · [Editable IF bench](../../xschem/receiver_stage05e_step_tb.sch) · [Revised AGC](../../xschem/agc_s5e.sch) · [Bench measurements](fixture.json) · [05D receiver measurement](strong_settled.json)

**The strong 05D station passes after settling.** The 05E candidate also recovers gain at high supply and improves cold distortion in the isolated IF chain. The complete receiver remains on the 05D circuit while the new cell is evaluated.

![Full 05D radio over three time windows, cold IF distortion, and isolated carrier with fast transistors](comparison.svg)

The dashed line marks the 5% limit. The left panel measures audio after the board filter. The center panel measures modulation on a 455 kHz carrier before the detector. The right panel checks gain, which a harmonic ratio alone cannot establish.

## What the long simulation settled

A single 1 MHz carrier at 6 µV peak EMF carries a 50% modulated 1 kHz tone. The nominal scene with this EMF override is the strong-station test. Conditions were TT, 1.8 V, 27 °C and DX gain.

| 05D data source | Time window (ms) | Filtered tone (mV peak) | H2–H5 | Screen |
|---|---:|---:|---:|---|
| [Earlier run](../stage05d/receiver.json), pinned models | 1.5–3.5 | 6.8611 | 6.56% | Fail |
| [Extended run](strong_settled.json), installed library | 4.5–6.5 | 6.4251 | 3.93% | Pass |
| Same extended run | 5.5–7.5 | 6.3974 | 3.82% | Pass |

The final pad measurement was 5.777 mV peak and 3.45% H2–H5. The final filtered second harmonic was 243 µV peak and accounts for most of the residual. The AGC control change fell from +3.93 to +0.19 mV/ms across the two runs. This is consistent with the loop settling. The later windows overlap by 1 ms, and model packaging and simulator builds differ between the original and extended runs. The early overload still matters during tuning and fades.

The extended batch run completed 7.5 ms with 1,026,207 rows in ngspice 44. The submitted batch deck passed the 05D netlist comparison. The saved JSON includes the simulator and model identifiers. The review recomputes H2–H5 from the saved 500 Hz bins. No raw time trace is required for that check. Both other stations were off, so this run says nothing about the stronger neighbor at +9 kHz.

## Circuit changes

The [05D bench](../stage05d/README.md) supplies the same two boosters, isolation buffer, current reference and feedback network. The new AGC keeps the same six internal terminals and the same 12 pF storage capacitor. It changes three things.

1. **Reduce the minimum control voltage.** The FLOOR gate used to sit at VDD. With fast devices at high supply, this partially turned on the feedback transistor even at nominal drive. Two PMOS devices now bias the gate below VDD. TOP is 1/4 µm and BOT is 0.5/6 µm (W/L). Both gates are grounded and both bodies connect to VDD. The resulting voltage depends on process and supply. At FF and 1.95 V, the initial control voltage falls from 1.344 V to 1.220 V.
2. **Narrow FB.** The NMOS across the first booster's feedback resistor changes from 1/3 µm to 0.5/3 µm. It needs more control voltage for the same shunt current. This motivated the low-supply tests below.
3. **Increase the bias feed.** Widen FEED from 0.42 to 0.70 µm while keeping its length at 18 µm. It supplies the reference and sink mirror. This adjustment helps the control capacitor discharge when a stray current opposes recovery.

At TT the estimated startup operating-point supply current for the isolated bench rises from 36.73 to 38.31 µA. The additional 10.54 µm² of gate area adds about 39.5 µm² under the [planning assumptions](../stage05d/area.json). Substitution in the full core would give about 71,033 µm² out of 75,150 µm². Actual fit depends on placement, matching, routing and extraction.

## Controlled comparisons

The bench applies ideal voltage drive at IF_OUT biased at 0.65 V. AM runs use 50% modulation, a 1 kHz tone and the last 2 ms of a 6 ms transient unless specified. The screen requires 45–55% depth and H2–H5 below 5%. Each value below comes from its own transistor simulation. All 20 AM cases passed for 05E, including fine-step and longer-window checks. These are selected operating points with typical passives and zero mismatch.

| Test | 05D | 05E |
|---|---:|---:|
| FF, 1.95 V, 0.54 mV in, carrier out | 11.34 mV | 43.42 mV |
| Gain loss relative to fixed at the same point (47.14 mV) | 12.38 dB | 0.71 dB |
| TT, 1.8 V, 1.7 mV in, 4–6 ms H2–H5 | 2.13% | 2.42% |
| Same level, 10–12 ms | 2.81% | 2.70% |
| TT, 1.8 V, 5.4 mV in at −20 °C | 5.32% | 3.62% |
| Same cold run with 35 ns maximum step | 5.33% | 3.63% |
| Same cold drive, 10–12 ms | 5.38% | 3.79% |
| TT, −20 °C, 1.7 mV in | 5.44% | 4.59% |
| SS, 1.62 V, −20 °C, 5.4 mV in | 4.01% | 3.04% |
| TT, 27 °C, 20 dB step gain reduction | 16.77 dB | 16.37 dB |
| Attack / recovery | 2.6 / 10.2 ms | 2.8 / 9.2 ms |

The 05E loop attacks 0.2 ms more slowly and recovers 1.0 ms faster in the standard step test. At 1.7 mV the output still changes between the early and late windows. Both step results meet the existing criteria of at least 6 dB gain reduction, attack within 5 ms and recovery within 20 ms. The new FF supply point is 1.95 V. The older 1.98 V stress result is a separate test.

The **radio_level** case takes just the measured 2.8254 mV IF carrier amplitude from the extended run and applies it to the ideal bench source. The 05E envelope H2–H5 is 2.08% versus 2.57% in 05D. Actual IF loading, modulation transfer, adjacent signals, product detection and audio filtering require the complete receiver.

## Sensitivity to control-node leakage

In two batch-only stress cases a constant current either removes charge from the 12 pF storage capacitor or supplies charge to it. The magnitude is a chosen perturbation of 100 pA, equivalent to 8.33 mV/ms on the capacitor alone. Real leakage depends on device bias, temperature and layout.

| Current at CTRL | 05D recovery | 05E recovery |
|---|---:|---:|
| 100 pA removed | 6.0 ms | 6.0 ms |
| No extra current | 10.2 ms | 9.2 ms |
| 100 pA injected | Outside the band | 19.4 ms |

With charge injected, 05E reaches the ±10% band just 0.6 ms inside the 20 ms limit. The measurement uses 0.2 ms blocks and requires at least 1 ms in band at the end of the run. A larger current or device mismatch could consume that margin. These are sensitivity checks at TT, 1.8 V and 27 °C. The ideal test current appears only in the generated stress decks.

## Small-signal noise

With the carrier removed, the bench replaces the IF stimulus by a 0.65 V DC source with unit AC excitation. It evaluates 201 points from 450 to 460 kHz. The script squares the one-sided voltage noise densities, integrates by trapezoids over frequency and takes the square root. It cross-checks the input referral against the complex AC gain magnitude at every frequency.

| Circuit | Gain at 455 kHz (V/V) | IF input noise (µV RMS) | Isolated output noise (µV RMS) |
|---|---:|---:|---:|
| Fixed | 75.32 | 6.251 | 470.87 |
| 05D | 76.03 | 6.257 | 475.75 |
| 05E | 75.71 | 6.252 | 473.37 |

With the pinned models ngspice 44.2 logged source and drain conductance resets during noise analysis. The data were finite across the full band, and the largest relative input-referral error was below 0.003%. This only checks numerical consistency. Treat the absolute noise values as estimates pending a check with the installed PDK and extracted devices.

The differences are small under this bias condition. These input values refer to IF_OUT. Comparing them directly with antenna EMF would skip the resonant gain, mixer and earlier IF network. A powered receiver noise or sensitivity claim also needs the effects of switching, frequency conversion, active gain control and detection.

## Before changing the full radio

Compare startup and settled audio on identical model builds, including the weak, strong, equal-adjacent and strong-neighbor cases. The 05D +20 dB neighbor at +9 kHz still dominates the desired audio. Both carriers see the same downstream gain. Check mismatch, control-node leakage, real IF loading and sustained fades before choosing a layout. The bench results alone cannot qualify silicon.
