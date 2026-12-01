# Stage 03 recorded measurements

These are schematic-level simulations using pinned SKY130 MOS and physical passive models. They are not silicon measurements. Missing cases are not implied to pass. The functional screens below are chosen project checks, not AM receiver standards.

| Case / profile | Audio bin (Hz) | Audio (mV peak) | Audio DC (V) | Harmonics 2–5 (%) | Supply (µA) | Screen |
|---|---:|---:|---:|---:|---:|---|
| [lo_off_precision/precision](results/lo_off_precision/precision.json) | 1000 | 0.0005 | 0.7178 | — | 368.2 | pass |
| [nominal_precision/precision](results/nominal_precision/precision.json) | 1000 | 5.3276 | 0.6980 | 0.777 | 361.1 | pass |
| [screens/load_10k/quick](results/screens/load_10k/quick.json) | 1000 | 5.0760 | 0.6680 | 0.613 | 361.1 | pass |
| [screens/ss_cold/quick](results/screens/ss_cold/quick.json) | 1000 | 3.7428 | 0.7140 | 15.922 | 286.7 | **FAIL** |
| [screens/vdd_high/quick](results/screens/vdd_high/quick.json) | 1000 | 13.5998 | 0.7107 | 1.318 | 428.7 | pass |
| [screens/vdd_low/quick](results/screens/vdd_low/quick.json) | 1000 | 1.8941 | 0.6767 | 12.824 | 308.0 | **FAIL** |
| [single_wanted/quick](results/single_wanted/quick.json) | 1000 | 5.3077 | 0.6980 | 0.777 | 361.1 | pass |
| [three_high/quick](results/three_high/quick.json) | 3500 | 4.6747 | 0.6980 | 0.707 | 361.1 | pass |
| [three_low_4k/quick](results/three_low_4k/quick.json) | 4000 | 4.4090 | 0.6980 | 3.079 | 361.1 | pass |
| [three_wanted/quick](results/three_wanted/quick.json) | 1000 | 5.3181 | 0.6980 | 0.963 | 361.1 | pass |

The harmonic ratio is THD2..5 only for single-tone reception. With several stations present, harmonics and other tones can share bins. Without RF or LO it is merely a ratio of residual bins, **not distortion of a recovered tone**. The no-input screen examines all 500–20,000 Hz bins, not just 1 kHz. FFT/fit agreement checks analysis consistency; it does not establish circuit or numerical convergence.

## Numerical comparisons

Quick uses a 20 ns maximum timestep and a 0.5 ms settling interval. Reference uses 5 ns and 1 ms, followed by the same 2 ms analysis window. Precision uses the quick timing with reltol=1e-5, vntol=1e-8, abstol=1e-14 and chgtol=1e-16. Gear diagnostic profiles change the integration method. Actual ngspice timesteps are adaptive. Comparison limits are <0.15 dB change in audio/mixer/IF amplitudes and <0.2 percentage points change in the harmonic ratio.

- **nominal_quick_vs_precision**: {"audio_peak_v_difference_db": 0.03255515017457445, "mixer_if_peak_v_difference_db": 0.009652153731099084, "filtered_if_peak_v_difference_db": 0.025646045734814972, "harmonic_ratio_difference_percentage_points": 0.00046809778471912367, "pass": true}

## Interpretation and limits

The current schematic includes linear-path isolation and uses the two limiter phases directly. The earlier unisolated circuit and its failed no-input traces are retained under [diagnostics](diagnostics/README.md); do not mix those operating-point numbers with this table.

Gain is still not regulated across supply/process. The linked screens must be interpreted individually; the design has no AGC. The MOS corner screens retain typical R/C and zero mismatch. Distortion improvement at a selected operating point does not establish sensitivity or strong-signal tolerance.

Three-station tests use equal carrier amplitudes of 30 µV peak and 20 kHz carrier spacing. They are not a 9/10 kHz adjacent-channel test. Their unwanted recovered tone bins measure this specific experiment, not rejection of arbitrarily strong adjacent stations. Thermal/flicker noise is not included in these transient runs.

Both revisions produced no-input residuals under loose default tolerances. The original unisolated circuit also showed activity in an isolated DC-input test at strict tolerances. The revised isolated DC-input test was quiet, but the complete receiver needs independent strict-tolerance controls. See [validation status](validation.md) for the current disposition; do not interpret a failed no-input FFT bin as a received tone.

The 10 kΩ load is after the modeled 500 Ω analog path. The audio output is for an external amplifier, not a speaker. [Buffer-only checks](results/audio_buffer_validation.json) cover DC tracking, phase margin and input steps under different loads; they do not simulate dynamically switched loads.

Each JSON contains the complete settings, model provenance and runtime. Runtime describes this host and its concurrent workload, not a VM guarantee. [Selective-vector verification](results/save_validation.json) confirms identical short-run traces when ngspice saves only measurement vectors; this reduces storage/memory, not transistor calculation complexity. `--reuse` avoids identical completed reruns.

See [design and area](design.md) and [reproduction commands](running.md).
