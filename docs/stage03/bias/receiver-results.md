# Completed Stage 03d receiver measurements

Only completed runs are listed. **Selected circuit: `receiver_link100p`, with CLINK=100 pF.** The `receiver` folder preserves the initial 100 nF-link candidate, whose slow startup led to this correction. Do not combine the two variants into one qualification count. All use the physical Xschem circuit and a controlled test LO. No physical LO, noise, mismatch, AGC, antenna tracking or extracted layout is qualified.

THD2..5 applies to single-tone reception. The harmonic-bin ratio in multi-station tests may include other stations and intermodulation. A clean no-input deterministic result is not a noise-floor measurement.

| Variant / case / profile | Tone (Hz) | Audio peak (mV) | Harmonic ratio (%) | Supply (µA) | Functional screen |
|---|---:|---:|---:|---:|---|
| [receiver/ff_high_hot/quick.json](receiver/ff_high_hot/quick.json) | 1000 | 3.66643 | 0.4058 | 488.46 | pass |
| [receiver/lo_off/audit.json](receiver/lo_off/audit.json) | 1000 | 0.00000 | — | 398.36 | pass |
| [receiver/load_10k/quick.json](receiver/load_10k/quick.json) | 1000 | 3.66150 | 0.3089 | 390.52 | pass |
| [receiver/nominal/accurate.json](receiver/nominal/accurate.json) | 1000 | 3.83083 | 0.2741 | 390.51 | pass |
| [receiver/nominal/audit.json](receiver/nominal/audit.json) | 1000 | 3.83106 | 0.2537 | 390.51 | pass |
| [receiver/nominal/quick.json](receiver/nominal/quick.json) | 1000 | 3.83553 | 0.5469 | 390.53 | pass |
| [receiver/ss_low_cold/accurate.json](receiver/ss_low_cold/accurate.json) | 1000 | 3.34809 | 0.8583 | 317.65 | pass |
| [receiver/ss_low_cold/audit.json](receiver/ss_low_cold/audit.json) | 1000 | 3.35057 | 0.8649 | 317.65 | pass |
| [receiver/ss_low_cold/quick.json](receiver/ss_low_cold/quick.json) | 1000 | 3.34162 | 0.7347 | 317.66 | pass |
| [receiver/three_high/quick.json](receiver/three_high/quick.json) | 3500 | 3.30918 | 0.1931 | 390.52 | pass |
| [receiver/three_low_4k/quick.json](receiver/three_low_4k/quick.json) | 4000 | 3.10336 | 3.2214 | 390.52 | pass |
| [receiver/three_wanted/quick.json](receiver/three_wanted/quick.json) | 1000 | 3.82264 | 0.2268 | 390.53 | pass |
| [receiver_link100p/ff_high_hot/quick.json](receiver_link100p/ff_high_hot/quick.json) | 1000 | 3.47373 | 0.5346 | 488.74 | pass |
| [receiver_link100p/lo_off/audit.json](receiver_link100p/lo_off/audit.json) | 1000 | 0.00000 | — | 398.36 | pass |
| [receiver_link100p/load_10k/quick.json](receiver_link100p/load_10k/quick.json) | 1000 | 3.48423 | 0.2942 | 390.63 | pass |
| [receiver_link100p/nominal/accurate.json](receiver_link100p/nominal/accurate.json) | 1000 | 3.63821 | 0.2415 | 390.61 | pass |
| [receiver_link100p/nominal/audit.json](receiver_link100p/nominal/audit.json) | 1000 | 3.63846 | 0.2314 | 390.61 | pass |
| [receiver_link100p/nominal/quick.json](receiver_link100p/nominal/quick.json) | 1000 | 3.64498 | 0.6057 | 390.63 | pass |
| [receiver_link100p/ss_low_cold/accurate.json](receiver_link100p/ss_low_cold/accurate.json) | 1000 | 3.16384 | 1.0035 | 317.67 | pass |
| [receiver_link100p/ss_low_cold/audit.json](receiver_link100p/ss_low_cold/audit.json) | 1000 | 3.16721 | 0.9852 | 317.67 | pass |
| [receiver_link100p/three_high/quick.json](receiver_link100p/three_high/quick.json) | 3500 | 3.14274 | 0.2201 | 390.63 | pass |
| [receiver_link100p/three_low_4k/quick.json](receiver_link100p/three_low_4k/quick.json) | 4000 | 2.94924 | 3.2214 | 390.63 | pass |
| [receiver_link100p/three_wanted/quick.json](receiver_link100p/three_wanted/quick.json) | 1000 | 3.63992 | 0.2645 | 390.63 | pass |

