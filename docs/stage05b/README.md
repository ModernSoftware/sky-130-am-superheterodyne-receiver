# Stage 05B · Loaded audio low-pass filter

[Run the short experiments](running.md) · [Full Xschem board](../../xschem/receiver_stage05b_tb.sch) · [Replay bench](../../xschem/receiver_stage05b_replay_tb.sch) · [Switched measurements](receiver.json)

The Stage 05 detector delivers both the selected audio and beat products from carriers that survive the IF strip. A +10 kHz neighbor carrying a 3.5 kHz tone produces strong lines at 10 and 6.5 kHz. With 9 kHz spacing the lower product moves to 5.5 kHz, close to the audio we want to keep.

## Circuit

**XLP is an external board experiment on io_a2.** It adds no analog pins or silicon area to the six-pin receiver. The estimated Stage 04 die area leaves limited room for more capacitors. The four board capacitors here total 5.10 nF. Even their plate area alone at the project's approximate 2 fF/µm² would be about 2.55 million µm². Moving an audio filter onto the chip would require a different design.

The existing SKY130 audio buffer and split TT pad drive the original 100 kΩ termination in parallel with XLP. The filter drives a separate 100 kΩ load and a 100 pF cable/input estimate. It passes the roughly 0.71 V bias. The plots remove the mean for measurement. A following amplifier must accept that bias or provide AC coupling.

Two unity-gain Sallen-Key sections approximate the fourth-order 4.8 kHz Butterworth target. In each section the feedback capacitor runs from the junction of the two resistors to the follower output. The grounded capacitor sits at the noninverting input. The lower-Q section comes first to limit internal peaking.

| Section | Both resistors | Feedback C | Ground C | Approx. pole frequency | Approx. Q |
|---|---:|---:|---:|---:|---:|
| A | 32.4 kΩ | 1.10 nF | 910 pF | 4.90 kHz | 0.549 |
| B | 32.4 kΩ | 2.70 nF | 390 pF | 4.76 kHz | 1.309 |

For equal resistors and an ideal follower, let $C_g$ include the 4 pF input capacitance. Then $f_0 = 1/(2\pi R\sqrt{C_f C_g})$ and $Q = \sqrt{C_f/C_g}/2$. Pad impedance, follower bandwidth and output load enter the circuit simulation.

Open [XLP](../../xschem/audio_lpf_s5b.sch) and then [XFA or XFB](../../xschem/follower_s5b.sch). Each board follower is a **linear, single-pole model** with open-loop gain 100,000, 3 MHz gain-bandwidth product and 50 Ω open-loop output resistance. These are design assumptions. The executable [component values](../../config/stage05b.json) are editable. The model has no supply limits, input common-mode limit, noise specification, slew limit or board supply current. A real amplifier still needs a part-specific stability, headroom, noise and distortion check. The reported receiver current excludes board power.

## Short AC experiment

![Loaded frequency response and estimates from the Stage 05 spectra](response.svg)

The [AC bench](../../scripts/check_stage05b.py) drives two matched branches. One is the original pad and load. The other adds the two filter sections. The output transfer is measured relative to the original pad, including the change in pad voltage. The default ideal-core run is checked independently by solving the seven node equations at 2,500 frequencies. Supplying a model path replaces each ideal driver with the existing SKY130 audio buffer at a 709 mV input bias.

The [TT driver sweep](result.json) gives a **4.845 kHz half-power frequency**. Attaching the filter changes the pad magnitude by at most 0.130 dB over 10 Hz–25 kHz. The five upstream MOS corners at 27 °C and 1.8 V put the cutoff between 4845.35 and 4845.37 Hz with the same external component values. That comparison only changes the driver.

| Frequency | 1 kHz | 4 kHz | 5.5 kHz | 6.5 kHz | 10 kHz | 20 kHz |
|---|---:|---:|---:|---:|---:|---:|
| Output relative to original pad | +0.03 dB | −0.68 dB | −5.88 dB | −10.83 dB | −25.46 dB | −49.54 dB |

A separate ideal-core calculation checks all 256 endpoint combinations for four independent ±1% resistors and four ±5% capacitors. It holds the pad, follower and load fixed. At 4 kHz the gain spans −1.52 to +0.17 dB. At 5.5 kHz it spans −7.50 to −4.37 dB. Applying those eight-component combinations to the previous +10 kHz case gives estimated margins of 22.82–26.64 dB. This is a deterministic endpoint check. It makes no yield prediction and never sets the receiver pass flag.

