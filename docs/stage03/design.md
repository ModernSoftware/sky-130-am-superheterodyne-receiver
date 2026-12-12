# Stage 03 circuit and implementation limits

Stage 02 exposed two separate issues: excessive IF swing can overload the peak detector, and its PMOS audio follower has a load-dependent operating point. This stage adds feedback to the second IF booster, replaces the peak detector with a carrier-derived product detector, and uses a compensated MOS amplifier as the audio voltage follower. The RF mixer and external three-can topology are retained. This is still schematic-level development, with a controlled test LO.

## Signal path

The linear IF node `det_in` feeds two branches. One passes through a CMOS inverter with equal input/feedback resistors (`RISO`), then carries the AM waveform into a balanced MOS switching mixer. This inverting unity-gain stage reduces reverse injection from the detector. The other branch AC-couples into a self-biased CMOS limiter followed by a restoring inverter. Those two outputs supply the complementary switching phases directly; the product mixer contains no additional carrier-buffer pair. Multiplication by that carrier moves the AM envelope to baseband. Two RC low-pass sections reject the switching products; the new amplifier buffers the filtered voltage.

This is a **quasi-synchronous detector**, not a PLL carrier-recovery system. It relies on a sufficiently strong retained AM carrier. Delay in the limiter path, its bias, and input amplitude affect recovered gain and distortion. Limiting the signal itself would remove the amplitude information: the schematic deliberately keeps the linear signal branch separate. The checked-in limiter still fails the low-supply and slow/cold distortion screens. Its first output is an analog phase, so insufficient switching drive remains a hypothesis under investigation.

`RGAIN` and `RGBACK` bound the second IF booster gain. The first booster and RF/IF front end still have process/supply-dependent gain. This change improves headroom; it does **not** provide AGC or constant volume. Sensitivity, 9/10 kHz adjacent-channel blocking, and large-signal behavior remain separate receiver requirements. The current three-station experiment uses 20 kHz spacing.

An isolated DC-input diagnostic exposed feedback through the original shared signal/carrier path. A physical linear buffer together with removal of two redundant carrier inverters made that isolated test quiet. The default-tolerance full-receiver negative control still showed residual bursts, so numerical convergence remains a separate gate; isolation alone is not evidence of a complete fix. The retained experiments are in [diagnostics](diagnostics/README.md).

The detector input capacitor and shunt capacitor reduce the differential-pair drive. A resistively loaded, biased MOS switching quad performs the product. There is no ideal multiplier, diode, op-amp, ADC or external active detector hidden inside the chip symbol. The behavioral AM source and controlled LO are test fixtures outside the chip.

The audio buffer uses an NMOS differential pair, PMOS current-mirror load, common-source output stage and Miller compensation. Its negative input is visibly connected to its output in the parent drawing. It buffers the detector's DC voltage, rather than forcing every corner to the same arbitrary DC reference. The existing 500 Ω pad path remains outside that feedback loop. Consequently a 10 kΩ load has an expected additional factor of 10000/(10000+500), approximately −0.42 dB. It is an amplifier-input output, not an 8 Ω speaker driver.

## The same six analog connections

| Pin | Function in this experiment |
|---|---|
| io_a0 | RF input |
| io_a1 | Controlled test LO; reserved for the later oscillator/tank interface |
| io_a2 | Buffered audio |
| io_a3 | IF drive to the external coupled-tank network |
| io_a4 | IF return |
| io_a5 | Last external tuned load, driven and sensed on chip |

The product detector's carrier is obtained internally from the IF signal, so it consumes no new package pin. Supply and ground are the existing supply connections. The 500 Ω/5 pF pad-path approximations are preserved for every analog pin. They are assumptions to revisit against the selected shuttle's actual integration, not extracted pads.

## Physical passive models and area

All intended silicon R/C elements in the new hierarchy instantiate SKY130 device models: `sky130_fd_pr__res_xhigh_po_0p35` for precision poly and `sky130_fd_pr__cap_mim_m3_1` for MIM capacitors. The board components, transformer equivalents and shared pad-path approximations remain explicit ideal testbench elements. The wrapper symbols expose resistor substrate connections and retain ordinary R/C graphics.

The poly geometry uses the model's 2000 Ω/square sheet value and end correction. The MIM geometry uses its 2 fF/µm² area term, 0.19 fF/µm perimeter term, and metal-width correction. These are nominal geometry conversions, not fabricated-value guarantees. The unmodified upstream models include resistor voltage/temperature dependence, resistor substrate capacitance, and MIM series resistance. The two-terminal MIM model does **not** supply a full extracted bottom-plate/substrate/interconnect network. That remains a post-layout task.

For the pinned upstream fallback, MOS corners change independently of the **typical R/C process** and explicitly zero resistor mismatch. Those runs must not be described as full correlated process corners or Monte Carlo yield. Installed PDK libraries use their own corner preparation; record and verify that configuration separately. The raw model source and SHA-256 hashes are recorded with simulation results.

`area_stage03.py` walks the actual hierarchy and reports every intended silicon device in `device_inventory.csv`. It excludes the external transformers and the shared pad model. The current 71 pF has approximately 35,290 µm² of MIM drawn plate area; this alone nearly fills two analog tiles. A planning estimate including explicit device/spacing/routing allowances is approximately 66,800 µm². Four tiles provide approximately 75,150 µm², leaving only about 8,300 µm² by that estimate for the physical LO and unmodeled integration overhead. **Four tiles is a candidate budget, not a demonstrated fit.** Two tiles is not a credible target for the current topology.

Long high-value resistors require a layout plan, likely multiple series segments. A model instance with a long `l` is not a ready-to-place compact serpentine cell. Segment contacts, substrate coupling, matching, guard rings and routing will change area/parasitics; these must be re-extracted and simulated. For LVS, compare the extracted silicon against the core, excluding the board and shared analog-path test models. The final source netlist must represent the actual segmented resistor and capacitor geometries. No LVS run or layout has been produced in this stage.

No metal-5 capacitor stacking or free overlap with active devices is assumed to make the estimate fit.

## Gates still open before tapeout

- Physical oscillator startup, amplitude, tracking and the one-pin tank interface.
- Gain control/dynamic range, noise, mismatch, blocker/image rejection and RF preselector integration.
- Full device terminal-stress review; switching transients can exceed a rail even when audio looks clean.
- Independent passive process variation and transformer/pad tolerance sweeps.
- A real Magic floorplan and passive segmentation; DRC/LVS and extracted simulations.
- Final shuttle wrapper, supply limits, area reservation and output-load contract.

The recorded stage is useful when these limits remain visible. It should not be labeled tapeout-ready or receiver-grade on the basis of a single recovered tone.

## Primary references

- [SKY130 device details and passive model specifications](https://skywater-pdk.readthedocs.io/en/main/rules/device-details.html)
- [TinyTapeout analog specifications and tile dimensions](https://tinytapeout.com/specs/analog/)
- [Pinned SKY130 primitive source](https://github.com/google/skywater-pdk-libs-sky130_fd_pr/tree/f62031a1be9aefe902d6d54cddd6f59b57627436)
- [ngspice guidance for SKY130 and KLU](https://ngspice.sourceforge.io/applic.html)
