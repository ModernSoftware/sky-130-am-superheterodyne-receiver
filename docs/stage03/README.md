# Stage 03 — IF headroom, product detector and buffered audio

**Follow-up:** [detector and capacitor-area rework](rework/README.md) preserves this historical circuit and records the new Stage 03b/03c candidates. Check its current validation status before running or merging.

Development branch: `stage/03-gain-bias`, based on merged PR #2. Stage 01 and Stage 02 circuits and recorded results are preserved.

This stage adds a feedback-controlled IF booster, an isolated linear IF path, a carrier-derived MOS product detector and a compensated audio buffer. Intended on-chip resistors and capacitors use SKY130 physical device models. The three external transformers and six-pin budget remain unchanged. The physical RF oscillator is a later stage.

- [Validation decision and failed operating-range screens](validation.md)
- [Recorded receiver results](results.md)
- [Circuit and area rationale](design.md)
- [Running the distinct Stage 03 Xschem testbench](running.md)
- [Retained failed diagnostics](diagnostics/README.md)
- [Device inventory](device_inventory.csv) and [area estimate](area.json)
- [Audio buffer verification](results/audio_buffer_validation.json)

![Stage 03 IF and detector chain](schematics/if_chain.svg)

The buffer has been verified separately for DC tracking, feedback-loop stability and step response under different loads. Full RF-chain screens and numerical comparisons are recorded, including failed low-supply/slow-cold screens and unresolved no-input behavior; this branch remains a draft experiment. Consult the result summaries and their parameter/provenance fields before relying on a simulation.
