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

The [receiver runner](../../scripts/run_stage05.py) measures the final 2 ms after a 0.5 ms lead-in. It reuses the Stage 04 oscillator, translation and audio checks. Single-station audio must exceed 100 µV peak with harmonics 2–5 below 5%. For scenes with interference, the wanted tone must exceed 100 µV peak. The station-tone comparison is retained. After observing a beat that the station tones missed, we added a conservative engineering screen. The wanted tone must exceed **every other 500 Hz bin through 20 kHz by more than 20 dB**. These scenes have coherent audio frequencies over the 2 ms window. This criterion also counts harmonics and near-ultrasonic lines. It is a project design choice, independent of any broadcast standard. With RF removed, the largest audio bin through 20 kHz must stay below 1 µV peak. RF-off is a deterministic feedthrough control. A standalone image run reports leakage without requiring a useful wanted tone.

The reference powered cases start near 1.8 V. The separate cold-start option retains the full switching circuit and can measure a later window. Time to usable audio after an actual power ramp, the five [Stage 04 stress trims](../stage04/README.md), process and layout checks remain open.

## Powered receiver measurements

**Six of nine powered cases passed.** The +10 kHz neighbor, +20 dB blocker and strong signal in DX miss the screen. All nine oscillators ran inside the ±5 kHz tuning window.

The [case table](receiver.csv) and [detailed data](receiver.json) use ngspice 44.2 and the pinned upstream SKY130 core devices and passive includes at TT, 27 °C and 1.8 V. Each JSON entry records the input hash, LO, gate amplitudes, recovered tones and 40 audio bins from 500 Hz through 20 kHz. All input amplitudes below are **peak induced EMF per carrier**. The selected audio values are peak AC voltages on the 100 kΩ load.

![Equal-strength 980, 1000 and 1020 kHz stations with the dial at 980 kHz](three_low.svg)

At a 1000 kHz dial setting the nominal 0.60 µV carrier produced 32.53 µV at the mixer gate. The oscillator averaged 1455.017 kHz, the mixer delivered 71.93 µV at 455.017 kHz and the filtered IF measured 538.03 µV. The recovered 1 kHz tone was 3.852 mV peak with 0.274% harmonics 2–5.

| Scene | Wanted audio | Other station tones below wanted | Strongest other bin | Raw margin | Estimated margin with filter |
|---|---:|---:|---:|---:|---:|
| Three equal stations, select 980 kHz | 2.894 mV at 4 kHz | ≥74.9 dB | 20 kHz | 36.7 dB | 65.2 dB |
| 1910 kHz image, equal EMF | 3.853 mV at 1 kHz | 44.7 dB | 3.5 kHz | 44.7 dB | 45.1 dB |
| 1010 kHz neighbor, equal EMF | 3.810 mV at 1 kHz | 34.1 dB | 10 kHz | **13.1 dB** | 24.8 dB |
| 1020 kHz blocker, +20 dB EMF | 3.835 mV at 1 kHz | 41.7 dB | 20 kHz | **19.0 dB** | 42.0 dB |

The single-interferer scenes tune 1000 kHz. The neighbor carries a 3.5 kHz tone. With an equal image, the two translated carriers fall within the same IF resolution interval. The audio tones distinguish the stations. The two IF projections in that case cannot attribute energy to one station each.

![The 1010 kHz neighbor generates strong components at 6.5 and 10 kHz](adjacent.svg)

**Why the neighbor misses the screen.** The other station's 3.5 kHz audio is only 75 µV peak. Its carrier also beats with the wanted signal, producing 843 µV at 10 kHz and 771 µV at 6.5 kHz. The second line is consistent with the 10 kHz spacing minus 3.5 kHz modulation. A check restricted to the station tones misses both. With the +20 dB blocker, the 20 kHz beat is 428 µV. That point narrowly misses the conservative wideband screen.

**Filter experiment.** For each measured bin, the last column applies the ideal magnitude of a fourth-order Butterworth low-pass at 4.8 kHz, then finds the strongest remaining unwanted line. This would attenuate 4 kHz by 0.91 dB, 6.5 kHz by 10.90 dB and 10 kHz by 25.51 dB. This calculation excludes loading, filter noise, distortion and tolerances. There is no such filter in the schematic or in the pass flag.

## Input range and next experiment

At 0.060 µV the deterministic model still produced 281.5 µV peak at 1 kHz with 1.145% harmonics. The input carrier is only 42.4 nV RMS, below the passive input-equivalent noise estimate of 65.14 nV RMS over 10 kHz. A clean transient at this level cannot demonstrate reception in noise. With RF removed the largest measured audio bin was 2.00 nV peak.

At 6.0 µV, DX produces 325.37 µV at the gate and 13.00 mV audio with **22.12%** harmonics 2–5. Local reduces the gate signal to 35.42 µV and delivers 4.209 mV audio with **0.319%** harmonics. This validates manual overload relief at one frequency. It does not establish continuous dynamic range or an AGC threshold.

The next circuit experiment should test the audio filter under load and repeat both signs of the 9 and 10 kHz offsets. At 9 kHz spacing, a 3.5 kHz modulation sideband can land at 5.5 kHz, where the candidate filter gives only 6 dB of attenuation. Check the IF response and gain distribution before committing to additional on-chip components.
