# Detector and capacitor-area rework

This directory records the follow-up to the failed Stage 03 supply/cold tests. **Development checkpoint: do not merge or treat these candidates as a qualified receiver.** Completed results, including failures, remain in the linked JSON files. Long numerical controls and the isolated candidate are still being evaluated at this checkpoint.

## What changed

The controlled 455 kHz experiment separates the detector from upstream gain changes. With a 6 mV peak carrier and 50% modulation, the original detector produces about 14.68% THD2..5; an ideal complementary carrier diagnostic reduces this to 0.132%. This identifies the carrier-drive path as the main distortion source at that operating point. Ideal carrier sources are test fixtures, not proposed silicon.

The physical alternative holds one switch-quad control at VDD and drives the other from the second, restored limiter output. The weak first limiter output no longer drives the quad. This is asymmetric current steering with lower conversion gain, not a conventional complementary hard-switched multiplier. It needs whole-chain tests. No ideal active devices or new package pins are introduced.

- `receiver_stage03b_tb.sch`: direct IF input to the detector; isolation amplifier removed.
- `receiver_stage03c_tb.sch`: retains the original linear isolation inverter and its feedback resistors.
- Both use an **external 10 nF RF coupling capacitor before io_a0**, with bias supplied internally through the existing gate resistor. This replaces the internal 10 pF coupling capacitor without a new pin.
- Both reduce the two audio-filter capacitors from 8 pF each to 4 pF and increase their resistors from 1 MΩ to 2 MΩ. Equal nominal RC products do not guarantee equal loaded responses; each complete circuit is simulated.
- Limiter coupling stays at 4 pF. A 1 pF trial produced 8.15% nominal distortion and was rejected.
- The simple biased MOS envelope candidate remained around 12–14% distortion at the tested amplitudes. That candidate is not selected; this is not a claim that all MOS envelope architectures fail.

Stage 03b contains **53 pF**, versus 71 pF previously. Its planning estimate is 54,592 µm²; Stage 03c adds the isolation devices. Four tiles remain the planning target, subject to actual layout. The external IF cans, six analog RC path models, buffer and test LO remain present. The antenna preselector and physical LO are not implemented here.

## Completed evidence at this checkpoint

Stage 03b at 30 µV peak RF, 50% modulation, 1 kHz audio:

| Condition | THD2..5 | Disposition |
|---|---:|---|
| Typical, 1.8 V, 27 °C | 0.410% | Pass |
| Typical, 1.71 V, 27 °C | 5.082% | **Fail** (<5% chosen screen) |
| Typical, 1.89 V, 27 °C | 2.115% | Pass |
| Slow MOS, 1.8 V, −20 °C | 0.834% | Pass |

The original corresponding low-supply and slow/cold results were 12.82% and 15.92%. These improvements do not establish a minimum detectable RF signal, gain regulation, noise performance or full PVT coverage. Typical R/C and zero mismatch are used in MOS corner tests. Supply/process still strongly affect gain. Fixed-IF trials at 2 mV also expose a weak-carrier distortion limit.

## Files and reproduction

- [Focused detector results](detector/): every accepted simulation has full settings, solver/model provenance, source fingerprint and runtime.
- [Direct full receiver](receiver/), [isolated full receiver](isolated_receiver/).
- [Area estimate](area.json) and [device inventory](device_inventory.csv).
- [Wired schematics](schematics/).
- [Running instructions](running.md).

The first unseeded supply/envelope probes encountered DC operating-point arithmetic errors in the nonlinear resistor model and are not accepted measurements. Successful versions add `.nodeset` initial guesses for the DC Newton solve; they still solve the operating point and do not use `uic` or force the transient waveform. An earlier full-chain no-RF probe of the unselected large-capacitor prototype was interrupted and supplies no pass. The completed candidate controls must be judged independently.

THD here includes harmonics 2–5 only. Three-station tests use 20 kHz spacing, not the 9/10 kHz broadcast-channel plan. Negative controls test deterministic simulation activity, not thermal/flicker noise. There is no physical layout, extraction, mismatch/noise signoff or speaker driver.
