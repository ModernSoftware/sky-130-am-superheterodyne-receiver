# Supply-startup fixture

No RF or LO; supply starts at zero. The complete receiver/oscillator startup remains a later integration test. The initial 1.5 ms probe is retained: the 100 nF external coupling capacitors were still charging. This is why a longer observation window is needed.

| Case | End (ms) | Largest IF DC error (mV) | Settled screen |
|---|---:|---:|---|
| [startup_ss_1.71_-20_0.001_settle0.05_audit](startup/startup_ss_1.71_-20_0.001_settle0.05_audit.json) | 51.00 | 978.11365 | **not settled** |
| [startup_ss_1.71_-20_0.001_settle0.1_link100p_dc_lo](startup/startup_ss_1.71_-20_0.001_settle0.1_link100p_dc_lo.json) | 101.00 | 0.00001 | pass |
| [startup_tt_1.8_27_1e-05](startup/startup_tt_1.8_27_1e-05.json) | 1.51 | — | **not settled** |
| [startup_tt_1.8_27_1e-05_settle0.05_audit](startup/startup_tt_1.8_27_1e-05_settle0.05_audit.json) | 50.01 | 1125.09539 | **not settled** |
| [startup_tt_1.8_27_1e-05_settle0.1_link100p_dc_lo](startup/startup_tt_1.8_27_1e-05_settle0.1_link100p_dc_lo.json) | 100.01 | 0.00001 | pass |

The long runs use Gear order 2, 1 µs maximum timestep and the stated audit tolerances. This is a low-frequency startup check, not a high-frequency stability proof. The screen requires less than 10 µV peak-to-peak variation over the final 1 ms and less than 1 mV error in the five IF-node means relative to independently solved powered DC.
