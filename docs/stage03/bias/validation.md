# Stage 03d validation decision

The selected candidate uses current-biased IF stages and **CLINK=100 pF**. The startup correction is complete. The tighter numerical comparisons pass. The VM no-RF audit closed the final check on 2026-12-12. PR #3 is merged. Stage 04 uses this controlled-LO version for comparison.

## Completed selected-circuit evidence

| Check | Result |
|---|---|
| Nominal RF reception, audit | 3.638 mV peak audio; 0.231% audit / 0.242% accurate THD2..5 |
| Slow MOS / −20 °C / 1.71 V, audit | 3.167 mV audit / 3.164 mV accurate; 0.985% / 1.003% THD2..5 |
| Fast MOS / 85 °C / 1.89 V, quick | 3.474 mV peak audio; 0.535% THD2..5 |
| 10 kΩ external audio load, quick | 3.484 mV peak; 0.294% THD2..5 |
| Three equal-strength stations, all three LO selections | Pass; other station-tone bins approximately 46–62 dB below selected tone |
| Nominal no-RF control, audit, LO running | VM log, 2.5 ms, ngspice exit 0 after 5305.4 s. SCREEN no_rf passed. Largest 500 Hz–20 kHz bin 7.29893 nV peak against 1 µV. |
| Nominal LO-off control, audit | Pass; largest 500 Hz–20 kHz bin below 1 µV |
| 45 loaded IF DC/AC points | First booster 3.68–5.61 µA; −3 dB IF width 10.175–10.505 kHz |
| 15 local feedback probes | All pass the chosen 45° local phase-margin estimate screen |
| Nominal 10 µs supply ramp, 100 ms observation | Pass: final DC and settling criteria |
| Slow/cold/low-supply 1 ms ramp, 100 ms observation | Pass: final DC and settling criteria |
| Source/analysis checks | 22 pass, including Stage 03d physical-device boundary and six pads |
| Xschem hierarchy | Generated netlist agrees; previous receiver experiments unchanged |

The full receiver uses 30 µV peak RF carriers and 50% modulation unless a result states otherwise. Startup is an IF fixture with the mixer replaced by a terminated test source, no RF and no LO; complete receiver/oscillator startup remains an integration test. Local voltage-return estimates do not establish multi-loop or extracted stability by themselves. The three-station test uses 20 kHz carrier spacing; it is not a 9/10 kHz adjacent-channel or strong-blocker specification.

## Why two revisions are retained

Stage 03c's combined slow/cold/low-supply point gave about 22 µV audio and 41–42% harmonic distortion. The current reference addresses that loss of transistor operating current.

The initial Stage 03d candidate retained a 100 nF return coupling capacitor. It recovered audio when initialized at powered DC, but its final IF stage had a poorly damped low-frequency loop and did not settle in the 50 ms supply-startup test. Reducing only the external return coupling capacitor to 100 pF raises the corresponding local phase-margin estimate from about 13° to 73°. The two 100 nF output-blocking capacitors stay unchanged. The selected circuit settles in the startup tests, with about 0.46 dB less nominal IF gain and essentially the same passband width.

Initial 100 nF-link measurements are preserved under `receiver/` and `ac/biased_*`; selected measurements are under `receiver_link100p/` and `ac/link100p_*`. Interrupted runs are listed separately and never count as passes. The source history also retains the initial candidate.

## Numerical and physical limits

Read the [completed receiver table](receiver-results.md) and [numerical comparisons](numerical_comparisons.json). Small FFT/projection differences establish consistency of the two measurement methods, not solver convergence. On the initial candidate, quick/audit nominal THD differed by 0.293 percentage points and failed the chosen 0.2-point comparison limit; tighter audit/accurate comparisons passed. For the corrected board, nominal quick/audit differs by 0.374 percentage points, so quick is suitable for tone/spectrum exploration but not precise THD claims. The selected nominal and slow/cold/low-supply audit/accurate comparisons both pass: harmonic-ratio changes are approximately 0.010 and 0.018 percentage points, respectively, with amplitude changes below the 0.15 dB screen.

The unchanged internal capacitance is 53 pF. Planning area is about 54,800 µm², leaving about 20,400 µm² against the four-tile planning rectangle. No Magic floorplan, matched layout, DRC/LVS or extracted fit has been demonstrated; one/two tiles are not supported by this estimate. The current reference is not a bandgap or constant-gm source.

The MOS corner grid uses typical passive process and zero mismatch. Noise, AGC/strong-signal range, antenna/image response, real transformer tolerances, actual LO startup/tracking, terminal stress and extracted parasitics remain later work. A quiet deterministic no-input trace is not a noise-floor measurement.

See the [next-step gate](next-step.md) and [VM running guide](running.md). The AM receiver remains the priority; separate SKY130 preparation experiments are deferred.
