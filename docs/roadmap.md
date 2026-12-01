# Receiver stages and retained history

Each stage should have a named branch, a reviewable result, checked-in schematic/netlist and a short account of the measurements and open problems. Merge after review and **keep the branch**. Automatic deletion after merge was already disabled in this repository when Stage 01 began; no repository setting was changed.

| Stage | Goal and evidence required before moving on |
|---|---|
| 01 — IF + detector | Three IF pins, MOS envelope recovery, distinct-station audio spectra, numerical convergence, initial operating-range screens. Branch `stage/01-if-envelope-detector`. |
| 02 — mixer with controlled LO | A bounded nominal experiment on `stage/02-rf-mixer`: MOS mixer, three RF stations, LO selection, recovered tones, two RF-band endpoints, image/negative controls, numerical checks and initial supply/process screens. See [results](stage02/results.md). This does not certify blocker tolerance, noise or operating range. |
| 03 — strengthen silicon implementation | Active on `stage/03-gain-bias`; see [circuit and results](stage03/README.md). Improve IF gain control and detector/audio bias before final integration. Replace ideal silicon passives with PDK devices, estimate area, and check supply/temperature, mismatch, noise, LO feedthrough, terminal stress and output loading. Preserve IF-only and mixer-to-audio tests. |
| 04 — internal LO with external tank | Prove startup, amplitude control, one-pin external tank interface if feasible, tuning range and supply/temperature behavior. Model dual-gang capacitor tracking, padding/trimming and the 455 kHz offset across the RF band. Revisit the pin budget if necessary. |
| 05 — RF-to-audio integration | Connect antenna tank, mixer, actual LO, IF and audio. Select among several RF stations by tuning and identify the recovered tone. Include image response and strong-signal tests. Run longer, finer checks at selected operating points. |
| 06 — layout and tapeout | Shuttle-specific integration, Magic layout, DRC, Netgen LVS, extraction, post-layout simulations, analog-path model update, final pin/area/power checks, and generated GDS/LEF and submission metadata. |

The new repository will hold the eventual tapeout deliverables. Empty or fictitious GDS/layout files are intentionally not supplied in a schematic feasibility stage. No analog pin is reserved for a negative supply or a separate virtual ground. Internal biasing and external AC coupling will be designed as part of each interface.

After PR #1, the order was adjusted to characterize a mixer at a controlled signal level before hardening the complete chain. Stage 01's gain/bias limits are observed problems, not hypothetical future risks. The mixer experiment supplies useful conversion/loading data for the next design step; it does not resolve those limits or remove the hardening gate before the physical oscillator/full receiver.

“Receiver pipeline” is a useful description of the signal flow, but analog blocks also interact through loading, bias and feedback. Each stage therefore tests the accumulated chain, rather than assuming that individually working blocks will automatically work together.

The area target is the smallest practical implementation, with four analog tiles as the user's ceiling. The current Stage 03 planning estimate favors four tiles; two tiles has not been demonstrated. Preserve room for the physical LO when making the first Magic floorplan.

Stage 03 remains a draft after its completed nominal, station-selection, high-supply and load tests. Low-supply and slow/cold distortion fail, and the full precision no-RF control is incomplete. These gates precede Stage 04; the oscillator has not been started. See [the validation decision](stage03/validation.md).
