# Next design gate: control IF bias and gain

**Keep PR #3 in draft and retain Stage 03c as the measured candidate. Do not proceed to the physical LO or final layout on the assumption that the operating-range problem is closed.**

The original individual low-supply and slow/cold distortion failures are substantially improved. The additional combination of slow MOS, −20 °C and 1.71 V still fails with the 30 µV RF carrier. Quick and finer-timestep runs give about 22 µV peak audio and 41–42% THD2..5. Their numerical comparison does not meet our fine-accuracy limits, but both establish the failed operating point. See [validation.md](validation.md).

The [carrier gain breakdown](gain_breakdown.md) shows why this is not just a detector-temperature problem:

- Mixer conversion remains useful: about 72 µV IF carrier from 30 µV RF at that corner.
- Gain through the active IF/filter section falls from about 7.11 to 0.70 V/V.
- The following booster gain falls from about 55.6 to 3.35 V/V.
- Carrier amplitude at the detector falls from about 25.4 mV to 0.145 mV peak.

The [DC bias test](quiescent_bias.md) separately shows the first booster NMOS current dropping from 1.61 µA to 0.155 µA, with gm dropping from 24.3 to 3.89 µS. This is consistent with the observed gain loss. Device threshold is not a hard on/off criterion; measured current and gm are more useful than calling the transistor simply “off”.

At **300 µV RF**, ten times the reference input, that same corner produces about **84 µV audio and 3.67% THD2..5**. More IF amplitude restores substantially better demodulation, but output remains below the chosen 100 µV screen. This is a diagnostic of the input/gain limitation, not a pass for the original operating point or a measured sensitivity specification. No noise simulation is included.

## Focus the next experiment

1. Keep the carrier-drive change, isolation stage, external RF coupling and compact audio LP as the recorded reference.
2. Prototype bias-controlled MOS gain stages. Evaluate a MOS current/constant-gm reference, including startup and headroom, instead of relying on the quiescent current of an inverter whose two gates share a bias point. Ordinary current bias alone does not guarantee temperature-independent gm.
3. Preserve **high-impedance current drive at the external tuned IF nodes**. Replacing those drivers with low-output-impedance voltage buffers would load the resonators and could destroy the selectivity that motivated the three-pin architecture.
4. Use resistor-defined local feedback where appropriate in the internal post-filter voltage-gain stages. Verify DC current, loaded gain at 455 kHz, output swing and loop stability across the corners with small focused benches before another full RF matrix.
5. Recheck filter shape/loading, carrier-drive amplitude, full audio recovery, no-RF/LO-off controls and numerical convergence. Keep the 30 µV failed result; do not qualify the circuit by quietly raising its test input.
6. Update the device/capacitor inventory and make a four-tile Magic floorplan before committing to the physical LO implementation. The present estimate leaves about 19,600 µm², but no layout fit is established.

This is a concrete redesign direction, not an already implemented or validated replacement amplifier. Gain trim/AGC, noise, mismatch, stronger blockers and final device-terminal stress remain separate receiver requirements. Extra transistors may be a useful area tradeoff; adding large capacitors or external pins is not inherently required by this bias/gain diagnosis.
