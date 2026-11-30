# Receiver stages and retained history

Each stage should have a named branch, a reviewable result, checked-in schematic/netlist and a short account of the measurements and open problems. Merge after review and **keep the branch**. Automatic deletion after merge was already disabled in this repository when Stage 01 began; no repository setting was changed.

| Stage | Goal and evidence required before moving on |
|---|---|
| 01 — IF + detector | Three IF pins, MOS envelope recovery, distinct-station audio spectra, numerical convergence, initial operating-range screens. Branch `stage/01-if-envelope-detector`. |
| 02 — strengthen silicon implementation | Choose PDK resistors/capacitors, estimate area, improve detector bias/dynamic range and gain control as needed; check noise, mismatch and output loading. Preserve IF-to-audio tests. |
| 03 — mixer with controlled LO | Add a MOS mixer driven initially by a known test oscillator. Apply multiple RF carriers and verify the chosen station translates to 455 kHz and its tone appears at audio. Check conversion gain, blockers, feedthrough and DC bias. |
| 04 — internal LO with external tank | Prove startup, amplitude control, one-pin external tank interface if feasible, tuning range and supply/temperature behavior. Model dual-gang capacitor tracking, padding/trimming and the 455 kHz offset across the RF band. Revisit the pin budget if necessary. |
| 05 — RF-to-audio integration | Connect antenna tank, mixer, actual LO, IF and audio. Select among several RF stations by tuning and identify the recovered tone. Include image response and strong-signal tests. Run longer, finer checks at selected operating points. |
| 06 — layout and tapeout | Shuttle-specific integration, Magic layout, DRC, Netgen LVS, extraction, post-layout simulations, analog-path model update, final pin/area/power checks, and generated GDS/LEF and submission metadata. |

The new repository will hold the eventual tapeout deliverables. Empty or fictitious GDS/layout files are intentionally not supplied in a schematic feasibility stage. No analog pin is reserved for a negative supply or a separate virtual ground. Internal biasing and external AC coupling will be designed as part of each interface.

“Receiver pipeline” is a useful description of the signal flow, but analog blocks also interact through loading, bias and feedback. Each stage therefore tests the accumulated chain, rather than assuming that individually working blocks will automatically work together.
