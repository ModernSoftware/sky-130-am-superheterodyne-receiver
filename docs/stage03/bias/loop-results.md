# Local feedback screens

These are local voltage-return estimates with the other loops closed, not a general two-injection return ratio or extracted stability signoff. The selected 100 pF link has 15 completed probes: five IF stages at nominal, slow/cold/low-supply and fast/hot/high-supply conditions.

| Condition | Stage | Downward unity crossings (Hz / estimated margin) | Screen |
|---|---|---|---|
| nominal | xgain1 | 988 Hz / 76.6° | pass |
| nominal | xgain2 | 51.5 Hz / 72.6° | pass |
| nominal | xboost1 | 8.96e+04 Hz / 67.0° | pass |
| nominal | xboost2 | 5.43e+04 Hz / 130.0°; 3.06e+06 Hz / 149.3° | pass |
| nominal | xisobuf | 1.07e+07 Hz / 89.3° | pass |
| ss_low_cold | xgain1 | 918 Hz / 75.4° | pass |
| ss_low_cold | xgain2 | 47.6 Hz / 72.6° | pass |
| ss_low_cold | xboost1 | 8.4e+04 Hz / 67.7° | pass |
| ss_low_cold | xboost2 | 5.01e+04 Hz / 129.2°; 3.02e+06 Hz / 137.7° | pass |
| ss_low_cold | xisobuf | 1e+07 Hz / 87.6° | pass |
| ff_high_hot | xgain1 | 1.05e+03 Hz / 78.2° | pass |
| ff_high_hot | xgain2 | 55.4 Hz / 72.8° | pass |
| ff_high_hot | xboost1 | 9.53e+04 Hz / 67.1° | pass |
| ff_high_hot | xboost2 | 5.73e+04 Hz / 129.6°; 2.02e+06 Hz / 152.1° | pass |
| ff_high_hot | xisobuf | 1.14e+07 Hz / 91.3° | pass |

The initial 100 nF return link gave only about 13° at 3 Hz for the final tuned stage. Its failed 50 ms startup traces are retained. [The capacitor sweep](link_cap_probe.json) motivated 100 pF, and [startup transients](startup-results.md) provide complementary evidence for that selection.
