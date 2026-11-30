# Stage 02 measured results

The SKY130 MOS mixer converts RF to the existing 455 kHz IF chain and recovers the selected audio tone. This demonstrates a useful **controlled operating point**, not a complete receiver specification. The real oscillator, RF preselector, gain control, bias hardening and physical passive implementation remain open.

## Nominal single-station result

At TT, 27 °C, 1.8 V, with a 30 µV-peak 1 MHz RF carrier, 50% modulation at 1 kHz, and a 1.455 MHz controlled LO:

| Measurement | Result, reference profile |
|---|---:|
| Loaded mixer 455 kHz amplitude | 66.602 µV peak |
| Loaded mixer voltage conversion | 6.928 dB |
| Filtered IF carrier | 577.540 µV peak |
| Recovered 1 kHz audio | 41.511 mV peak |
| Audio DC bias, 100 kΩ load | 1.4709 V |
| Audio harmonics 2–5 / fundamental (THD estimate) | 1.060% |
| Average current from chip VDD source | 83.82 µA |

The current excludes power delivered by the ideal external LO generator and is not a full receiver power estimate. The harmonic ratio is a limited harmonics-2-through-5 measurement, not THD+N. Transient noise is absent. Reference results are used for the main numbers and three-station plots; the separately saved fine run checks numerical convergence and supplies the single-station plot.

## Three stations, three LO selections

All three RF carriers remain at 30 µV peak and 50% modulation. Only the LO changes.

| Selected RF (kHz) | LO (kHz) | Selected audio (kHz) | Audio (mV peak) | Other station-tone bins relative to selected tone |
|---:|---:|---:|---:|---|
| 980 | 1435 | 2.5 | 37.814 | 1 kHz: -63.0 dBc, 3.5 kHz: -74.7 dBc |
| 1000 | 1455 | 1 | 41.512 | 2.5 kHz: -66.8 dBc, 3.5 kHz: -79.1 dBc |
| 1020 | 1475 | 3.5 | 33.713 | 1 kHz: -66.4 dBc, 2.5 kHz: -72.0 dBc |

![RF, mixer and filtered IF spectra](results/three_wanted/spectra.svg)

![Recovered tone and audio spectrum](results/three_wanted/audio.svg)

Also inspect the [980 kHz station](results/three_low/audio.svg), [1020 kHz station](results/three_high/audio.svg), and [selection comparison](results/station_selection.svg). The plotted amplitudes are absolute dB relative to 1 µV peak; CSV/JSON values are peak volts. The green IF region marks 450–460 kHz for orientation, not a newly measured filter mask.

Residual audio bins include nonlinear products as well as leaked modulation. These numbers are not a guaranteed adjacent-channel rejection specification. The test has 20 kHz carrier spacing, equal-strength stations, no antenna filter and no AGC; 9/10 kHz adjacent channels and stronger blockers remain later checks. The 1 MHz selection also has 1.341 mV peak at the 20 kHz station-spacing beat (-29.8 dBc), visible as small ripples on the audio waveform. Very low other-station audio-tone bins do not mean all interference has vanished; final audio filtering also needs evaluation.

The very low apparent background in these deterministic spectra is numerical interpolation/integration residue, not simulated device noise. Only the selected spectral amplitudes have the convergence checks below; the plots do not establish a receiver noise floor or wideband spur mask.

## Controls and RF-band endpoints

| Case | Profile | Test RF (kHz) | LO (kHz) | 1 kHz audio (mV peak) |
|---|---|---:|---:|---:|
| `no_rf` | quick | 1000 | 1455 | 0.000288 |
| `lo_off` | quick | 1000 | 1455 | 0.000000 |
| `image` | quick | 1910 | 1455 | 41.322415 |
| `band_low` | quick | 530 | 985 | 41.386529 |
| `band_high` | reference | 1800 | 2255 | 41.500071 |

No-RF and LO-off cases test that the wanted tone requires both inputs. Small computed residuals are numerical residues, not measured noise floor. In the **image case**, a 1910 kHz station passes at the same 1455 kHz LO: the desired image-rejection function is missing until the antenna preselector is designed. The 530 and 1800 kHz cases show two controlled conversion points; they do not demonstrate continuous tuning or dual-gang tracking.

Functional regression: **9/9 cases pass**. Active cases require at least 5 mV recovered audio and 10 µV at the translated mixer carrier; three-station cases also require the selected tone to exceed the other station-tone bins by 20 dB. Negative controls require less than 1 µV wanted-tone output. These are modest experiment checks, not receiver-grade acceptance criteria; exact outcomes are in [functional_validation.json](results/functional_validation.json).

## Supply, process and input-level screens

These exploratory quick runs vary one condition at a time. They are not a full PVT/mismatch matrix and they do not all meet an audio-quality specification.

