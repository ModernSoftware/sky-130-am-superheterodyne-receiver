# Stage 01 results

These are simulated results from the wired Xschem hierarchy, using ngspice 44.2 and the pinned SKY130 1.8 V MOS models. Nominal conditions are TT, 27 °C, 1.8 V, 100 kΩ audio load, a 100 µV-peak input carrier and 50% AM. No silicon measurements or layout signoff are implied.

**The nominal 1 kHz experiment recovers 60.87 mV peak of audio with 2.46% THD (harmonics 2–5).** The output DC level is 1.512 V. This supports proceeding with receiver development, while the operating-range results below identify work needed before tapeout.

## Design decision

**Keep this stage as a working nominal baseline, but do not freeze the detector for tapeout.** The fast-process screen gives about 26% THD, +5% supply gives about 35%, and the 200 µV input case gives about 33%. The boosted IF swing approaches the rails in these cases. Gain/bias control is the next priority before mixer integration. Numerical tests passing does not mean those analog performance cases passed.

## IF response

![IF response](results/ac.svg)

| Measurement | Result |
|---|---:|
| Gain at 455 kHz | 18.77 dB |
| Peak frequency | 454.300 kHz |
| −3 dB limits, relative to peak | 449.748–459.786 kHz |
| Total −3 dB bandwidth | 10.039 kHz |
| No-carrier DC supply current | 70.6 µA |
| Rejection at −/+9 kHz | 13.03 / 13.83 dB |
| Rejection at −/+10 kHz | 15.72 / 16.33 dB |
| Rejection at −/+20 kHz | 34.50 / 33.46 dB |

Rejection is a positive attenuation relative to the gain at 455 kHz. These values include the real detector-chain loading but do not establish RF image rejection or receiver sensitivity. The external last-tank capacitor was set to 172.3 pF for this loaded circuit.

## Recovered tones

Fine (2.5 ns maximum timestep) results are used for the four primary cases. Adjacent and blocker cases use the explicitly labeled profile.

| Case | Profile | Wanted tone | Audio peak | Harmonic ratio 2–5 | Carrier ripple / wanted audio |
|---|---|---:|---:|---:|---:|
| [single](results/single/audio.svg) | fine | 1 kHz | 60.875 mV | 2.46% | -44.3 dBc |
| [single5k](results/single5k/audio.svg) | fine | 5 kHz | 38.602 mV | 1.61% | -40.1 dBc |
| [three](results/three/audio.svg) | fine | 1 kHz | 60.843 mV | 2.46% | -44.3 dBc |
| [legacy](results/legacy/audio.svg) | fine | 5 kHz | 38.588 mV | 16.88% | -40.1 dBc |
| [adjacent](results/adjacent/audio.svg) | reference | 1 kHz | 57.714 mV | 2.47% | -44.0 dBc |
| [blocker](results/blocker/audio.svg) | reference | 1 kHz | 57.411 mV | 2.29% | -43.9 dBc |

The harmonic ratio is THD for the single-station experiments. With multiple stations, those spectral bins can also contain interference and mixing products, so it must not be interpreted as pure detector THD.

The `three` case uses 435/455/475 kHz carriers with 2.5/1/3.5 kHz modulation respectively, at equal input carrier amplitude. `adjacent` moves the outer carriers to 445/465 kHz. `blocker` keeps 435/475 kHz but makes each outer carrier ten times the wanted voltage (20 dB stronger into equal impedance). `legacy` retains 435/455/475 kHz with 10/5/10 kHz modulation; its shared 10 kHz tone cannot identify which interfering station caused a component.

| Case | 2.5 kHz unwanted tone | 3.5 kHz unwanted tone |
|---|---:|---:|
| three | -83.2 dBc | -79.0 dBc |
| adjacent | -43.4 dBc | -39.9 dBc |
| blocker | -43.8 dBc | -36.6 dBc |

These levels are relative to the recovered wanted tone. Low recovered 2.5/3.5 kHz amplitudes do not mean the output is interference-free: for example, the three-station plot contains a visible carrier-difference beat near 20 kHz. They measure these deterministic stimuli only; they are not a general adjacent-channel specification. Other unwanted products can appear at different frequencies: inspect the full plotted audio spectrum.

![Three stations at the filter input and output](results/three/if_spectrum.svg)

![Recovered audio and station tones](results/three/audio.svg)

## Modulation-frequency sweep

![Audio response and distortion](results/audio_sweep.svg)

Each point uses a separate single-carrier transient at the same carrier amplitude and modulation depth. This is an audio response measurement of the entire IF-plus-detector chain. High-frequency audio declines because its sidebands approach and leave the IF passband, as well as because of envelope/audio filtering.

## Exploratory operating-range screens

These quick-profile screens change one factor at a time, plus two combined process/voltage/temperature examples. They expose limitations; they are not a complete PVT grid or a Monte Carlo/yield study. Transformer, pad and ideal R/C model uncertainty remains.

