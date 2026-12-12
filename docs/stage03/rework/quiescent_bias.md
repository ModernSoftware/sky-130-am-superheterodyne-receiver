# Quiescent bias diagnosis

DC operating points with no RF and the test LO at its initial 0 V. These complement the measured transient carrier gains; they do not replace them. Currents and transconductances below are magnitudes for the first IF booster.

| Case | NMOS current (µA) | NMOS gm (µS) | PMOS gm (µS) | NMOS VGS (V) | Model VTH (V) |
|---|---:|---:|---:|---:|---:|
| nominal | 1.6094 | 24.325 | 20.824 | 0.6701 | 0.5531 |
| low_supply | 0.8087 | 14.639 | 12.290 | 0.6289 | 0.5531 |
| ss_cold | 0.4119 | 9.249 | 7.849 | 0.6499 | 0.6212 |
| ss_low_cold | 0.1547 | 3.888 | 3.151 | 0.6092 | 0.6212 |

The transistor model threshold is an operating-point parameter, not a hard on/off boundary. The explicit current and gm changes are the useful evidence. All five active IF/isolation stages and both MOS types are included in [the machine-readable result](quiescent_bias.json).
