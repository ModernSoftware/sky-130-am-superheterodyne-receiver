# Detector and capacitor-area rework

This directory records the follow-up to the failed Stage 03 supply/cold tests. **Stage 03c, retaining linear IF isolation, is the preferred candidate. PR #3 remains a draft: the combined slow-MOS / −20 °C / 1.71 V corner fails at 30 µV RF. The completed validation and its limits are recorded below.** Open `xschem/receiver_stage03c_tb.sch`; preparation commands are in [running.md](running.md).

- [Validation decision and numerical limits](validation.md)
- [All completed Stage 03c receiver results](isolated_receiver_results.md)
- [Detector mechanism, capacitor/pin accounting and area](design.md)
- [Numerical comparisons](numerical_comparisons.json)
- [Remaining gain/bias problem and next design gate](next-step.md)
- [Direct-path comparison, including its failure](receiver_results.md)

![Preferred candidate with three external IF cans](schematics_isolated/receiver_board.svg)

## What changed

The controlled 455 kHz experiment separates the detector from upstream gain changes. With a 6 mV peak carrier and 50% modulation, the original detector produces about 14.68% THD2..5; an ideal complementary carrier diagnostic reduces this to 0.132%. This implicates carrier drive and its loading of the signal path at that operating point. Ideal carrier sources are test fixtures, not proposed silicon.

The physical alternative holds one switch-quad control at VDD and drives the other from the second, restored limiter output. The weak first limiter output no longer drives the quad. This is asymmetric current steering with lower conversion gain, not a conventional complementary hard-switched multiplier. The whole-chain results below define the tested limits. No ideal active devices or new package pins are introduced.

- `receiver_stage03b_tb.sch`: direct IF input to the detector; isolation amplifier removed.
- `receiver_stage03c_tb.sch`: retains the original linear isolation inverter and its feedback resistors.
- Both use an **external 10 nF RF coupling capacitor before io_a0**, with bias supplied internally through the existing gate resistor. This replaces the internal 10 pF coupling capacitor without a new pin.
- Both reduce the two audio-filter capacitors from 8 pF each to 4 pF and increase their resistors from 1 MΩ to 2 MΩ. Equal nominal RC products do not guarantee equal loaded responses; each complete circuit is simulated.
- Limiter coupling stays at 4 pF. A 1 pF trial produced 8.15% nominal distortion and was rejected.
- The simple biased MOS envelope candidate remained around 12–14% distortion at the tested amplitudes. That candidate is not selected; this is not a claim that all MOS envelope architectures fail.

Stage 03b contains **53 pF**, versus 71 pF previously. Its planning estimate is 54,592 µm²; Stage 03c adds the isolation devices. Four tiles remain the planning target, subject to actual layout. The external IF cans, six analog RC path models, buffer and test LO remain present. The antenna preselector and physical LO are not implemented here.

## Completed evidence

At 30 µV peak RF, 50% modulation and 1 kHz audio:

| Condition | Previous Stage 03 THD2..5 | Preferred Stage 03c THD2..5 |
|---|---:|---:|
| Typical, 1.8 V, 27 °C | 0.777% | 0.373% quick / 0.181% strict |
| Typical, 1.71 V, 27 °C | 12.82% | 3.236% quick / 2.995% strict |
| Typical, 1.89 V, 27 °C | 1.32% | 0.868% |
| Slow MOS, 1.8 V, −20 °C | 15.92% | 0.490% |

**A broader combined-corner test still fails:** slow MOS, −20 °C and 1.71 V produce about 22 µV peak audio and 41–42% THD2..5 in quick/finer-timestep runs at the same 30 µV RF input. [Measured gain breakdown](gain_breakdown.md) and [DC current/gm measurements](quiescent_bias.md) locate substantial upstream IF-gain loss.

All four initial Stage 03c distortion screens pass. Stage 03b without isolation produced 5.082% at low supply and is not selected. Stage 03c has 53 pF of on-chip capacitance and a 55,556 µm² planning estimate, leaving about 19,594 µm² within the existing four-tile planning rectangle. Actual layout fit is unproven.

Nominal audio drops from 5.31 to 2.64 mV peak; nominal supply current remains about 361 µA. Supply/process-dependent gain remains unresolved. This is a distortion/area improvement, not a gain-regulated receiver.

![Controlled detector comparison](detector_comparison.svg)

These improvements do not establish a minimum detectable RF signal, gain regulation, noise performance or full PVT coverage. Typical R/C and zero mismatch are used in MOS corner tests. Supply/process still strongly affect gain. Fixed-IF trials at 2 mV also expose a weak-carrier distortion limit.

## Files and reproduction

- [Focused detector results](detector/): every accepted simulation has full settings, solver/model provenance, source fingerprint and runtime.
- [Direct full receiver](receiver/), [isolated full receiver](isolated_receiver/).
- [Preferred area estimate](area_isolated.json) and [device inventory](device_inventory_isolated.csv).
- [Preferred wired schematics](schematics_isolated/).
- [Running instructions](running.md).

The first unseeded supply/envelope probes encountered DC operating-point arithmetic errors in the nonlinear resistor model and are not accepted measurements. Successful versions add `.nodeset` initial guesses for the DC Newton solve; they still solve the operating point and do not use `uic` or force the transient waveform. An earlier full-chain no-RF probe of the unselected large-capacitor prototype was interrupted and supplies no pass. The direct-path full precision probes were also stopped after the direct candidate failed its low-supply screen and the isolated candidate was selected; they supply no pass. The completed Stage 03c controls must be judged independently.

THD here includes harmonics 2–5 only. Three-station tests use 20 kHz spacing, not the 9/10 kHz broadcast-channel plan. Negative controls test deterministic simulation activity, not thermal/flicker noise. There is no physical layout, extraction, mismatch/noise signoff or speaker driver.
