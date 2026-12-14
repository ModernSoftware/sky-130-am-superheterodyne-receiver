# Stage 05C · IF selectivity and audio compensation

[Run or listen](running.md) · [Component values](../../config/stage05c.json) · [Receiver board](../../xschem/receiver_stage05b_tb.sch) · [Switched data](receiver.json) · [IF-only controls](if_only.json)

**Question.** Can the three existing cans reject more of the neighbor's nearest sideband while retaining a useful 4 kHz tone? At a 1 MHz dial setting, the 1.455 MHz LO translates a +9 kHz neighbor to 446 kHz. Its 3.5 kHz upper IF sideband reaches 449.5 kHz, just 5.5 kHz below our IF carrier. A −9 kHz neighbor puts the corresponding line at 460.5 kHz. With ±10 kHz spacing the offset becomes 6.5 kHz. Both sides matter.

## Complete receiver

The [seven switched runs](receiver.json) use ngspice 44.2, the pinned upstream SKY130 models (TT, 27 °C, 1.8 V), the standard 6 ns maximum step and powered DC start. Each record includes the board values, signal levels, simulator input digest and LO, IF and audio measurements. The antenna EMF is 0.60 µV peak per carrier, with 50% modulation. The blocker alone is 20 dB stronger than the wanted carrier.

The margin is the wanted line over the largest other 500 Hz bin through 20 kHz, excluding DC. The basic multi-station screen requires over 20 dB plus the existing receiver checks. The design goals are 30 dB at ±9 kHz and 35 dB at ±10 kHz. These are project targets for the specified two-tone scenes.

![Measured margins with both time windows and design targets](margins.svg)

| Neighbor | 05B, 0.5–2.5 ms | 05C, 0.5–2.5 ms | 05C, 1.5–3.5 ms | Later limiting line | Later output |
|---|---:|---:|---:|---:|---:|
| +9 kHz | 16.96 dB | 31.18 dB | 32.46 dB | 5.5 kHz | 4.204 mV |
| −9 kHz | 17.95 dB | 31.41 dB | 32.78 dB | 5.5 kHz | 4.204 mV |
| +10 kHz | 24.74 dB | 32.06 dB | 41.78 dB | 3.5 kHz | 4.215 mV |
| −10 kHz | 26.07 dB | 32.13 dB | 42.64 dB | 3.5 kHz | 4.215 mV |

All seven combined-board scenes pass the basic filtered receiver screen in both windows. All four adjacent cases meet the design targets in the later window. The two 10 kHz cases **miss 35 dB in the original window**. Their largest residual there is at 4 kHz. Each 05C run retains both windows from one 3.5 ms transient. Compare the first two numeric columns to isolate the board change. The published 05B runs end at 2.5 ms.

![The +9 kHz test, with pad and filtered output from the same simulation](plus9.svg)

**How much comes from the IF?** The [two IF-only runs](if_only.json) keep the 05B audio filter. In the original window, the +9 kHz margin improves from 16.96 to 21.47 dB and the +10 kHz margin from 24.74 to 30.10 dB. The IF change clears the basic 20 dB screen. In the later window the IF-only margins are 21.52 and 30.02 dB. Changing the audio sections as well brings those readings to 32.46 and 41.78 dB. The combination is necessary to meet both goals with the settings tested.

### Checks beyond adjacent channels

| Scene | 05B, original | 05C, original | 05C, later |
|---|---:|---:|---:|
| Single station, H2–H5 ratio | 0.38% | 4.21% | 0.40% |
| 4 kHz wanted tone in three stations, peak | 2.672 mV | 2.753 mV | 2.956 mV |
| Three stations, margin | 55.03 dB | 23.89 dB | 47.04 dB |
| +20 dB blocker at +20 kHz, margin | 41.44 dB | 29.02 dB | 47.76 dB |

The sharper filter has a cost. During the earlier interval the single-tone harmonic ratio rises and the three-station and blocker margins fall. All still pass the original screen. Even in the later interval, the three-station margin is below the original 05B reading. A decaying filter transient also contributes to FFT bins, so a two-cycle measurement need not represent steady-state distortion. These experiments start powered and do not establish cold-start time.

[+10 kHz trace](plus10.svg) · [Three-station 4 kHz trace](three_low.svg) · [05B reference](../stage05b/README.md)

## What changed on the board

The two boards share the Stage 05B schematic and checked netlist. Stage 05C applies [two sets of overrides](../../config/stage05c.json). All six analog paths, the on-chip hierarchy, RF tuning, LO, transformer models, winding taps, 100 pF return link and audio loads stay the same. No new parts or pins are required by the model.

| External part | 05B | 05C |
|---|---:|---:|
| CC1 between the first two tanks | 3.3 pF | 1.8 pF |
| CTA, CTB, CTL | 174.9, 171.7, 172.3 pF | 176.0, 172.8, 172.5 pF |
| RDL across the last tank | 270 kΩ | 1 MΩ |
| Each of RA1, RA2, RB1, RB2 | 32.4 kΩ | 33.2 kΩ |
| CFA, CGA | 1.1 nF, 910 pF | 3.6 nF, 1.3 nF |
| CFB, CGB | 2.7 nF, 390 pF | 11 nF, 130 pF |

