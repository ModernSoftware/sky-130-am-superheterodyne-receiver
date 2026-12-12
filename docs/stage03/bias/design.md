# What changes and why

## The problem is operating current, not the absence of temperature diodes

In Stage 03c, the same gate voltage drives the NMOS and PMOS of each analog inverter. Its quiescent current depends strongly on how much their conduction ranges overlap at the available supply. The recorded slow/cold/low-supply point reduces the first booster's current from 1.61 µA to 0.155 µA. At that point the IF amplitude becomes too small for reliable carrier-derived demodulation.

Stage 03d separates the PMOS gate bias from the signal. An NMOS converts input voltage to output current, and a PMOS mirror supplies a defined load current. The existing large output-to-input resistors establish DC gate bias. The current reference is a resistor-fed diode-connected NMOS, a matching NMOS sink, and a diode-connected PMOS. It has a direct supply-to-ground startup path; unlike a self-biased beta multiplier, it does not rely on an added startup circuit to leave a zero-current equilibrium.

Approximately, the reference current is `(VDD − VGS(reference NMOS)) / RIFREF`. This is neither a bandgap nor a constant-gm reference. Supply, temperature, resistor process and mismatch still affect it. The point is to avoid the severe inverter-current collapse; the measured corners determine how well it succeeds. No external bias pin is required.

## Physical stages

| Stage | NMOS W/L (µm/µm) | PMOS load | Other change |
|---|---:|---|---|
| First tuned-node driver | 60/2 | 10 parallel 4/2 devices | Existing 10 MΩ bias feedback |
| Final tuned-load stage | 20/2 | One 4/2 device | One 15 kΩ NMOS source resistor |
| Two IF boosters | 4/2 each | One 4/2 each | Existing coupling and feedback networks |
| Linear IF isolation | 20/2 | Four parallel 4/2 devices | Existing equal 100 kΩ input/feedback resistors |
| Shared reference | Two NMOS 4/2, PMOS 4/2 | — | Physical 240 kΩ poly resistor |

All use `sky130_fd_pr__nfet_01v8` / `pfet_01v8`. Resistors and capacitors use the existing physical SKY130 poly/MIM wrappers. The current mirrors use explicit multiplicity. Final layout must implement suitable unit devices, matching, well/body ties and routing; the drawings are not a layout.

The tuned-node drivers remain high-output-impedance current stages. Substituting low-impedance voltage buffers at these nodes would load the resonators. The new AC fixture retains all three external cans, their damping, source loading and pad RC to check the resulting filter shape.

The RF mixer, carrier limiter, product detector, audio low-pass and compensated audio buffer remain the Stage 03c versions. The controlled test LO is still external to the silicon design. The 10 kΩ/100 kΩ audio loads represent an external amplifier input, not an 8 Ω speaker.

## External coupling and startup correction

The first current-biased candidate retained 100 nF for all three external DC-blocking capacitors. Its final IF stage did not settle in the 50 ms power-up test. The return-pin coupling capacitor and 10 MΩ feedback resistor also produced a poorly damped low-frequency loop: the local voltage-return estimate was about 13° at 3 Hz. This is separate from the 455 kHz selectivity and was invisible in powered-DC-start AM simulations.

The selected board uses **CLINK=100 pF** (`CLINKVAL`), between the second can's secondary and the IF return pad. **CB1 and CB3 remain 100 nF** (`CBLOCK`). Smaller CLINK moves the input-side low-frequency pole and improves the local phase-margin estimate to about 73°. A capacitor-value sweep and full loading/corner checks accompany the change. The selected AC bandwidth remains about 10.2–10.5 kHz; the nominal IF voltage gain is about 0.46 dB lower. This changes one external component, with no extra pad or on-chip area.

The initial 100 nF-link receiver runs are retained in `receiver/`; the selected 100 pF-link results are in `receiver_link100p/`. Initial AC files use `biased_`; selected files use `link100p_`. Each set must be evaluated with its actual board capacitance.

## Pins and area

The same six analog signal pins and three transformer cans remain. Internal capacitance stays **53 pF**. No new capacitor is added for the bias circuit. The hierarchy-derived estimate is about **54,797 µm²**, leaving about **20,353 µm²** in the existing 75,150 µm² four-tile planning rectangle. This is not an extracted or DRC-clean floorplan, and does not establish a one/two-tile fit or a final four-tile fit with the LO.

The only newly shared electrical connection is internal `bp`, shown with labels to avoid crossing the signal wiring repeatedly. Signal connections remain drawn as wires.

## Meaning of the screens

The fast IF fixture replaces the mixer only at its output with an ideal AC source and 100 kΩ series resistance. The source is a test fixture; it is not inside the proposed silicon. It uses LO=0 and includes a DC termination for the otherwise unused RF pad. It cannot measure switching-mixer conversion, RF sensitivity, noise or antenna loading.

Forty-five DC/AC points cover five MOS corners × 1.71/1.8/1.89 V × −20/27/85 °C. The upstream-model path uses typical R/C and zero mismatch. This is not a full passive-corner or Monte Carlo signoff. The full RF transients then test selected operating points with the same 30 µV peak, 50%-modulated stimulus used previously.

The local voltage-injection tests preserve DC bias and downstream loading. They are **local voltage-return estimates**, not a general two-injection return ratio or proof of multi-loop stability. Startup and no-input controls provide complementary transient evidence; extracted stability remains future work.

External 100 nF coupling capacitors take appreciably longer than the short RF test's settling window to charge from an unpowered state. The RF tests begin from solved powered DC; the separate startup tests begin with VDD=0. These are different experiments, and passing the former cannot substitute for the latter.

## Device documentation

The model operating ranges are documented in the [official SKY130 device details](https://skywater-pdk.readthedocs.io/en/main/rules/device-details.html). The simulations retain pinned model provenance in their JSON results. Model-supported voltage ranges do not replace final terminal-stress, reliability, layout and shuttle checks.
