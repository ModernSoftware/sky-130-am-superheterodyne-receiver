# Why this rework helps, and what it does not fix

## Carrier drive and distortion

An AM waveform has a carrier whose amplitude follows the audio. A product detector should multiply its *linear amplitude path* by a separate carrier reference whose amplitude does not follow that audio. If both paths still carry amplitude modulation, their product contains a squared envelope. At 50% sinusoidal modulation, an ideal square-law envelope has a second-harmonic/fundamental ratio of m/4 = 12.5%. This is a diagnostic clue, not a complete model of our transistor circuit.

The original Stage 03 used the first analog limiter output directly as one switch-quad control. The controlled IF experiment shows a large improvement when ideal complementary switching replaces that drive. This implicates carrier drive and its interaction with the signal path; it does not by itself prove a unique transistor-level cause at every corner.

Stage 03c holds control A at VDD and uses the restored second limiter output for B. When B is low, the A branch predominates. When B rises, current is shared between the two branches. This produces a component proportional to the IF envelope after low-pass filtering, but with less conversion gain than ideal complementary switching. The weak first limiter output is driven internally but intentionally unused.

The linear IF isolation inverter remains. Removing it saves only about 965 µm² in our planning estimate and raises the low-supply distortion from 3.24% to 5.08% in the corresponding whole-chain experiment. Keeping it is the better tradeoff. The simpler tested biased MOS envelope detector still shows roughly 12–14% distortion and is not selected. A third restoring-inverter diagnostic also retains a weak-input distortion limit; it is not adopted.

This approach addresses the circuit mechanism rather than adding temperature-compensation diodes indiscriminately. It does **not** stabilize all gain against supply, process and temperature. Stage 03c still has a large output-amplitude spread. Gain regulation/AGC, noise and useful RF input range remain design work. The current bias circuits are physical MOS/resistor networks, not ideal regulated references.

## Capacitor and pin accounting

| Function | Previous on-chip C | Stage 03c on-chip C | Decision |
|---|---:|---:|---|
| RF input coupling | 10 pF | 0 pF | External 10 nF in series with existing RF pin |
| Mixer bias bypass | 5 pF | 5 pF | Retained |
| Mixer-to-IF coupling | 10 pF | 10 pF | Internal nodes; no spare pin pair |
| IF booster coupling, two capacitors | 10 pF | 10 pF | Retained |
| Limiter coupling | 4 pF | 4 pF | 1 pF trial failed distortion screen |
| Detector input coupling | 2 pF | 2 pF | Retained |
| Detector input shunt | 4 pF | 4 pF | Retained |
| Detector bias bypass | 5 pF | 5 pF | Retained |
| Audio low-pass, two capacitors | 16 pF | 8 pF | Resistors doubled to preserve nominal RC products |
| Audio-buffer compensation | 5 pF | 5 pF | Retained; loop stability must be preserved |
| **Total** | **71 pF** | **53 pF** | **25.4% reduction** |

External RF coupling uses no additional pin because it is inserted *before* the existing RF terminal. The gate/pad obtain their DC bias internally. The nominal DC solution has RF source = 0 V and RF pad/core = 0.9 V. The real antenna tank and its source impedance still need integration; the present bench uses a 50 Ω source.

Power-supply decoupling can also be external between VDD and GND without consuming analog signal pins, but does not replace signal-path or internal-bias capacitors.

Moving an internal capacitor outside is generally different: both of its circuit nodes must be accessible. The existing IF pads are already drive/return/tuned-load nodes, and the audio pad is after the output buffer. Putting a capacitor at that output does not replace the detector's internal smoothing or buffer compensation. Sharing bias bypass capacitors is another possible area experiment, but it would introduce a coupling path between blocks and has not been adopted.

The six analog connections remain RF input, controlled LO input (reserved for the future tank interface), audio output, IF drive, IF return and final IF tuned load. VDD/GND are separate supplies. There are still three external transformer cans.

## Area interpretation

The hierarchy-derived estimate for Stage 03c is **55,556 µm²**, versus approximately 66,832 µm² for the previous Stage 03. MIM drawn plate area is about 26,325 µm². The remaining estimate includes explicit resistor spacing/end allowances, MOS expansion and routing overhead. See [inventory](device_inventory_isolated.csv) and [assumptions](area_isolated.json); regenerate with `python scripts/area_stage03c.py`.

Against the existing planning rectangle of 334 × 225 µm for four tiles, the estimate leaves about **19,594 µm²** for the physical LO and integration overhead. This is not a placement/routing result. One or two tiles are still not supported by this estimate. Magic placement, actual passive segmentation, DRC/LVS and extracted parasitics must determine the final fit; the chosen shuttle's exact dimensions and wrapper also need checking before layout.

## Interpreting the validation

The current whole-chain reference is 30 µV peak RF, 50% AM and a 100 kΩ audio load. The single-tone distortion screen is <5% for harmonics 2–5 with at least 100 µV peak audio. Three equal-strength stations use 20 kHz spacing; the selected station's recovered tone must exceed the other station-tone bins by 20 dB. These are project screening choices, not receiver-grade certification.

No-RF and LO-off controls must complete the same observation window, with every 500 Hz bin from 500 Hz to 20 kHz below 1 µV peak. They test deterministic unwanted activity, not noise. Timestep/tolerance comparisons are separate from FFT-versus-fit consistency. Weak-input detector trials, default-tolerance residuals and failed sizing attempts remain visible alongside successful results.

No AGC, physical oscillator, antenna tracking, mismatch, transient-noise model, strong-blocker qualification or extracted layout is included. The buffered audio output needs an external amplifier and cannot drive an 8 Ω speaker.