Screens: single-tone audio >100 µV peak and THD2..5 <5%; three-station selected audio >100 µV and >20 dB above each other station-tone bin; no-RF/LO-off every 500 Hz bin from 500 Hz through 20 kHz <1 µV. FFT/projection consistency is also required. These are project screens, not receiver standards.

Numerical repeat comparisons: <0.15 dB change in audio/mixer/IF amplitude and <0.2 percentage points in harmonic ratio. Quick: reltol=1e-3, 20 ns max step. Audit: reltol=1e-4, vntol=1e-7, abstol=1e-13, chgtol=1e-14, 10 ns max step. Accurate: reltol=3e-5, vntol=3e-8, abstol=3e-14, chgtol=1e-14, 5 ns max step. These three profiles observe the same 2 ms after 0.5 ms. Precision/fine use stricter tolerances; fine also changes step/settling. Interrupted stricter trials do not count as completed checks.

- receiver/nominal_quick_vs_audit: `{"audio_peak_v_difference_db": 0.01014278686266987, "mixer_if_peak_v_difference_db": 0.041039738254800694, "filtered_if_peak_v_difference_db": 0.020557729768757253, "harmonic_ratio_difference_percentage_points": 0.2931878933613553, "pass": false}`

- receiver/nominal_audit_vs_accurate: `{"audio_peak_v_difference_db": 0.000522494127050328, "mixer_if_peak_v_difference_db": 0.0026281369394427576, "filtered_if_peak_v_difference_db": 0.002205654460510263, "harmonic_ratio_difference_percentage_points": 0.020372824951414237, "pass": true}`

- receiver/ss_low_cold_quick_vs_audit: `{"audio_peak_v_difference_db": 0.023219404503384968, "mixer_if_peak_v_difference_db": 0.026406541833631433, "filtered_if_peak_v_difference_db": 0.0014939257913880344, "harmonic_ratio_difference_percentage_points": 0.1301683407670856, "pass": true}`

- receiver/ss_low_cold_audit_vs_accurate: `{"audio_peak_v_difference_db": 0.00641633711440779, "mixer_if_peak_v_difference_db": 0.005110672188206215, "filtered_if_peak_v_difference_db": 0.00602680782547791, "harmonic_ratio_difference_percentage_points": 0.00657487670237944, "pass": true}`

- receiver_link100p/nominal_quick_vs_audit: `{"audio_peak_v_difference_db": 0.015553831091275245, "mixer_if_peak_v_difference_db": 0.002668342046136163, "filtered_if_peak_v_difference_db": 0.010029502808557645, "harmonic_ratio_difference_percentage_points": 0.3743178119062564, "pass": false}`

- receiver_link100p/nominal_audit_vs_accurate: `{"audio_peak_v_difference_db": 0.0006129469813379415, "mixer_if_peak_v_difference_db": 0.0023268919161397675, "filtered_if_peak_v_difference_db": 0.002047501316298544, "harmonic_ratio_difference_percentage_points": 0.01007706219768073, "pass": true}`

- receiver_link100p/ss_low_cold_audit_vs_accurate: `{"audio_peak_v_difference_db": 0.009234659455102979, "mixer_if_peak_v_difference_db": 0.005315962321036455, "filtered_if_peak_v_difference_db": 0.006028760012135918, "harmonic_ratio_difference_percentage_points": 0.018306677382452285, "pass": true}`
