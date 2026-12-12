# Carrier gain breakdown

These measurements project the 455 kHz carrier from completed adaptive transient traces. They describe the loaded circuit at each operating point, not an isolated component gain. The applied RF carrier is 30 µV peak except where explicitly indicated.

| Case | Mixer IF (µV pk) | Filtered IF (µV pk) | Before isolation (mV pk) | At detector (mV pk) | Active IF gain | Booster gain |
|---|---:|---:|---:|---:|---:|---:|
| nominal | 66.26 | 471.30 | 26.2166 | 25.3932 | 7.11 | 55.63 |
| low_supply | 62.87 | 241.31 | 5.8883 | 5.6031 | 3.84 | 24.40 |
| high_supply | 69.43 | 759.68 | 68.7346 | 67.0997 | 10.94 | 90.48 |
| ss_cold | 76.77 | 171.92 | 1.9232 | 1.7982 | 2.24 | 11.19 |
| ss_low_cold | 72.13 | 50.59 | 0.1694 | 0.1446 | 0.70 | 3.35 |
| ss_low_cold_300u | 721.19 | 505.93 | 1.4416 | 1.2302 | 0.70 | 2.85 |

The mixer still translates the RF signal at the combined slow/cold/low-supply corner. Loss of gain in the following active IF and booster chain leaves very little carrier at the detector. Temperature-compensating only the detector would not fix that upstream gain loss. A stronger-input diagnostic checks whether the detector can recover once sufficient IF amplitude is available; it does not qualify the original 30 µV operating point.
