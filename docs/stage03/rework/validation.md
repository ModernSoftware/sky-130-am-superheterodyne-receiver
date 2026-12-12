# Rework validation decision

**Keep PR #3 as a draft. The detector/area changes are useful, but the combined slow-MOS / −20 °C / 1.71 V operating point still fails at 30 µV RF. Do not start the physical LO or final layout assuming the gain/bias gate is closed.**

The planned detector comparison, capacitor-area experiment and receiver validation have been completed. There are 23 completed Stage 03c receiver runs and four direct-path comparison runs, plus focused detector, sizing, short-waveform and DC-bias diagnostics. Earlier circuits/results remain available. See the [complete result table](isolated_receiver_results.md), [numerical comparisons](numerical_comparisons.json) and [remaining design gate](next-step.md).

## What improved

| Condition | Previously reported Stage 03 THD2..5 | Stage 03c evidence |
|---|---:|---|
| Nominal | 0.777% | 0.373% quick; 0.316% finer timestep; **0.181% strict tolerances** |
| 1.71 V, typical MOS, 27 °C | 12.82% | 3.236% quick; **2.995% strict tolerances** |
| 1.89 V, typical MOS, 27 °C | 1.32% | 0.868% quick |
| Slow MOS, −20 °C, 1.8 V | 15.92% | 0.490% quick |
| Slow MOS, −20 °C, **1.71 V** | No corresponding baseline run | **Fails: 41.85% quick, 41.27% finer timestep; only 21.7–22.1 µV peak audio** |

The last row is a newly exercised combination, not a claim that the earlier circuit passed it. The exact weak-corner distortion is not fully converged to our chosen comparison tolerance, but both runs fail by a wide margin. The DC current/gm measurements and carrier-gain breakdown independently establish substantial IF-gain loss.

All three equal-strength RF-station selections recover the intended 1 / 4 / 3.5 kHz tones and meet the chosen 20 dB separation from the other station-tone bins. The 10 kΩ load, separate TT cold/hot cases, slow-room case, and 530 kHz / 1.8 MHz RF endpoints pass their recorded screens. These tests use a controlled LO and a 50 Ω RF source, not the future antenna tank or tracking oscillator. Three-station spacing is 20 kHz, not 9/10 kHz.

## Negative controls now completed

- **No RF, strict tolerances:** the complete 2 ms observation passes the <1 µV peak screen at every 500 Hz FFT bin from 500 Hz to 20 kHz.
- **LO off, strict tolerances:** the same full-window screen passes.
- **No RF, ordinary tolerances:** fails at 1.55 µV in the largest audio bin. The result is retained. It cannot be presented as a received tone or a physical noise floor.

The strict no-RF/LO-off bins are effectively quiet in this deterministic model; thermal/flicker noise is absent. These are transients from a solved DC operating point with initially charged coupling capacitors, not a supply-ramp/startup qualification. The short 100 µs capture is retained as a startup-ring diagnostic and was not used in place of the full-window controls.

## Numerical qualification has limits

Nominal quick versus 5 ns reference passes the chosen <0.15 dB amplitude / <0.2 percentage-point harmonic-ratio comparison. Nominal quick versus strict tolerances also passes, although the harmonic-ratio difference is about 0.192 percentage points; quoting many decimal places would be misleading.

At low supply, tightening tolerances changes the harmonic ratio by **0.241 percentage points**, exceeding that comparison limit. Both functional tests remain below 5%, but ordinary settings are not qualified for precise low-supply THD. Use the strict result (~3.0%) for that claim.

At the combined failed corner, quick/reference differ by about 0.160 dB in audio and 0.581 percentage points in the harmonic ratio, also outside the comparison limits. Both establish failure of the selected operating point; an exact distortion specification is not justified. The stronger-input 300 µV diagnostic gives 3.67% THD but only 83.8 µV audio and also fails the chosen amplitude screen.

Quick is 20 ns maximum timestep with 0.5 ms settling; reference is 5 ns with 1 ms settling. Both analyze 2 ms. Precision retains quick timing and uses reltol=1e-5, vntol=1e-8, abstol=1e-14 and chgtol=1e-16. Actual timesteps are adaptive. An optional Gear performance trial was stopped without a completed result; no alternative solver speedup is claimed.

## Area, power and source checks

- On-chip capacitance: **71 → 53 pF**, with no extra analog pin. The RF coupling capacitor is external and the two audio LP capacitors are smaller. The 1 pF limiter trial was rejected.
- Planning area: **about 66,800 → 55,600 µm²**. Approximately 19,600 µm² remains against the existing four-tile planning rectangle. This is not a Magic floorplan or fit guarantee; one/two tiles are not supported by this estimate.
- Nominal audio: **5.31 → 2.64 mV peak**; supply current remains about **361 µA**. The detector change trades conversion gain for improved linearity. Output needs an external amplifier.
- **22 source/analysis checks pass.** Xschem-generated netlists agree with all three Stage 03 / 03b / 03c drawings. White-background board and internal schematics were visually checked.

MOS corner tests retain typical R/C and zero mismatch. No real LO, antenna tracking, AGC, noise/mismatch qualification, complete terminal-stress sweep, Magic layout, DRC/LVS or extraction has been completed. The next work is bias-controlled IF gain while preserving the high-impedance tuned-node interfaces, as detailed in [next-step.md](next-step.md).
