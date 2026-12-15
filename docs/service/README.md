# 05F service drawings and parts

[Project guide](../../README.md) · [Continuous receiver drawing](receiver.svg) · [Four-sheet PDF](receiver.pdf) · [Silicon parts](silicon.csv) · [External parts and models](external.csv) · [Physical planning sketch](four-tiles.svg)

Print the PDF in landscape, one sheet per page. Arrange sheets 01 and 02 across the top and 04 and 03 across the bottom. The five inter-sheet connections line up at the edges. The [single SVG](receiver.svg) joins those wires directly.

| Sheet | Follow the circuit | Editable source |
|---|---|---|
| 01 · Top left | Induced voltage to A0, LO tank at A1, mixer and its two clock buffers. Follow MIX OUT to the right. | [Antenna](../../xschem/antenna_s5.sch) · [Tank](../../xschem/lo_tank_s4.sch) · [Oscillator](../../xschem/oscillator_s4.sch) · [Mixer](../../xschem/rf_mixer_s3b.sch) |
| 02 · Top right | IF drive, tuned transformers T1–T3 and the shared bias reference. Follow IF OUT and BP down to 03. | [Board](../../xschem/receiver_stage05e_tb.sch) · [Chip](../../xschem/receiver_stage05e_chip.sch) · [IF bias](../../xschem/if_bias_s3d.sch) |
| 03 · Bottom right | Gain stages, isolation, carrier limiter and AGC. Follow the carrier and the amplitude-modulated IF separately to the left. | [IF](../../xschem/receiver_if_s5e.sch) · [Limiter](../../xschem/carrier_limiter_s3.sch) · [AGC](../../xschem/agc_s5e.sch) |
| 04 · Bottom left | Switching detector, on-chip low-pass, unity-feedback audio buffer and the external filter after A2. | [Detector](../../xschem/product_detector_s3b.sch) · [Buffer](../../xschem/audio_buffer_s3.sch) · [External filter](../../xschem/audio_lpf_s5b.sch) |

A solid junction dot connects wires. Lines crossing without a dot stay isolated. The small dots beside windings show polarity. NC means leave that terminal open. All ground marks share the supply return. The N and P marks identify device polarity, with nMOS drains above the source and pMOS drains below. Bodies connect to ground for nMOS and VDD for pMOS. Poly substrates connect to ground.

The [board](board.svg) and [core](core.svg) hierarchy views are Xschem exports. The service drawing expands every device in the CMOS core. It represents the three cans as wound components, the six analog paths with one common equivalent inset, and the two off-chip followers as unity buffers. The RF source represents the station voltage induced in the antenna. The schematic assumes the nominal supply at the VDD symbols. Source waveforms, probe commands and simulator internals remain in the [testbench](../../xschem/simulation/receiver_stage05e_tb.spice).

## Nominal signal tracing

Use the [saved 05F component set and nominal run](../stage05e/receiver/trial/nominal.json) at 1.8 V, TT, 27 °C and DX. Apply 0.60 µV peak EMF at 1 MHz with 50% modulation at 1 kHz. The table gives simulation references over the 1.5–3.5 ms audio window. The separate LO startup check also reports a tank swing of about 0.73 V peak to peak. Internal nodes are simulation probes. Only A0–A5 and supplies come out of the chip.

| Sheet | Probe | Expected reading |
|---|---|---|
| 01 | Antenna hot end, before CRF | 32.57 µV peak at 1 MHz |
| 01 | RF input at Q09 gate, inside A0 | 32.53 µV peak at 1 MHz |
| 01 | A1, LO tank | Mean LO 1,455,017 Hz |
| 01 → 02 | MIX OUT at R04 and Q05 | 68.93 µV peak at 455,017 Hz |
| 02 → 03 | IF OUT on the chip side of A5 | 0.539 mV carrier peak, 49.34% depth |
| 03 | Q61 gate, C15 hold node | Mean 1.116 V, 9.18 mV peak to peak |
| 03 → 04 | Isolated IF from Q25 and Q26 | 38.36 mV carrier peak, 51.60% depth |
| 04 | A2 before the board filter | 3.802 mV peak at 1 kHz on 0.709 V DC |
| 04 | Filtered output into the test load | 3.918 mV peak at 1 kHz, 0.34% H2–H5 |

Carrier peaks describe individual spectral lines. A scope trace of the modulated IF also contains the sidebands and DC bias. For example, the isolated IF spans roughly 117 mV peak to peak in this run. Subtract the mean when inspecting the audio. A single-tone test with the other stations switched off cannot measure adjacent-channel rejection.

## Reading the parts lists

- [Silicon](silicon.csv) uses drawing references Q, R and C in the order of the [hierarchical inventory](../stage05f/devices.csv) within each type. For a MOSFET the terminals are drain, gate, source and body, in that order. W and L are in µm and `m` is the netlist multiplier. For a poly resistor the third terminal is the substrate. The poly length is the modeled electrical length before folding. For a capacitor the two dimensions describe its modeled plate geometry.
- [Board](external.csv) gives one row per component or equivalent at a 1 MHz dial setting in DX. The three transformer rows list P1, P2, P3, S4 and S6 in order. Read their winding models in [42IF104](../../xschem/can_42if104.sch) and [42IF106](../../xschem/can_42if106.sch). Net names `net6` through `net9` on the board represent the four individually unconnected terminals. Winding loss, stray capacitance, switch equivalents and test loads are labeled separately. Do not add their values a second time when using measured hardware.
- A0 through A5 represent [analog path models](../../xschem/tt_analog_path.sch) XP0 through XP5 inside XIC1. The blue blocks lead from the board to the core through the equivalent on sheet 02. `CORE/XIF/XAGC/XFB` in the parts list means XIC1 → XCORE → XIF → XAGC → XFB in the hierarchy. The colon in a terminal name separates its scope from its local node. The [nominal parameters](../stage05e/receiver/trial/nominal.json) carry the full precision behind the rounded drawing values.

## Check or regenerate

Run at the repository root. Python 3.10 or later is sufficient for the service SVG, area sketch and CSV files.

```bash
python docs/service/draw.py
```

The generator reads the archived SPICE deck, expands the hierarchy to the service components, and associates the drawn terminals with the corresponding ordered SPICE pins. It follows wire segments through branches and across sheet boundaries. It checks component coverage, rail ties, shorts, split nets and the nominal external passive values. The expected summary is **155 components, 82 nets, 107 core devices**. The component total includes 42 external parts and equivalents plus the six analog paths. The check covers the drawing. Physical connectivity still requires layout extraction and LVS.

Use `python docs/service/draw.py --pdf --xschem` to also rebuild the printable sheets and the two hierarchy views. This uses Inkscape, Poppler's `pdfunite`, Xschem and the project's `xschemrc`. Use DejaVu Sans for the reference rendering. The [05F verification guide](../stage05f/README.md#reproduce-the-decision) covers the electrical lock and receiver tests.

The [area sketch](four-tiles.svg) applies the [existing estimation method](../../scripts/area_stage03.py) to each block. It budgets 1.1 times MIM body area, a 1.2 µm pitch and 4.16 µm end allowance for poly, and three times MOS gate area, then multiplies the sum by 1.25 for routing. Block positions illustrate a first placement attempt. The grey residual area is an accounting balance. Actual design-rule spacing, matching, pad access and guard structures depend on layout.
