# Stage 05F · Frozen six-pin AM receiver

[Editable radio](../../xschem/receiver_stage05e_tb.sch) · [Chip](../../xschem/receiver_stage05e_chip.sch) · [Audio board](../../xschem/audio_lpf_s5b.sch) · [Circuit lock](../../config/stage05f.json) · [Results](results.csv)

**Use this schematic baseline for the next experiment.** The SKY130 core, six analog connections, tuned antenna, oscillator, AGC and three Australian IF transformers retain the [merged 05E design](../stage05e/receiver/README.md). The only electrical changes are **CFA from 3.6 to 3.0 nF** and **CGA from 1.3 to 1.6 nF** in the first external audio section. The layout and tapeout decision is open.

## What changed and why

1. Reproduce the strong cold case with the original audio board. At −20 °C the final pad distortion is 4.82%, but the filter raises it to 5.28%. The second harmonic dominates. Control drift has already fallen to about +0.02 mV/ms.
2. Adopt the pair previously tested as the [05E filter trial](../stage05e/receiver/trial). With the modeled followers, the board's gain at 2 kHz relative to 1 kHz changes from +0.77 to −0.34 dB. The nominal 1 kHz level falls by 0.63 dB and the 4 kHz station by 1.07 dB. No IF retuning is involved.
3. Verify both sides of the dial, signal levels, the three-station case, a blocker and the selected operating points on this board. The [six existing full runs](../stage05e/receiver/trial) and [ten additional full runs](measurements) use the same component set. The review checks each against the corresponding 05E stimulus, parameters and measurement window.
4. Keep the circuit fixed. The lock records the normalized Xschem netlist, passive geometry wrappers, upstream model revision, configuration files and capacitor pair. Reuse the same top sheet for both revisions. The 05F runner selects the new pair automatically. The original 05E runner retains its old defaults for comparisons.

![Settled distortion at two temperatures and 9 kHz station separation](comparison.svg)

## Receiver limits

| 1 MHz, 6 µV peak, 50% AM | 05F early H2–H5 | 05E settled | 05F settled | 05F settled tone |
|---|---:|---:|---:|---:|
| [27 °C](../stage05e/receiver/trial/strong.json) | 6.18% | 3.30% | 2.92% | 6.019 mV peak |
| [−20 °C](../stage05e/receiver/trial/cold_strong.json) | 6.29% | 5.28% | 4.65% | 7.088 mV peak |

Both strong-signal tests still exceed 5% during the early 1.5–3.5 ms window. The final window for those two runs is 5.5–7.5 ms. All other cases use 1.5–3.5 ms. The cold IF envelope before detection remains near 5.04%. The improvement is at the board output. These measurements start with a powered receiver and do not establish cold-start behavior from zero supply.

The nominal tone is **3.918 mV peak at 0.34%**. The [weak station](measurements/weak.json) still passes, with a small tradeoff from 0.305 to 0.284 mV peak and from 0.91% to 0.96% H2–H5. The nominal receiver supply current is 0.590 mA, or about 1.06 mW at 1.8 V. This excludes a physical board amplifier. These tone tests do not establish noise-limited sensitivity.

**13 of 16 final windows meet the original targets.** The three misses all have a stronger station 9 kHz away. At +9 kHz and +20 dB the wanted carrier leads by only 0.33 dB at IF_OUT. The AGC acts on both carriers. Keep these tests in the regression suite even though the baseline accepts that limitation.

| Neighbor level relative to wanted | Offset | 05F margin, dB | Result |
|---|---|---:|---|
| Equal | [−10](measurements/minus10.json) / [+10](measurements/plus10.json) kHz | 43.06 / 42.45 | Both pass |
| Equal | [−9](measurements/minus9.json) / [+9](../stage05e/receiver/trial/plus9.json) kHz | 32.80 / 32.48 | Both pass |
| +10 dB | [+9 kHz](../stage05e/receiver/trial/mid9.json) | 17.46 | Miss |
| +20 dB | [−9](measurements/hot_minus9.json) / [+9](measurements/hot9.json) kHz | −6.19 / −7.09 | Both miss |
| +20 dB | [+20 kHz](measurements/blocker.json) | 47.98 | Pass |

