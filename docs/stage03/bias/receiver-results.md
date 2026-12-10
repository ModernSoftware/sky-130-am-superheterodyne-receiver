# Completed Stage 03d receiver measurements

Only completed runs are listed. All use the physical Xschem circuit and a controlled test LO. No physical LO, noise, mismatch, AGC, antenna tracking or extracted layout is qualified.

THD2..5 applies to single-tone reception. The harmonic-bin ratio in multi-station tests may include other stations and intermodulation. A clean no-input deterministic result is not a noise-floor measurement.

| Case / profile | Tone (Hz) | Audio peak (mV) | Harmonic ratio (%) | Supply (µA) | Functional screen |
|---|---:|---:|---:|---:|---|

Screens: single-tone audio >100 µV peak and THD2..5 <5%; three-station selected audio >100 µV and >20 dB above each other station-tone bin; no-RF/LO-off every 500 Hz bin from 500 Hz through 20 kHz <1 µV. FFT/projection consistency is also required. These are project screens, not receiver standards.

Numerical repeat comparisons: <0.15 dB change in audio/mixer/IF amplitude and <0.2 percentage points in harmonic ratio. Precision/fine both use strict tolerances; fine reduces maximum step to 2.5 ns and increases initial settling to 1 ms.