**Why 1.8 pF?** Reducing the coupling pulls the split resonances together. Adjusting the tank capacitances recenters the response. Raising the last load resistance reduces damping and restores most of the lost gain. At 455 kHz the small-signal detector-input gain changes from 406.6 to 404.2 V/V (−0.05 dB). With 1.8 pF coupling and the old 270 kΩ load the loss would be about 1.92 dB. Decreasing coupling further to 1.5 pF at 1 MΩ buys about 0.6 dB more rejection on the worse 5.5 kHz side but loses another 1.0 dB in carrier gain.

**Why change the audio filter too?** Narrowing the IF attenuates wanted sidebands. The revised Sallen-Key response rises toward the upper audio band to compensate, then falls more steeply. At 4 kHz the audio filter alone now gives +2.79 dB relative to the original 100 kΩ pad. At 5.5 kHz it gives −15.78 dB. The higher-Q section is sensitive to tolerances and takes longer to settle. The board follower remains a linear model with 3 MHz gain-bandwidth product, 50 Ω output resistance and 4 pF input capacitance. A real amplifier needs a stability, input range, noise and headroom check. This filter is intended for the retuned IF response.

![IF retuning and audio compensation](response.svg)

### Reproducing the design choice

The [AC script](../../scripts/check_stage05c.py) replaces the mixer with a 1 V small-signal source and the original 100 kΩ source resistance. It disables the oscillator and retains the IF pads, all three winding models, active stages and detector loading. The separate audio sweep uses the original SKY130 buffer and loaded pad. These are linearized measurements. The full switched experiment above determines reception.

1. Sweep 435–475 kHz in 50 Hz steps. Measure the open response and then inject a unit AC current into each of the three tank nodes with the signal source set to zero. The three voltage columns give the loaded impedance matrix Z at each frequency.
2. For each change in shunt and coupling admittances ΔY, solve `(I + ΔY Z) i = ΔY v`. Subtract the voltage response to those currents from the original response. The changes leave the DC bias fixed because the tank windings have DC paths to ground. Compare the selected trim with an independent direct ngspice run. Across five operating points the maximum complex relative difference is below 1e−10.
3. The [alignment table](ac.json) compares five coupling capacitors and four load resistors. For this local sweep, subtract each change in coupling capacitance from CTA and CTB to keep the diagonal capacitances fixed. The 05B curve uses its original actual settings. All sideband pairs in the JSON are lower IF first, upper IF second.
4. Estimate the AM envelope using both complex sidebands. With H normalized to its value at the carrier, use `(H(+f) + conjugate(H(−f))) / 2`. Multiply by the measured audio transfer, then normalize each variant at 1 kHz. This retains phase cancellation between the two sidebands. It omits the RF response, limiter switching, detector nonlinearity and noise.

| Linear estimate relative to 1 kHz | 4 kHz | 5.5 kHz | 6.5 kHz |
|---|---:|---:|---:|
| Original 05B | −1.97 dB | −9.34 dB | −16.43 dB |
| Retuned IF only | −4.37 dB | −13.38 dB | −21.17 dB |
| Combined 05C | −1.75 dB | −24.14 dB | −34.85 dB |

[Estimated envelope samples](envelope.csv) · [AC measurements, tuning sweep and tolerance ranges](ac.json) · [Selected MOS corners](corners.csv)

## What a physical build needs

- **Align the cans in circuit.** The pF values are effective simulation targets with a separate 3 pF stray estimate per tank. Include any internal capacitor, board parasitics and probe capacitance before selecting added capacitance. Trim with the normal pad and load attached. Check the center, both ±4 kHz shoulders and both ±5.5 kHz points. A probe across CC1 could alter a 1.8 pF coupling substantially.
- **Check sensitivity to trim.** All 16 independent ±0.2 pF endpoint combinations on CTA, CTB, CTL and CC1 give −1.38 to +1.05 dB of center-gain change relative to 05B. The less attenuated 5.5 kHz side ranges from −8.04 to −6.20 dB relative to its own center. Real can Q, permeability, coupling and stray capacitance still need measurement.
- **Select the audio components.** The 256 endpoint combinations with 1% resistors and 5% capacitors give an audio-only 4 kHz gain from −1.29 to +3.59 dB relative to 1 kHz. With 0.1% resistors and 1% capacitors this narrows to +1.43 to +2.31 dB. Prefer the latter tolerances or measure and sort parts. This calculation uses the ideal-core, split-pad model with fixed follower parameters.
- **Check actual hardware before signoff.** The five AC runs span selected MOS process, temperature and supply conditions with typical on-chip passives and zero mismatch. The linear 4 kHz estimate spans −2.04 to −1.75 dB. Endpoint tests are deterministic sensitivity checks. They do not measure yield, stability after layout, noise, overload recovery or performance with real broadcast material. AGC remains separate.
