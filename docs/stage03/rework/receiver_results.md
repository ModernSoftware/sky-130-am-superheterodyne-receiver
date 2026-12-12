# receiver measurements

All completed cases are included. Missing cases are not passes. Project screens are engineering choices, not broadcast receiver standards.

| Case / profile | Tone (Hz) | Audio (mV peak) | DC (V) | H2–5 (%) | Current (µA) | Screen |
|---|---:|---:|---:|---:|---:|---|
| [high_supply/quick.json](receiver/high_supply/quick.json) | 1000 | 9.4147 | 0.7655 | 2.115 | 383.1 | pass |
| [low_supply/quick.json](receiver/low_supply/quick.json) | 1000 | 0.9523 | 0.6869 | 5.082 | 295.1 | **FAIL** |
| [nominal/quick.json](receiver/nominal/quick.json) | 1000 | 4.0464 | 0.7232 | 0.410 | 335.3 | pass |
| [ss_cold/quick.json](receiver/ss_cold/quick.json) | 1000 | 0.3385 | 0.7170 | 0.834 | 279.8 | pass |

H2–5 is THD only for single-tone reception. With multiple stations it can include other tones/beat products. Negative controls check all 500 Hz bins from 500 Hz to 20 kHz below 1 µV peak; their harmonic ratios do not describe a recovered tone. FFT/fit agreement checks measurement consistency, not timestep convergence.

Typical R/C and zero mismatch are used at all MOS process corners. No transient thermal/flicker noise is simulated.
