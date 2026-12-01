# Stage 03 recorded measurements

These are schematic-level simulations using pinned SKY130 MOS and physical passive models. They are not silicon measurements. Missing cases are not implied to pass. The functional screens below are chosen project checks, not AM receiver standards.

| Case / profile | Audio bin (Hz) | Audio (mV peak) | Audio DC (V) | Harmonics 2–5 (%) | Supply (µA) | Screen |
|---|---:|---:|---:|---:|---:|---|

The harmonic ratio is THD2..5 only for single-tone reception. With several stations present, harmonics and other tones can share bins. Without RF or LO it is merely a ratio of residual bins, **not distortion of a recovered tone**. The no-input screen examines all 500–20,000 Hz bins, not just 1 kHz. FFT/fit agreement checks analysis consistency; it does not establish circuit or numerical convergence.

## Numerical comparisons

Quick uses a 20 ns maximum timestep and a 0.5 ms settling interval. Reference uses 5 ns and 1 ms, followed by the same 2 ms analysis window. Precision uses the quick timing with reltol=1e-5, vntol=1e-8, abstol=1e-14 and chgtol=1e-16. Gear diagnostic profiles change the integration method. Actual ngspice timesteps are adaptive. Comparison limits are <0.15 dB change in audio/mixer/IF amplitudes and <0.2 percentage points change in the harmonic ratio.

## Interpretation and limits

The current schematic includes linear-path isolation and uses the two limiter phases directly. The earlier unisolated circuit and its failed no-input traces are retained under [diagnostics](diagnostics/README.md); do not mix those operating-point numbers with this table.

Gain is still not regulated across supply/process. The linked screens must be interpreted individually; the design has no AGC. The MOS corner screens retain typical R/C and zero mismatch. Distortion improvement at a selected operating point does not establish sensitivity or strong-signal tolerance.

Three-station tests use equal carrier amplitudes of 30 µV peak. Their unwanted recovered tone bins measure this specific experiment, not rejection of arbitrarily strong adjacent stations. Thermal/flicker noise is not included in these transient runs.

Both revisions produced no-input residuals under loose default tolerances. The original unisolated circuit also showed activity in an isolated DC-input test at strict tolerances. The revised isolated DC-input test was quiet, but the complete receiver needs independent strict-tolerance controls. See [validation status](validation.md) for the current disposition; do not interpret a failed no-input FFT bin as a received tone.

The 10 kΩ load is after the modeled 500 Ω analog path. The audio output is for an external amplifier, not a speaker. [Buffer-only checks](results/audio_buffer_validation.json) cover DC tracking, phase margin and input steps under different loads; they do not simulate dynamically switched loads.

Each JSON contains the complete settings, model provenance and runtime. Runtime describes this host and its concurrent workload, not a VM guarantee. [Selective-vector verification](results/save_validation.json) confirms identical short-run traces when ngspice saves only measurement vectors; this reduces storage/memory, not transistor calculation complexity. `--reuse` avoids identical completed reruns.

See [design and area](design.md) and [reproduction commands](running.md).
