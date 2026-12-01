# Stage 03 recorded measurements

These are schematic-level simulations using pinned SKY130 MOS and physical passive models. They are not silicon measurements. Missing cases are not implied to pass. The functional screens below are chosen project checks, not AM receiver standards.

| Case / profile | Audio bin (Hz) | Audio (mV peak) | Audio DC (V) | Harmonics 2–5 (%) | Supply (µA) | Screen |
|---|---:|---:|---:|---:|---:|---|
| [no_rf_sparse/quick](results/no_rf_sparse/quick.json) | 1000 | 0.0094 | 0.7070 | 157.733 | 343.1 | **FAIL** |
| [no_rf_wanted/gear](results/no_rf_wanted/gear.json) | 1000 | 0.0391 | 0.7075 | 147.830 | 347.5 | **FAIL** |
| [no_rf_wanted/quick](results/no_rf_wanted/quick.json) | 1000 | 52.6982 | 0.8296 | 38.496 | 460.8 | **FAIL**; FFT/fit disagree |
| [screens/ff_hot/quick](results/screens/ff_hot/quick.json) | 1000 | 16.1779 | 0.7376 | 1.517 | 422.5 | pass |
| [screens/load_10k/quick](results/screens/load_10k/quick.json) | 1000 | 7.5832 | 0.6902 | 0.809 | 335.6 | pass |
| [screens/ss_cold/quick](results/screens/ss_cold/quick.json) | 1000 | 0.6500 | 0.7088 | 1.168 | 279.7 | pass |
| [screens/vdd_high/quick](results/screens/vdd_high/quick.json) | 1000 | 18.5441 | 0.7744 | 1.634 | 383.6 | pass |
| [screens/vdd_low/quick](results/screens/vdd_low/quick.json) | 1000 | 1.8133 | 0.6799 | 4.994 | 295.1 | pass |
| [single_wanted/quick](results/single_wanted/quick.json) | 1000 | 7.9514 | 0.7213 | 0.619 | 335.6 | pass |
| [single_wanted/reference](results/single_wanted/reference.json) | 1000 | 7.9405 | 0.7213 | 0.646 | 335.5 | pass |
| [three_high/quick](results/three_high/quick.json) | 3500 | 6.9171 | 0.7213 | 0.178 | 335.6 | pass |
| [three_low_4k/quick](results/three_low_4k/quick.json) | 4000 | 6.4896 | 0.7213 | 2.878 | 335.6 | pass |
| [three_wanted/quick](results/three_wanted/quick.json) | 1000 | 7.9295 | 0.7213 | 0.450 | 335.6 | pass |

The harmonic ratio is THD2..5 only for single-tone reception. With several stations present, harmonics and other tones can share bins. Without RF or LO it is merely a ratio of residual bins, **not distortion of a recovered tone**. The no-input screen examines all 500–20,000 Hz bins, not just 1 kHz. FFT/fit agreement checks analysis consistency; it does not establish circuit or numerical convergence.

## Numerical comparisons

Quick uses a 20 ns maximum timestep and a 0.5 ms settling interval. Reference uses 5 ns and 1 ms, followed by the same 2 ms analysis window. Precision uses the quick timing with reltol=1e-5, vntol=1e-8, abstol=1e-14 and chgtol=1e-16. Gear diagnostic profiles change the integration method. Actual ngspice timesteps are adaptive. Comparison limits are <0.15 dB change in audio/mixer/IF amplitudes and <0.2 percentage points change in the harmonic ratio.

- **nominal_quick_vs_reference**: {"audio_peak_v_difference_db": 0.01185073838429881, "mixer_if_peak_v_difference_db": 0.013704922139079928, "filtered_if_peak_v_difference_db": 0.04914631093434339, "harmonic_ratio_difference_percentage_points": 0.026790762092944176, "pass": true}

## Interpretation and limits

At nominal settings the output is about 8 mV peak. The 1.89 V supply screen gives approximately 1.6% THD2..5, compared with about 14.6% in the recorded Stage 02 circuit. The 10 kΩ audio-load screen retains its bias and produces approximately 7.6 mV peak. These improvements cost supply current: nominal Stage 03 is about 336 µA, versus about 84 µA for Stage 02.

Gain is still not controlled across supply/process. The slow/cold screen produces about 0.65 mV peak, versus 16.2 mV at fast/hot. The 1.71 V supply case is marginal at approximately 5% THD. These are reasons to retain an explicit gain/dynamic-range task; the circuit has no AGC. The MOS corner screens retain typical R/C and zero mismatch.

The three-station tests use equal carrier amplitudes of 30 µV peak. Their unwanted recovered tone bins are around 50 dB or more below the selected tone. This does not certify adjacent-channel rejection for arbitrarily strong stations, and does not include thermal/flicker noise.

The no-RF default KLU/trapezoidal run exhibited a nonstationary bias jump and invalid FFT/fit agreement. SPARSE/trapezoidal and KLU/Gear remove the large jump but leave smaller deterministic residuals. Preserve these failed diagnostic results; do not interpret their 1 kHz bins as a real received tone. See the linked precision controls and [validation status](validation.md) for the current disposition.

The 10 kΩ load is after the modeled 500 Ω analog path. The audio output is for an external amplifier, not a speaker. [Buffer-only checks](results/audio_buffer_validation.json) cover DC tracking, phase margin and input steps under different loads; they do not simulate dynamically switched loads.

Each JSON contains the complete settings, model provenance and runtime. Runtime describes this host and its concurrent workload, not a VM guarantee. [Selective-vector verification](results/save_validation.json) confirms identical short-run traces when ngspice saves only measurement vectors; this reduces storage/memory, not transistor calculation complexity. `--reuse` avoids identical completed reruns.

See [design and area](design.md) and [reproduction commands](running.md).
