# Stage 02 — MOS mixer with a controlled local oscillator

This stage adds an actual SKY130 transistor mixer ahead of the existing three-transformer IF filter and MOS detector. A simulated oscillator drives the LO input. Changing its frequency selects which RF station produces the 455 kHz IF and recovered audio tone.

**This is a controlled integration experiment. Stage 01's gain and bias limitations remain real and are not repaired by adding the mixer.** They already cause distortion at some process, supply and signal levels. The nominal input here is deliberately small enough for the existing detector. Before implementing the final oscillator/front end or freezing silicon, the next stage must improve gain control, bias stability and physical passive implementation.

![Wired board with MOS mixer inside IC1](schematics/receiver_board.svg)

- [Measured results, convergence and operating-range screens](results.md)
- [Run it in the TinyTapeout VM or Xschem](running.md)
- [Circuit, six-pin allocation and next design decisions](design.md)
- [Original Stage 01 results](../stage01-results.md)

Start with the saved [three-station spectrum](results/three_wanted/spectra.svg) and [recovered audio](results/three_wanted/audio.svg); no simulation is needed to view them. Open `xschem/receiver_rf_tb.sch` to explore the editable circuit. IC1 → XCORE → XMIX contains the mixer; XIF contains the unchanged Stage 01 IF/detector chain. White schematic exports do not change your Xschem theme.

The retained branch is `stage/02-rf-mixer`. This work follows merged PR #1, main commit `92a87f92c6c5b0f5acd1020365d8ab99908e3d7f`; Stage 01 originated at `ca178189fe0f194eff90856adfc2fb3952718677`. Its circuit, component parameters, scripts and recorded measurements remain unchanged. The roadmap now puts a **bounded mixer experiment before hardening**, rather than treating the present IF chain as ready for final integration.
