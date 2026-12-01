# Historical Stage 03 validation decision

**Follow-up:** this page records the previous circuit. See the [rework candidate and current results](rework/README.md) for Stage 03b/03c. The old measurements below are retained unchanged.

**Keep PR #3 as a draft. The nominal experiment works, but Stage 03 has not passed its operating-range and no-RF gates. Resolve these before adding the physical LO.**

This revision adds a bounded second IF booster, a physical linear isolation stage, a carrier-derived MOS product detector, and a compensated audio buffer. Intended silicon resistors/capacitors now use SKY130 models. The six analog pins and three external transformers are preserved. Earlier Stage 01/02 circuits and results remain available unchanged.

## Completed receiver measurements

These are transistor-level schematic simulations, with 30 µV peak RF carriers and 50% modulation. The linked [result table](results.md) includes all completed current-revision runs, including failures. It is not a receiver standard or silicon guarantee.

| Experiment | Outcome |
|---|---|
| Nominal, 1 kHz audio | 5.31 mV peak, 0.777% THD2..5, 0.698 V DC |
| Stricter nominal tolerances | 5.33 mV peak; audio difference 0.033 dB, distortion difference 0.00047 percentage points |
| Three RF stations; tune each station | Correct selected 1 / 4 / 3.5 kHz tones; unwanted station-tone bins meet the chosen 20 dB screen |
| 1.89 V supply | 1.32% THD2..5; passes the chosen 5% limit |
| 10 kΩ audio load | 5.08 mV peak, 0.613% THD2..5; passes |
| 1.71 V supply | **12.82% THD2..5 — fails** |
| Slow MOS corner, −20 °C, 1.8 V | **15.92% THD2..5 — fails** |
| LO disabled, precision tolerances | Largest 500–20,000 Hz bin 0.584 µV peak; passes the 1 µV/bin screen |
| No RF, precision tolerances, full 2 ms analysis | **Incomplete; no pass claimed** |

The three-station test has **20 kHz carrier spacing**. It does not establish 9/10 kHz adjacent-channel rejection. In the four-kilohertz test the 20 kHz carrier beat falls on the fifth audio harmonic, so its reported harmonic ratio is not pure single-station distortion. MOS corner screens retain typical R/C and zero mismatch. Negative controls are deterministic transients, not thermal/flicker-noise measurements.

## Benefits and costs relative to Stage 02

The Stage 02 high-supply screen had about 14.6% distortion; this revision reduces it to about 1.3%. The buffer supports a substantially lower load, and nominal audio bias moves from approximately 1.47 V to 0.70 V, improving positive-rail headroom.

The changes also reduce nominal audio voltage from approximately 41.5 mV to 5.3 mV peak and increase supply current from approximately 84 µA to 361 µA (about 0.65 mW at 1.8 V). This is not an across-the-board improvement: gain remains strongly dependent on supply and process, and the weak-carrier operating range is inadequate. An external audio amplifier is still required; the output cannot drive an 8 Ω speaker.

## Why the carrier path remains open

The first Stage 03 circuit showed no-input activity. A shorter strict-tolerance test reproduced it with a constant DC input to the post-IF chain. An ideal isolation buffer strongly suppressed it. A physical CMOS inverter with resistive feedback, together with removal of two extra product-carrier inverters, made that isolated DC-input test quiet.

The complete revised prototype still produced residual bursts at default tolerances. The full-receiver precision no-RF run stopped before completion when its execution session became unavailable; it produced no completed waveform/measurement file. An incomplete run is neither a pass nor proof of circuit failure. A completed 200–400 µs strict-tolerance no-RF probe shows about 5.46 µV peak-to-peak audio activity, but cannot supply the missing full-window acceptance measurement. Completed short diagnostics and earlier failed controls are retained under [diagnostics](diagnostics/README.md).

In the current limiter, one product-switch phase is the first analog limiter output. Insufficient limiting of that phase is a working explanation for the low-supply and slow/cold distortion, not a demonstrated root cause. About 12.5% second harmonic is expected from a pure square-law detector at 50% modulation; the observed 12.8% is a useful clue. Adding another restoring inverter reintroduced activity in an isolated no-input probe, so that simple change has not been adopted. Carrier-path isolation, limiting threshold, startup and no-input behavior must be resolved together.

## Other completed checks

- Xschem/netlist agreement and 18 source/analysis tests pass.
- The separately tested audio buffer passes seven DC/AC/input-step load/corner screens: minimum phase margin about 75°, maximum DC tracking error about 2.6 mV over the tested input range. These are buffer-only results, not a whole-receiver stability proof.
- Saving only measurement vectors gives exactly the same short-run traces as saving every internal vector in the current hierarchy. It saves storage/memory; it does not remove transistor calculations.
- Published spectra and waveforms can be inspected without rerunning the full simulation matrix. The Python cache reuses identical completed simulations.

## Area and next design gate

The user's target is the smallest practical receiver, ideally one or two tiles, with **four tiles as the ceiling**. The current hierarchy contains 71 pF of MIM capacitors, about 35,290 µm² of drawn plate area alone. Including explicit device/spacing/routing assumptions gives about **66,800 µm²** against approximately 75,150 µm² for four analog tiles, leaving roughly 8,300 µm² by that estimate for the real LO and integration overhead. Two tiles is not credible for this topology. No actual layout fit, passive segmentation, DRC/LVS or extracted performance is established.

The immediate gate is to obtain a quiet, adequately limited carrier path while recovering the tone at nominal, low/high supply and slow/cold conditions, then repeat the full no-RF and LO-off controls and numerical comparisons. The physical LO should follow this gate and an initial four-tile floorplan. Noise, mismatch, gain regulation, dynamic range, transformer/pad variation, device terminal stress and tracking across the RF band remain separate unfinished requirements.