The [05E criteria](../stage05e/receiver/README.md#how-to-interpret-the-results) still apply. Single-station distortion is the root sum of squares of harmonics two through five divided by the fundamental. It excludes noise. For multiple stations, the margin compares the wanted audio line with the largest other 500 Hz bin through 20 kHz. A negative margin means the unwanted line wins. The ordinary screen requires more than 20 dB and the adjacent targets are at least 30 dB at ±9 kHz and 35 dB at ±10 kHz. The 3.5 kHz modulation of a strong neighbor is inside the wanted audio band. A narrower audio filter would also remove useful program material. Keep this limitation explicit in future comparisons.

### Board tolerances

Specify **±0.1% for the four filter resistors and ±1% for the four filter capacitors**, or measure and select parts. Across all 256 high/low combinations, the projected cold distortion is 4.58–4.71% and the equal +9 kHz margin is 31.77–32.86 dB. Looser ±1% resistors and ±5% capacitors reach 5.02% and 29.20 dB in the [earlier projection](../stage05e/receiver/README.md#tolerances-for-the-trial-pair-and-the-rest-of-the-filter).

Only the full receiver columns in [results.csv](results.csv) determine a pass. The last three columns project fixed measured pad spectra through the linear audio filter, first at nominal RC values and then at the tolerance endpoints. Finite-window transients and load changes can make these projections differ from the full run. For example, in `three_low` the projected nominal margin is 61.50 dB and the measured margin is 47.05 dB. The AC cross-check verifies the filter transfer function. It cannot establish receiver yield.

## Electrical handoff

The [netlist](../../xschem/simulation/receiver_stage05e_tb.spice) and [resolved nominal parameters](../stage05e/receiver/trial/nominal.json) define the circuit. The names below refer to the receiver model. Actual shuttle pad assignments still need verification.

| Analog connection | Function | Board connection |
|---|---|---|
| io_a0 | RF input | 240 µH tuned antenna through 10 nF. At 1 MHz in DX mode the dial sets 92.269 pF, with 8 pF stray modeled separately. |
| io_a1 | LO tank | 100 µH external tank. At 1 MHz RF set 114 pF, plus 3 pF modeled board stray, for a 1.455 MHz target. |
| io_a2 | Biased audio | 100 kΩ termination in parallel with the input to XLP. Use a high-impedance load. |
| io_a3 | IF drive | 100 nF to the T1 primary tap, 42IF104. |
| io_a4 | IF return | 100 pF from the T2 secondary, 42IF106. |
| io_a5 | IF output | 100 nF to the T3 full primary, 42IF104. |

VDD and VGND are separate. The 455 kHz network keeps the [05C settings](../../config/stage05c.json). T1 and T2 couple through **1.8 pF**. CTA, CTB and CTL model 176, 172.8 and 172.5 pF respectively, each with 3 pF additional modeled stray. Shunt resistances are 10 MΩ, 10 MΩ and 1 MΩ. These values describe the model. Account for any capacitance already fitted in the cans and board parasitics before adding capacitance on a physical board. Use the actual transformer pin drawing when wiring.

| XLP section | Series resistors | Feedback capacitor | Grounded capacitor |
|---|---|---|---|
| A | RA1, RA2 each 33.2 kΩ | CFA 3.0 nF | CGA 1.6 nF |
| B | RB1, RB2 each 33.2 kΩ | CFB 11 nF | CGB 130 pF |

Each [external follower](../../xschem/follower_s5b.sch) is a single-pole model with DC gain 100,000, 3 MHz gain-bandwidth, 50 Ω output resistance and 4 pF input capacitance. The output drives 100 kΩ in parallel with 100 pF. Verify the actual follower, bias range and parasitics on the bench, especially at CGB.

## Reproduce the decision

Run from the repository root in the existing virtual environment. The first two commands work offline with the Python dependencies. The netlist command requires Xschem. The optional AC sweep needs ngspice and no PDK.

```bash
python scripts/run_stage05f.py
python scripts/review_stage05f.py
python scripts/run_stage05f.py --check-netlist
python -m unittest discover -s tests
python scripts/review_stage05f.py --verify-rc
```

The review writes `results.csv`, `comparison.svg`, `devices.csv` and `listening.wav` under `build/stage05f/review/`. Start at low volume. The file repeats the final 2 ms of the nominal station, then an equal neighbor at +9 kHz, then a neighbor 20 dB stronger at +9 kHz. The clips use the saved complex audio bins with common gain.

To compare both filters on the **same existing 05E cold pad**, use the archive below or substitute an original cold GUI `result.json`. This short replay needs only ngspice.

```bash
python scripts/run_stage05f.py --scene cold_strong \
  --replay-pad docs/stage05e/receiver/measurements/cold_strong.json
```

### Optional full simulation

Choose either batch or GUI. The scene presets include signal level, frequency, corner, temperature, supply and settling time. Use `--help` to list all 16. For the long cold transient in batch mode, run

```bash
pdk="$PDK_ROOT/sky130A/libs.tech/ngspice/sky130.lib.spice"
python scripts/run_stage05f.py --scene cold_strong --pdk-library "$pdk" --reuse
```

For Xschem, finish reading any previous 05E GUI waveform first. The same generated includes and raw data file are used by both revisions. Simulate once from the top sheet, then close Xschem before readback. The subshell returns to the repository root automatically.

```bash
pdk="$PDK_ROOT/sky130A/libs.tech/ngspice/sky130.lib.spice"
radio=(--scene cold_strong --pdk-library "$pdk")
python scripts/run_stage05f.py "${radio[@]}" --prepare-only
(
  cd xschem && xschem --rcfile xschemrc \
    -N receiver_stage05e_gui.spice receiver_stage05e_tb.sch
)
python scripts/run_stage05f.py "${radio[@]}" --read-gui
```

The shared engine labels the single-station scene `nominal`. Check the 05F preset printed above it. Results use the existing `build/stage05e/receiver/trial_filter/` cache, separate from the original filter. Read back and save GUI results before preparing another case. A known miss still returns a nonzero exit status.

Archived runs use ngspice 44.2 with the pinned [SKY130 models](../../models/README.md), typical passive models and zero mismatch. For that configuration use `python scripts/fetch_models.py` and replace `--pdk-library "$pdk"` with `--raw-models _deps/sky130_fd_pr`. An installed PDK can give slightly different numbers. The historical 05E `hot_minus9` reference used the GUI deck, as recorded in the [05E notes](../stage05e/receiver/README.md).

The ten new batch logs warned that the global ngspice `spinit` was missing. The local project `.spiceinit` loaded and the runs used KLU with the requested compatibility settings. A second startup check with the global script restored reproduced every saved column through 1 µs for all ten cases. That comparison covers only startup.

## Where the freeze ends

The [device inventory](devices.csv) comes from the core hierarchy. It totals 70.5 pF and an estimated **71,033 µm²** with the project's placement and routing allowances. The four-tile planning rectangle leaves **4,117 µm²** before actual layout. The IF chain, detector and AGC together account for about 62,643 µm². The largest capacitor is the 12 pF AGC hold capacitor, about 77 µm on a side. Each 10 MΩ modeled poly resistor has about 1.75 mm of electrical length.

The [FF, 1.89 V test](measurements/fast_high.json) passes its audio screen, but the monitored mixer clock inverter reaches about 1.92 V absolute drain-to-source voltage. The schematic freeze does not qualify that supply range.

- **If the next experiment is Magic**, first try fitting those passives with contacts, folds, guards and routing. Compare the extracted RCs and leakage with the schematic. Before submission, verify the shuttle wrapper, full pin and supply limits, startup, mismatch, noise, alignment, device terminal stress, DRC, LVS and extracted receiver performance.
- **If the next experiment is a discrete radio**, keep it on a separate branch. Compare measured resonance, loaded Q, injection level and pad-equivalent signals with this reference. Hand-wound coils can be evaluated independently.

A change to topology, values or active devices belongs in a new revision. Retain 05F as the reference for either path.