| Variation | Mixer IF (µV peak) | Audio (mV peak) | Harmonics 2–5 (%) | Audio DC (V) |
|---|---:|---:|---:|---:|
| `ss` | 66.87 | 16.711 | 4.72 | 1.443 |
| `ff` | 66.09 | 70.529 | 6.96 | 1.527 |
| `cold` | 75.87 | 12.842 | 5.32 | 1.436 |
| `hot` | 56.85 | 63.810 | 3.85 | 1.504 |
| `vdd_low` | 63.21 | 8.039 | 7.62 | 1.366 |
| `vdd_high` | 69.70 | 76.537 | 14.57 | 1.628 |
| `input_10u` | 22.21 | 10.123 | 7.02 | 1.418 |
| `input_60u` | 133.25 | 69.157 | 10.13 | 1.547 |
| `lo_80percent` | 66.62 | 41.467 | 1.05 | 1.471 |

`vdd_low/high` are 1.71/1.89 V; `ss/ff` are MOS process corners; `cold/hot` are −20/85 °C at TT; `input_10u/60u` change the single RF carrier; `lo_80percent` drives the LO pin to 0.8 × VDD. Exact parameters and detector swing limits are in [screens.json](results/screens.json). The approximate rail flag is diagnostic only; a false flag does not establish linearity.

**The original concern is confirmed: gain and bias need improvement before the next major integration step.** The mixer conversion is comparatively steady in these screens while the accumulated IF/detector/audio response changes significantly. This points to the inherited chain as a major limitation, but does not prove the mixer is fully robust. A weaker nominal input alone is not a fix: low detector drive can also produce distortion. Next work should address gain range, detector bias/headroom and realistic PDK passives, then preserve these tests as regressions.

The high-supply case was repeated at the finer reference timestep: harmonics 2–5 were 14.62%, versus 14.57% in the quick screen. Its numerical comparison **passed**. See [limit_confirmation.json](results/limit_confirmation.json).

## Numerical checks and runtime

Each amplitude comparison below uses the same transistor circuit and stimulus. The acceptance bounds are 0.15 dB for wanted audio/mixer-IF/filtered-IF amplitudes and 0.2 percentage points for the harmonics ratio. These are numerical consistency bounds, not receiver performance requirements.

The first 2.5 ns run with default solver tolerances reported about 1.45% distortion, disagreeing with the approximately 1.06% coarser results. Tightening the solver tolerances resolved that discrepancy; the validation threshold was not relaxed. `fine` now combines the smaller timestep with stricter tolerances, and `precision` checks those tolerances at the quick timestep. An independent Gear-method diagnostic also approaches the same result as its timestep decreases. [solver_investigation.json](results/solver_investigation.json) retains that evidence. The everyday quick profile remains a faster approximation validated for these particular stimuli.

| Case | Comparison | Largest amplitude difference (dB) | Harmonic-ratio difference (percentage points) | Result |
|---|---|---:|---:|---|
| `single_wanted` | quick vs reference | 0.01113 | 0.00178 | pass |
| `single_wanted` | reference vs fine | 0.00624 | 0.00598 | pass |
| `single_wanted` | quick vs precision | 0.00425 | 0.00180 | pass |
| `single_wanted` | quick vs later window | 0.00012 | 0.00042 | pass |
| `three_wanted` | quick vs reference | 0.01154 | 0.00509 | pass |
| `three_wanted` | quick vs later window | 0.00006 | 0.00021 | pass |
| `three_low` | quick vs reference | 0.02510 | 0.05030 | pass |
| `three_high` | quick vs reference | 0.01535 | 0.00408 | pass |
| `band_high_wanted` | quick vs reference | 0.03158 | 0.09904 | pass |

Native Xschem/ngspice GUI FFT validation: **pass**, maximum RF/mixer/IF amplitude difference 4.87211e-07 dB and audio-line difference 7.15242e-07 dB relative to the Python analysis of the same trace. Independent integration on adaptive timestamps also cross-checks the mixer/IF amplitudes; a tone fit checks audio. Unweighted fits alone are unsuitable for the tiny mixer IF in the presence of large LO feedthrough because adaptive sampling concentrates points around LO edges.

Observed nominal simulator times on the execution host: quick **27.3 s**, reference **53.9 s**, fine **200.4 s**. These are recorded run times, not a controlled machine benchmark; VM performance varies. The mixer adds LO-edge breakpoints, so Stage 01's larger speedup is not assumed. Use saved plots and `--reuse`; rerun the full validation only after material circuit/stimulus changes.

## Reproducibility and scope

The committed SPICE is generated from the actual editable hierarchy. Shared IF/detector/transformer subcircuits and original parameters are checked against Stage 01. The six pad paths and all added active devices are inside IC1. Xschem netlist comparison and the unit suite guard the schematic boundary and switching topology.

Published results use ngspice 44.2 and unmodified upstream SKY130 MOS models at `f62031a1be9aefe902d6d54cddd6f59b57627436`. JSON records the inputs, solver profile, source fingerprint, simulator/model versions and run timing. Raw traces stay in ignored local `build/stage02/`; rerun commands and model setup are in [running.md](running.md).

The R/C elements intended for silicon are still ideal placeholders. These results contain no extracted layout, Monte Carlo mismatch, transient noise, certified shuttle pad model, oscillator or RF tank tracking. They support proceeding to gain/bias hardening, not directly to tapeout.
