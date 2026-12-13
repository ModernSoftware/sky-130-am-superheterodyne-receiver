# Stage 05 • Tuned RF input and receiver integration

[VM experiments](running.md) · [Downloadable tuning dial](dial.html) · [Receiver schematic](../../xschem/receiver_stage05_tb.sch) · [Ferrite loop](../../xschem/antenna_s5.sch) · [Stage 04 reference](../stage04/README.md)

The Stage 04 board used a low-impedance RF source. This experiment replaces it with an induced voltage in a lossy 240 µH ferrite winding. The 10 nF blocking capacitor feeds the same io_a0 pad and SKY130 mixer. The six-pin chip, one-pin oscillator, three IF transformers, detector and audio buffer are unchanged. The antenna and gain switch are board components.

![Two gain settings across the AM dial](antenna.svg)

## One dial, two tuning sections

At each dial frequency the program sets the RF capacitor and looks up the shaped LO section from [Stage 04](../../config/stage04.json). The LO target remains 455 kHz above the wanted carrier. Only the RF sources carry periodic excitation in the receiver transient. The LO frequency comes from the oscillation of the loaded circuit.

The RF winding has series resistance R = 2πfL/Q at the selected frequency, using Q = 60 by default. A sweep holds that resistance fixed. The tuning algorithm cancels the susceptance of the series winding, 8 pF stray and loaded coupling branch at the dial frequency. The branch includes the 10 nF capacitor, split 5 pF pad, 500 Ω path and a first estimate of 1 MΩ in parallel with 0.25 pF at the gate. The antenna voltage peak can differ slightly from the susceptance zero.

| Dial | RF section | LO section | Target LO | Image | DX bandwidth | Image rejection |
|---:|---:|---:|---:|---:|---:|---:|
| 530 kHz | 362.38 pF | 267.27 pF | 985 kHz | 1440 kHz | 9.28 kHz | 51.23 dB |
| 1000 kHz | 92.27 pF | 114.00 pF | 1455 kHz | 1910 kHz | 18.41 kHz | 43.16 dB |
| 1800 kHz | 19.32 pF | 41.83 pF | 2255 kHz | 2710 kHz | 37.29 kHz | 35.73 dB |

The table uses the passive AC model. The required plate laws differ. Sweeping two arbitrary identical capacitor sections together will not realize those settings. Actual windings, parasitics, capacitor ranges, padding, trim and LO alignment need bench measurements. All voltages refer to explicitly identified electrical nodes. Converting induced EMF to field strength requires ferrite and winding data.

## Selectivity and gain

The [62 AC sweeps](ac.csv) cover 31 dial positions in each setting. Each uses ngspice and the Xschem winding and pad. An independent complex network calculation checks magnitude and phase over the RF sweep. The Stage 04 LO column is a prior startup measurement for the same dial setting. The [12 SKY130 checks](mixer.csv) connect the transistor mixer and hold its LO input at either rail. At 1 MHz they give 54.18 V/V and 43.12 dB image rejection. At the top of the dial the DX peak shifts to 1804.75 kHz, a reason to check alignment with real loading.

**DX** uses a 100 MΩ shunt to approximate an open switch. **Local** connects 10 kΩ across the tank to reduce strong signals. At 1 MHz this drops gain by 19.3 dB but broadens the response to 170.47 kHz. Image rejection falls to 23.94 dB. This is a two-position manual control. Automatic gain regulation remains open.

At a 1 MHz dial setting, the 1910 kHz image produces the same nominal IF as the wanted station. The antenna must suppress it before conversion. By contrast a 1020 kHz station reaches 435 kHz after mixing. The antenna alone gives 7.62 dB rejection. When that station induces ten times the voltage, it is still about 12.38 dB stronger at the gate. The final comparison belongs at the recovered audio output.

## What the noise estimate means

The passive deck integrates gate voltage noise over RF ±5 kHz. It independently checks ngspice against the one-sided equilibrium noise density from the real part of the impedance seen at that node. At 1 MHz in DX the result is 3.535 µV RMS at the gate, equivalent to 65.14 nV RMS at the induced source using the center gain. The 0.60 µV peak reference carrier has about 16.3 dB carrier-to-noise ratio in this passive model. The fixed-LO mixer runs give about 3.387 µV RMS at the RF gate.

These numbers exclude switched noise folding, IF and detector noise, atmospheric noise and other real stations. The smallest recovered deterministic tone is insufficient to specify sensitivity. A receiver sensitivity specification needs a defined output SNR or SINAD criterion and a calibrated source.

## Full receiver criteria

The [receiver runner](../../scripts/run_stage05.py) measures the final 2 ms after a 0.5 ms lead-in. It reuses the Stage 04 oscillator, translation and audio checks. Single-station audio must exceed 100 µV peak with harmonics 2–5 below 5%. With interferers the wanted tone must exceed 100 µV peak and each other station tone by more than 20 dB. With RF removed, the largest audio bin through 20 kHz must stay below 1 µV peak. RF-off is a deterministic feedthrough control. A standalone image run reports leakage without requiring a useful wanted tone.

The reference powered cases start near 1.8 V. The separate cold-start option retains the full switching circuit and can measure a later window. Time to usable audio after an actual power ramp, the five [Stage 04 stress trims](../stage04/README.md), process and layout checks remain open.