## Complete switched receiver

The [full runner](../../scripts/run_stage05b.py) saves both the pad and the loaded output in one transient. It checks each with the same Stage 05 oscillator, translation and audio criteria. The time plots preserve filter phase. The spectrum uses 500 Hz bins from the last 2 ms, with DC removed. The interference margin is the selected line divided by the strongest other line through 20 kHz, in dB. It must exceed 20 dB, alongside the existing station-tone, amplitude and numerical checks. For one station the original H2–H5 distortion limit applies instead.

All seven runs completed with the pinned upstream SKY130 models, TT, 27 °C, 1.8 V and ngspice 44.2. The receiver starts powered. The nominal induced carrier is 0.60 µV peak. Neighbors are equal strength with 3.5 kHz modulation. The blocker is ten times the wanted carrier voltage. The [raw data](receiver.json) include the input hashes, measured LO, supply current, pad phases, and both amplitude spectra.

| Replay scene | Wanted tone | Pad → load, mV peak | Pad → load margin | Strongest remaining line | Filtered screen |
|---|---:|---:|---:|---:|---|
| `nominal` | 1 kHz | 3.851 → 3.864 | H2–H5 0.26% → 0.38% | Single carrier | Pass |
| `three_low` | 4 kHz | 2.876 → 2.672 | 36.81 → 55.03 dB | 3.5 kHz | Pass |
| `plus10` | 1 kHz | 3.807 → 3.820 | 13.20 → 24.74 dB | 6.5 kHz | Pass |
| `minus10` | 1 kHz | 3.821 → 3.834 | 14.63 → 26.07 dB | 6.5 kHz | Pass |
| `plus9` | 1 kHz | 3.776 → 3.788 | 9.95 → 16.96 dB | 5.5 kHz | **Fail** |
| `minus9` | 1 kHz | 3.796 → 3.809 | 11.49 → 17.95 dB | 5.5 kHz | **Fail** |
| `blocker` | 1 kHz | 3.832 → 3.847 | 19.17 → 41.44 dB | 3.5 kHz | Pass |

![The +10 kHz neighbor leaves a 6.5 kHz beat 24.74 dB below the wanted audio](plus10.svg)

At +10 kHz the carrier beat falls from 833 to 45 µV peak. The 6.5 kHz product falls from 764 to 221 µV and becomes the limiting line. The selected 1 kHz tone stays near 3.82 mV peak.

![At +9 kHz the 5.5 kHz beat still exceeds the limit](plus9.svg)

At +9 kHz the 5.5 kHz line still measures 537 µV peak. At the measured wanted level, it must drop below 379 µV to pass. The arithmetic shortfall is about 3.04 dB. The −9 kHz case needs about 2.05 dB. These are output requirements for this scene. A change to the IF strip can also alter gain, sidebands and detector behavior.

![The three-station case preserves a 4 kHz tone at 2.672 mV peak](three_low.svg)

### Why a replay can differ

The [short replay](../../scripts/replay_stage05b.py) uses a periodic source fitted to the loaded pad. Its steady-state margins for the four adjacent cases agree with the switched runs within 0.1 dB. At +10 kHz expect 24.73 dB in replay and 24.74 dB in the complete circuit. At +9 kHz expect 17.02 and 16.96 dB respectively.

The weakest lines in `three_low` are sensitive to settling. Replay gives about 68.2 dB while the full 0.5–2.5 ms measurement gives 55.0 dB. Aligning the two output records by pad phase, the RMS difference fell from 42 µV in the first 125 µs to below 0.1 µV after 625 µs. That decay is consistent with filter settling early in the original window. Keep the original window for comparisons and avoid inferring steady-state distortion from its weakest bins. The pass decision always uses the full switched trace.

## Decision

Retain this filter as an external candidate and test IF selectivity next. Preserve the 4 kHz tone while reducing the 5.5 kHz product on **both** sides. Recheck the +20 dB blocker after any gain or tuning change. A narrower audio filter alone trades away useful audio. DX overload and automatic gain control remain separate experiments. The data here do not qualify a real board amplifier, noisy sensitivity, cold start or layout.
