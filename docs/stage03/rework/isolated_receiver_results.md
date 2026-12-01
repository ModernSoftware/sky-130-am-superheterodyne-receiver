# isolated receiver measurements

All completed cases are included. Missing cases are not passes. Project screens are engineering choices, not broadcast receiver standards.

| Case / profile | Tone (Hz) | Audio (mV peak) | DC (V) | H2–5 (%) | Current (µA) | Screen |
|---|---:|---:|---:|---:|---:|---|
| [high_supply/quick.json](isolated_receiver/high_supply/quick.json) | 1000 | 6.9484 | 0.7328 | 0.868 | 429.1 | pass |
| [lo_off_precision/precision.json](isolated_receiver/lo_off_precision/precision.json) | 1000 | 0.0000 | 0.7157 | — | 368.4 | pass |
| [load_10k/quick.json](isolated_receiver/load_10k/quick.json) | 1000 | 2.5263 | 0.6804 | 0.346 | 361.3 | pass |
| [low_supply/quick.json](isolated_receiver/low_supply/quick.json) | 1000 | 0.5051 | 0.6843 | 3.236 | 308.1 | pass |
| [nominal/quick.json](isolated_receiver/nominal/quick.json) | 1000 | 2.6419 | 0.7111 | 0.373 | 361.3 | pass |
| [ss_cold/quick.json](isolated_receiver/ss_cold/quick.json) | 1000 | 0.1996 | 0.7160 | 0.490 | 286.8 | pass |
| [three_high/quick.json](isolated_receiver/three_high/quick.json) | 3500 | 2.3368 | 0.7111 | 0.128 | 361.3 | pass |
| [three_low_4k/quick.json](isolated_receiver/three_low_4k/quick.json) | 4000 | 2.2034 | 0.7110 | 3.041 | 361.3 | pass |
| [three_wanted/quick.json](isolated_receiver/three_wanted/quick.json) | 1000 | 2.6377 | 0.7111 | 0.553 | 361.3 | pass |
| [tt_cold/quick.json](isolated_receiver/tt_cold/quick.json) | 1000 | 0.8689 | 0.7164 | 3.075 | 299.6 | pass |

H2–5 is THD only for single-tone reception. With multiple stations it can include other tones/beat products. Negative controls check all 500 Hz bins from 500 Hz to 20 kHz below 1 µV peak; their harmonic ratios do not describe a recovered tone. FFT/fit agreement checks measurement consistency, not timestep convergence.

Typical R/C and zero mismatch are used at all MOS process corners. No transient thermal/flicker noise is simulated.
