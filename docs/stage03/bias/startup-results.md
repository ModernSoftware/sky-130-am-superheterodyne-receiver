# Supply-startup fixture

No RF or LO; supply starts at zero. The complete receiver/oscillator startup remains a later integration test. The initial 1.5 ms probe is retained: the 100 nF external coupling capacitors were still charging. This is why a longer observation window is needed.

| Case | End (ms) | Largest IF DC error (mV) | Settled screen |
|---|---:|---:|---|
| [startup_tt_1.8_27_1e-05](startup/startup_tt_1.8_27_1e-05.json) | 1.51 | nan | **not settled** |
