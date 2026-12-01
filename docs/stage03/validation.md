# Stage 03 validation status

**Draft — the full-receiver negative-control and numerical regressions remain open.** The current revision includes linear-path isolation and direct use of the limiter's two carrier phases. Earlier measurements are retained separately under [diagnostics](diagnostics/README.md).

## What changed after the first screens

The initial Stage 03 circuit improved high-supply distortion and audio loading, but showed no-input activity. A shorter strict-tolerance test reproduced activity with a constant DC input to the post-IF chain. An ideal isolation buffer strongly suppressed it. A physical CMOS inverter with resistive feedback, together with removal of two redundant product-carrier inverters, made the isolated DC-input test quiet.

The revised full-receiver prototype recovered the 1 kHz tone at about 5.3 mV peak and 0.54% THD2..5. Its default-tolerance no-RF run still showed residual bursts. Those facts support further investigation; they do not establish full-chain stability or prove that the remaining residuals are numerical. The wired Xschem netlist was checked against this prototype after local node/parameter renaming.

## Current checks

- Xschem/netlist agreement and 18 source/analysis tests pass.
- Six analog pins and all three external transformer models are preserved. Earlier Stage 01/02 circuit files are unchanged.
- The audio buffer is unchanged from the seven passing DC/AC/input-step load/corner screens. Minimum phase margin is about 75 degrees; maximum tested DC tracking error is about 2.6 mV.
- Saving only measurement vectors gives exactly the same short-run traces as saving every internal vector in the current hierarchy.
- Full-chain strict-tolerance normal/no-RF controls and station-selection/supply/load screens are being recorded for this revision. Only completed runs appear in [results](results.md); absence is not a pass.

The precision profiles are deliberately more expensive. A failed default-tolerance control must not be hidden by only publishing a clean tone or changing the acceptance threshold. A Fourier bin in a drifting waveform is not a received tone, and these deterministic transients are not thermal/flicker-noise measurements.

## Area and remaining receiver work

The hierarchy-derived planning estimate is approximately **66,800 µm²**, against about 75,150 µm² for four analog tiles. It leaves about 8,300 µm² for the real LO and integration overhead by assumptions rather than layout. The 71 pF MIM inventory alone occupies about 35,290 µm²; two tiles is not credible for this topology. Actual fit, passive segmentation, DRC/LVS and extracted behavior remain unverified.

Gain regulation, input dynamic range, noise/mismatch, transformer/pad variation, terminal stress, the tracking oscillator and RF antenna network remain open. Keep the PR as a draft until the negative-control/numerical results support a clear decision. The real LO should follow resolution of that gate and an initial four-tile floorplan check.
