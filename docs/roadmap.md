# Receiver stages and retained history

Keep each stage branch after merging. Stage 01 and Stage 02 were merged through PR #1 and PR #2. PR #3 merged Stage 03d. Its controlled-LO bench remains on `stage/03-gain-bias`. PR #4 merged the physical oscillator experiment on `stage/04-local-oscillator`. PR #6 merged Stage 05B into Stage 05 on `stage/05-rf-integration`. PR #5 merged both into `main`. PR #7 merged Stage 05C from `stage/05c-if-selectivity`. Stage 05D uses `stage/05d-agc`. Stage 05E builds on it in `stage/05e-agc-margins`, followed by the full radio in `stage/05e-receiver`. PRs #10, #9 and #8 merged these in order. PR #11 merged the [frozen 05F schematic](stage05f/README.md) from `stage/05f-receiver-freeze`. See the [service drawings and parts lists](service/README.md).

| Stage | Goal and evidence required before moving on |
|---|---|
| 01 — IF + detector | Three IF pins, MOS audio recovery, distinct-station spectra and numerical checks. Retained branch `stage/01-if-envelope-detector`. |
| 02 — mixer with controlled LO | MOS mixer, three RF stations and LO selection, recovered tones, RF-band endpoints, image/negative controls and initial operating-range screens. See [Stage 02](stage02/README.md). |
| 03 — strengthen silicon implementation | Physical SKY130 passives, area estimate, improved detector/audio interfaces and bias/gain diagnosis. [Stage 03c](stage03/rework/README.md) reduced capacitor area but exposed a combined slow/cold/low-supply gain failure. [Stage 03d](stage03/bias/README.md) introduces current bias and corrects the external return capacitor for startup damping. Follow its [validation decision](stage03/bias/validation.md) and [next steps](stage03/bias/next-step.md). |
| 04 — internal LO with external tank | [One-pin MOS oscillator](stage04/README.md), startup, amplitude limiting, mixer loading, area allocation and PVT sweeps. Model dual-gang capacitor tracking, padding/trimming and the 455 kHz offset across the band. |
| 05 — RF-to-audio integration | [Tuned loop, shared dial and manual RF gain](stage05/README.md) with the Stage 04 oscillator, mixer, IF and audio. Demonstrate station selection, image/blocker behavior, useful input range, noise and gain control. |
| 05B — audio filtering | [External Sallen-Key filter](stage05b/README.md) with the loaded audio pad, equal-strength neighbors at ±9 and ±10 kHz and a +20 dB blocker. Check the remaining 5.5 kHz beat before moving to IF selectivity and automatic gain control. |
| 05C — selectivity | [Three-can IF retune and audio compensation](stage05c/README.md). Compare both signs at 9 and 10 kHz, settling, a +20 dB blocker and 4 kHz reception. Check alignment and component sensitivity before hardware selection. |
| 05D — gain control | [IF automatic gain control](stage05d/README.md) with level steps, modulation checks, receiver overload and interference measurements. |
| 05E — AGC margins | [Revised bias and feedback](stage05e/README.md), cold distortion, gain, leakage sensitivity and small-signal IF noise. |
| 05E — receiver | [Full receiver with revised AGC](stage05e/receiver/README.md). Compare early and late audio, loaded IF, neighbors on both sides and selected process, supply and temperature points. |
| 05F — schematic freeze | [Six-pin reference and verification](stage05f/README.md). Adopt two external audio capacitors. Preserve the 05E core, the three Mini-Kits IF transformers and their wiring. Keep the stronger-neighbor misses visible. |
| Next decision | Choose a separate discrete bench experiment or a Magic floorplan study. Use 05F as the reference for either. Before committing to silicon, check the large passives, alignment, startup, noise, leakage, mismatch and device stress. |
| 06 — layout and tapeout | Shuttle-specific wrapper, Magic placement/routing, DRC, Netgen LVS, extraction, post-layout simulations, terminal stress and final pin/area/power checks; then real GDS/LEF and submission metadata. |

Four tiles are the first layout target. Consider six only if a physical trial shows why the smaller layout cannot meet the design constraints. Stage 03d's planning estimate is about 54,800 µm², leaving about 20,400 µm² against the existing four-tile planning rectangle. This is not a demonstrated layout fit; the current estimate does not support one or two tiles. The [Stage 04 estimate](stage04/README.md) including the oscillator is 58,986 µm². The Stage 05 antenna and shunt are external. The Stage 05E estimate is about 71,033 µm² including the AGC, leaving about 4,117 µm² of planning headroom.

No negative supply or separate virtual-ground pin is needed. The six analog connections remain RF, the LO/tank interface, audio and three IF nodes. Supplies are separate. The new external RF coupling capacitor uses the existing RF pin; moving other internal capacitors outside generally requires access to their internal nodes.

“Receiver pipeline” describes the signal flow, but bias, loading and feedback couple the blocks. Therefore each circuit change must be checked in the accumulated receiver as well as in its focused bench. No empty or fictitious layout/GDS files are supplied at this stage.

## Pending physical study

Start with the [05F four-tile allocation](service/four-tiles.svg) and compare it with the [earlier Stage 04 reservations](stage04/area.svg). The latter predate the AGC. Follow the [placement and verification sequence](../README.md#pending-stages) before deciding on a shuttle. The schematic phase ends at 05F. Keep subsequent hardware experiments separate so the original cases stay reproducible.
