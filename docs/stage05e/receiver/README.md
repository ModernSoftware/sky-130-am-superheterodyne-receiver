# Stage 05E · Revised gain control in the full receiver

[Run or listen](running.md) · [Open the board](../../../xschem/receiver_stage05e_tb.sch) · [Inspect the IF chain](../../../xschem/receiver_if_s5e.sch) · [AGC transistors](../../../xschem/agc_s5e.sch) · [All measurements](measurements)

**The revised AGC works in the full receiver.** With the 05C board components, 12 of 16 test cases meet the final targets. A strong station at room temperature falls below 5% audio distortion after settling. The same station at −20 °C finishes at 5.28%. The other three misses involve a stronger neighbor 9 kHz away. The [optional two-capacitor change](#a-two-capacitor-board-experiment) brings cold audio down to **4.65%** in a separate full-radio simulation. The receiver remains at schematic verification.

## From the antenna to the detector

The full radio uses the exact [AGC cell from the short bench](../README.md) inside IC1 → XCORE → XIF → XAGC. The three IF transformers, loaded audio pad, board filter and tuned RF and LO networks stay in place. A netlist regression compares the entire radio to [05D](../../stage05d/README.md) after renaming the hierarchy and substituting this cell. It also compares the cell to the isolated bench. Six analog connections are still sufficient.

The input to the booster now comes from the mixer and loaded 455 kHz network. The detector receives the regulated signal at `isolated`. The AGC senses this node and changes the feedback around the first booster. The loop cannot change the EMF at the antenna. The short bench's `v(amp)` source and test leakage current are absent from the radio.

![Strong station through the IF chain, AGC control and filtered output](strong.svg)

The amber and green regions show two measurements of **the same transient**. The IF plots show peak-to-peak swing in 10 µs buckets. The tables use peak spectral amplitude. The audio trace subtracts the mean of the last 2 ms so that earlier baseline movement stays visible.

## Wanted signal and gain control

At 1 MHz, the station carries a 1 kHz tone with 50% modulation. The three EMF levels span 40 dB. All three runs use DX gain, TT, 1.8 V and 27 °C. The [05D reference](../../stage05d/receiver.json) uses the same pinned models for the original window.

| Peak EMF | Window (ms) | Filtered tone (mV peak) | Filtered H2–H5 | 05D H2–H5 |
|---|---|---:|---:|---:|
| [0.06 µV](measurements/weak.json) | 1.5–3.5 | 0.305 | 0.91% | 1.16% |
| [0.6 µV](measurements/nominal.json) | 1.5–3.5 | 4.215 | 0.39% | 0.55% |
| [6 µV](measurements/strong.json) | 1.5–3.5 | 6.901 | 6.24% | 6.56% |
| Same 05E transient | 4.5–6.5 | 6.503 | 3.42% | [3.93%](../strong_settled.json) |
| Same 05E transient | 5.5–7.5 | 6.476 | 3.30% | [3.82%](../strong_settled.json) |

The late 05D reference used the installed PDK and a different simulator build. Treat the late cross-version comparison as indicative. The new strong run shows control drift declining from +5.08 to +0.27 mV/ms within one simulation. The weak result establishes a deterministic tone in this stimulus. Noise-limited sensitivity still needs measurement.

### Where the distortion appears

| 6 µV, 5.5–7.5 ms | IF_OUT carrier | IF_OUT envelope H2–H5 | Isolated carrier | Isolated envelope H2–H5 | Audio pad H2–H5 | Filtered H2–H5 |
|---|---:|---:|---:|---:|---:|---:|
| 27 °C | 2.826 mV | 0.17% | 55.78 mV | 3.14% | 2.95% | 3.30% |
| [−20 °C](measurements/cold_strong.json) | 3.386 mV | 0.27% | 60.24 mV | 5.04% | 4.82% | 5.28% |

The [cold waveform](cold_strong.svg) shows a stable-looking envelope. Yet the final filtered H2–H5 is 5.28% after 5.30% in the preceding, overlapping window. The control drift is only +0.02 mV/ms. Simply extending the simulation looks unlikely to recover the missing margin.

The isolated cold bench used 5.4 mV as the carrier setting and measured 3.62% envelope H2–H5. Setting the isolated source to [3.386 mV](cold_level.json) gives 4.52%. This additional control uses a 455 kHz ideal source with 50% modulation at 1 kHz, the ordinary 4–6 ms bench window and no detector. The actual cold receiver drives the chain at about 453.884 kHz with different loading. The lower drive explains part of the discrepancy. The full circuit adds other differences.

The envelope measurement translates the IF at the **measured** LO minus the RF carrier to baseband and retains ±10 kHz, matching the isolated bench bandwidth. It is a diagnostic for single-station 1 kHz runs. The receiver screen uses the actual filtered audio. A differential change between these figures includes the effects of modulation transfer, detection and filtering. It cannot identify a single transistor as the cause.

## Station separation

The dial stays at 1 MHz. The other station carries a 3.5 kHz tone. The first margin below compares carriers at IF_OUT, just before the controlled booster. The last two margins compare the wanted 1 kHz audio tone with the largest other line from 500 Hz through 20 kHz. Positive is better.

![Output margins at equal and unequal carrier levels](neighbors.svg)

| Neighbor offset | EMF advantage | IF margin | Pad margin | Filtered margin | Largest residual | Target |
|---|---:|---:|---:|---:|---:|---|
| [−10 kHz](measurements/minus10.json) | 0 dB | 23.58 dB | 19.56 dB | 42.43 dB | 3.5 kHz | Pass |
| [−9 kHz](measurements/minus9.json) | 0 dB | 20.70 dB | 16.04 dB | 32.74 dB | 5.5 kHz | Pass |
| [+9 kHz](measurements/plus9.json) | 0 dB | 20.30 dB | 15.74 dB | 32.44 dB | 5.5 kHz | Pass |
| [+10 kHz](measurements/plus10.json) | 0 dB | 23.24 dB | 19.20 dB | 42.03 dB | 3.5 kHz | Pass |
| [+9 kHz](measurements/mid9.json) | +10 dB | 10.31 dB | 5.69 dB | 16.81 dB | 3.5 kHz | Miss |
| [−9 kHz](measurements/hot_minus9.json) | +20 dB | 0.73 dB | −4.46 dB | −6.82 dB | 3.5 kHz | Miss |
| [+9 kHz](measurements/hot9.json) | +20 dB | 0.32 dB | −5.38 dB | −7.75 dB | 3.5 kHz | Miss |
| [+20 kHz](measurements/blocker.json) | +20 dB | 25.31 dB | 24.74 dB | 47.62 dB | 3.5 kHz | Pass |

With equal signals at +9 kHz the strongest residual is 5.5 kHz, consistent with the spacing minus the neighbor's 3.5 kHz modulation. The neighbor's 3.5 kHz tone itself is 36.90 dB down. The 5.5 kHz component sets the smaller 32.44 dB margin. Compare the actual [equal-level spectrum](plus9.svg) with the [+20 dB spectrum](hot9.svg).

At +9 kHz with a 20 dB stronger neighbor, the desired and unwanted IF carriers reach the booster at **0.540 and 0.520 mV peak**. Both arrive within a fraction of a dB of each other. The filtered 3.5 kHz line is 5.575 mV against 2.285 mV at 1 kHz. Reducing shared gain affects both carriers. Further audio filtering would also cut wanted program material near 3.5 kHz. These measurements point to greater selectivity **before detection**. The control voltage is still moving in this short interference test.

In the separate [three-station scene](measurements/three_low.json), tuning to 980 kHz recovers the 4 kHz tone at 2.951 mV peak. The strongest residual is 47.27 dB down.

## Operating points and physical implementation

Three additional nominal-strength runs keep the same tuning capacitors. Each passes the final receiver screen.

| MOS, supply, temperature | Mean LO error | Filtered tone | H2–H5 |
|---|---:|---:|---:|
| [TT, 1.8 V, 85 °C](measurements/hot.json) | +652 Hz | 2.411 mV | 0.47% |
| [FF, 1.89 V, 27 °C](measurements/fast_high.json) | +1,094 Hz | 5.285 mV | 1.23% |
| [SS, 1.71 V, 27 °C](measurements/slow_low.json) | −2,246 Hz | 2.300 mV | 0.34% |

The nominal supply source delivers 0.590 mA on average during the measurement window, about 1.06 mW at 1.8 V. This is a simulated supply reading for the receiver deck. The external audio filter model does not budget power for a real amplifier. Among the monitored clock inverters the FF run records a peak absolute terminal difference near 1.92 V. Review device stresses across the complete circuit and extracted wiring before selecting a supply range.

The hierarchical inventory gives 70.5 pF on chip and a planning estimate of **71,033 µm²**, including the revised AGC. That leaves **4,117 µm²** against the project's four-tile planning rectangle of 75,150 µm². The estimate uses the earlier geometry and routing allowances. Only placement, guard rings, matching, actual routing, extraction and verification can establish fit.

## How to interpret the results

- **Single station.** Require a stable oscillator within 5 kHz of target, a selected tone above 100 µV peak, numerical agreement within 1%, and H2–H5 below 5%. The percentage is the root sum of squares of harmonics two through five divided by the fundamental. This excludes noise.
- **Multiple stations.** Require the oscillator and tone checks plus more than 20 dB over every other measured bin. For adjacent channels, the review also checks the 05C design targets of 30 dB at ±9 kHz and 35 dB at ±10 kHz. The table distinguishes the ordinary screen from those targets.
- **Timing.** Standard runs cover 0–3.5 ms. The main measurement uses 1.5–3.5 ms. Strong runs cover 0–7.5 ms and retain that early measurement in `reference_window`. The final 2 ms set the result. `original_window` always ends 1 ms before the end of the run and overlaps the final interval. The normalized 500 Hz grid resolves the chosen tones and beats. Slow fades and broadband reception need separate experiments.
- **Models.** ngspice 44.2 with the pinned upstream SKY130 models at `f62031a1be9aefe902d6d54cddd6f59b57627436`, typical modeled passives and zero mismatch. The −9 kHz, +20 dB run used the generated Xschem GUI deck under batch ngspice and the GUI reader. The other runs used the batch generator. Both used a 6 ns maximum timestep. The [running guide](running.md) explains how to repeat the measurements with the installed PDK.

## A two-capacitor board experiment

The optional `--trial-filter` changes only the first audio section. CFA goes from 3.6 to 3.0 nF and CGA from 1.3 to 1.6 nF. With the **same recorded pad waveform**, the original filter replay gives 5.27% cold H2–H5 and the trial gives 4.64%. The 1 kHz level drops by 0.63 dB. The 4 kHz level drops by 1.08 dB, a further 0.46 dB relative to 1 kHz. At +9 kHz with the stronger neighbor, the 10 dB stress case still gives only 17.50 dB in replay. Repeating a 2 ms pad segment omits earlier transients and any loading change. Keep the full-radio measurements above as the baseline.

### Full receiver with the trial capacitors

Six new switched simulations include the changed load on the audio pad. Each uses the same input, oscillator settings, transistor models, passive models and measurement window as its corresponding baseline. The only parameter changes are CFA and CGA.

| Trial measurement | Tone, original → trial (mV peak) | H2–H5 or margin, original → trial | Trial screen |
|---|---:|---:|---|
| [Nominal](trial/nominal.json) | 4.215 → 3.918 | 0.39% → 0.34% | Pass |
| [6 µV, 27 °C](trial/strong.json) | 6.476 → 6.019 | 3.30% → 2.92% | Pass |
| [6 µV, −20 °C](trial/cold_strong.json) | 7.626 → 7.088 | 5.28% → 4.65% | Pass |
| [980 kHz, 4 kHz tone](trial/three_low.json) | 2.951 → 2.609 | 47.27 → 47.05 dB | Pass |
| [+9 kHz, equal](trial/plus9.json) | 4.191 → 3.896 | 32.44 → 32.48 dB | Pass |
| [+9 kHz, 10 dB stronger](trial/mid9.json) | 3.962 → 3.682 | 16.81 → 17.46 dB | Miss |

**Use the trial pair for the first bench prototype.** The settled cold result is 0.35 percentage points inside the audio limit. Modest changes in the audio passband reduce the second harmonic relative to the 1 kHz tone. The measured 4 kHz tone loses 1.07 dB and the nominal 1 kHz tone loses 0.63 dB. The default simulation retains the 05C network for reproducibility.

The change has limits. The cold IF envelope still measures 5.04% H2–H5 before detection. The early 1.5–3.5 ms filtered windows still miss at both temperatures (6.18% at 27 °C and 6.29% at −20 °C). The stronger neighbor at +9 kHz still leaks through. The full-radio trial covers only the six rows above.

### Tolerances for the trial pair and the rest of the filter

The offline review uses the measured trial pad spectra and the linear filter model to check all 256 high and low combinations of the four external resistors and four capacitors. It uses the filter output divided by its pad input to avoid applying the pad load twice. These are **fixed-input projections** with the modeled followers held constant. They do not measure production yield or feedback from a changed load.

| Resistors / capacitors | Cold H2–H5 | Equal +9 kHz margin | Filter gain at 4 kHz relative to 1 kHz |
|---|---:|---:|---:|
| ±1% / ±5% | 4.31–5.02% | 29.20–35.14 dB | −1.46 to +3.10 dB |
| ±0.1% / ±1% | 4.58–4.71% | 31.77–32.86 dB | +1.13 to +1.95 dB |

Select the tighter values or measure and sort the parts. Include amplifier input capacitance and board parasitics in the 130 pF section when checking the assembled response.

## Next experiment

The next circuit question is how much additional attenuation the IF network can deliver near ±9 kHz while keeping the ±4 kHz sidebands useful. Check mismatch, alignment, noise, sustained fades, leakage and layout area before committing the core to silicon.