| Screen | IF gain at 455 kHz | Audio peak | THD 2–5 | Audio DC |
|---|---:|---:|---:|---:|
| ss | 15.42 dB | 27.905 mV | 2.59% | 1.461 V |
| ff | 21.58 dB | 63.995 mV | 26.01% | 1.576 V |
| sf | 18.23 dB | 52.808 mV | 2.25% | 1.523 V |
| fs | 19.20 dB | 68.166 mV | 2.38% | 1.498 V |
| cold | 13.44 dB | 18.566 mV | 4.01% | 1.445 V |
| hot | 21.88 dB | 64.229 mV | 23.06% | 1.570 V |
| vdd_low | 13.18 dB | 15.841 mV | 4.89% | 1.377 V |
| vdd_high | 22.66 dB | 57.827 mV | 35.04% | 1.668 V |
| ss_hot_low | 15.65 dB | 27.278 mV | 2.79% | 1.392 V |
| ff_cold_high | 22.77 dB | 49.500 mV | 45.45% | 1.678 V |
| input_20u | 18.77 dB | 8.607 mV | 7.66% | 1.416 V |
| input_50u | 18.77 dB | 30.181 mV | 2.39% | 1.450 V |
| input_200u | 18.77 dB | 54.633 mV | 33.42% | 1.588 V |
| audio_load_10k | 18.77 dB | 0.000 mV | n/a: no useful output | 0.878 V |
| low_Q | 16.33 dB | 47.256 mV | 0.58% | 1.482 V |
| high_Q | 20.43 dB | 67.811 mV | 6.79% | 1.535 V |

Supply screens are 1.71/1.89 V; temperature screens are −20/85 °C. `ss_hot_low` and `ff_cold_high` combine those extremes. Input screens use 20/50/200 µV carrier peaks. `audio_load_10k` is a 10 kΩ load to ground. Q screens scale both transformer Q values to 80%/120% of nominal. See `screens.json` for exact overrides and DC operating points.

The 10 kΩ load directly to ground collapses this follower's DC bias and yields no useful audio. Its tiny fitted output is below a 1 µV reporting floor, so a harmonic ratio is not meaningful. An AC-coupled amplifier input would be a different load test; it has not been characterized here. A recovered tone alone is not enough: large distortion or strongly changed output under these screens calls for better bias/gain control and output loading design. There is no AGC. This first detector must be improved and implemented with real PDK passives before tapeout; the stage remains useful as a reproducible baseline.

Repeating the +5% supply case at the 5 ns reference timestep gives 35.07% THD, confirming that this failure is not a quick-timestep artifact. [Distorted waveform and spectrum](results/screens/vdd_high/audio.svg).

## Faster runs and numerical checks

The quick and fine runs use the same transistor circuit. Quick uses a 20 ns maximum timestep and 0.5 ms settling; fine uses 2.5 ns and 1 ms. Both analyze 2 ms. A separate same-timestep run starting at 2.5 ms checks that later complete observation windows agree. Published speedups are simulator wall times on this host, not a promise for a VirtualBox VM.

| Case | Quick time | Fine time | Speedup | Wanted-audio difference | Largest IF line difference | Later-window audio difference |
|---|---:|---:|---:|---:|---:|---:|
| single | 7.2 s | 62.9 s | 8.7× | 0.0073 dB | 0.029 dB | 0.00002 dB |
| single5k | 7.0 s | 61.3 s | 8.8× | 0.0111 dB | 0.252 dB | 0.00003 dB |
| three | 7.0 s | 62.3 s | 8.8× | 0.0073 dB | 0.204 dB | 0.00002 dB |
| legacy | 6.1 s | 62.8 s | 10.3× | 0.0089 dB | 0.310 dB | 0.00003 dB |

Acceptance limits: quick-to-fine wanted audio <0.1 dB, harmonic-ratio difference <0.2 percentage points, IF-line differences <0.5 dB; 5 ns reference-to-fine limits are 0.05 dB, 0.1 percentage points and 0.05 dB respectively. Later quick windows must agree within 0.05 dB for wanted audio and IF lines. FFT amplitudes are independently compared with sine/cosine fits on actual simulator timestamps (<0.05 dB).

Native ngspice GUI FFT verification: **PASS**, maximum IF relative-line discrepancy 0.0003 dB and wanted-audio amplitude discrepancy 0.0000 dB. `scripts/verify_gui_fft.py` executes the same generated GUI controls with only the display commands removed.

All five structural/measurement unit tests pass, and the committed netlist matches Xschem's regenerated hierarchy. There is no extra hidden analog pin or external active detector. No layout DRC/LVS, noise, mismatch, full RF receiver or physical transformer measurement is included in these checks.

## Reproduce

See [running.md](running.md). Saved per-case JSON files retain component values, stimulus definitions, model revision and numerical checks. `numerical_validation.json`, `screens.json` and `gui_fft_validation.json` contain the comparison details. `scripts/summarize_results.py` regenerates this report from those records.
