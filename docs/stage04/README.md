# Stage 04 • One-pin LC local oscillator

A self-excited SKY130 CMOS oscillator now drives the existing RF mixer. The circuit selects the three 20 kHz-spaced stations and recovers audio in the powered receiver. The first 2.5 ms after switch-on are too early for the full receiver audio check. Five oscillator stress cases need tuning adjustment.

[VM guide](running.md) · [Xschem board](../../xschem/receiver_stage04_tb.sch) · [Oscillator](../../xschem/oscillator_s4.sch) · [Board tank](../../xschem/lo_tank_s4.sch) · [Controlled-LO comparison](../stage03/bias/validation.md)

![Measured pad envelope and mixer clocks during an unpowered startup](startup.svg)

## How it oscillates

The 100 µH external coil connects io_a1 to a bypassed midpoint made with two 4.7 kΩ resistors and 4.7 nF. The tuning capacitor returns to ground. The model adds 3 pF of board stray, the usual 500 Ω pad path with 2.5 pF at each end, and coil series resistance of 2πfL/Q at the target frequency. Q is 50 by default. Coil self-resonance, winding capacitance beyond the stated stray and actual switch parasitics need bench or extracted data.

Inside IC1, a 4 pF MIM capacitor couples the pad to an inverter biased by 4 MΩ of poly feedback. A second inverter restores polarity. Its saturated output returns current to the tank through 82 kΩ. This replenishes resonator losses and limits injected current as the tank swing grows. A separate 10 kΩ and 0.5 pF path softens the edges into the existing two mixer inverters. All three IF pins, RF and audio keep their prior functions. The only periodic source in a reception test is the RF stimulus.

For 1 MHz reception the target LO is 1.455 MHz. An isolated 100 µH tank requires about 119.65 pF from 1/(4π²f²L). Including the series bypass shifts the passive estimate to 122.78 pF. With pad, wiring and active loading, the selected external tuning value is **114.00 pF**. The frequency parameter in the loss model sets the test resistance. The free-running frequency is measured from the simulated pad voltage.

## Startup and tuning margins

All 69 loaded oscillator runs sustained a clock. **64 also stayed within ±5 kHz** of their target. This count includes separate retuned experiments and solver repeats. The fixture terminates RF and substitutes a 10 pF load for the IF input while retaining the actual mixer. It starts from an unpowered solution without a periodic drive or tank initial condition. Each run observes 170 µs after its supply ramp.

| Stress condition | RF (kHz) | Original pF | Error (kHz) | Retuned pF | Retuned error (kHz) |
|---|---:|---:|---:|---:|---:|
| SS, −20 °C, 1.71 V | 1000 | 114.00 | −5.27 | 113.08 | +0.10 |
| SS, −20 °C, 1.71 V | 1800 | 41.83 | −9.66 | 41.39 | +0.23 |
| TT, Q 30 | 1800 | 41.83 | −5.49 | 41.58 | +0.14 |
| SS, −20 °C, 1.71 V, Q 30 | 530 | 267.27 | −7.79 | 262.62 | +0.16 |
| FF, 85 °C, 1.89 V, Q 80, fine | 1800 | 41.83 | +5.43 | 42.04 | +0.74 |

These are separate, manually selected adjustments. A single alignment valid across all conditions remains open. In particular, the hot fast high-Q point gave +4.61 kHz in the standard run and +5.43 kHz with finer solver settings. The stricter result places that point outside the window. At TT and Q 50, switching from 6 ns maximum step and 1e−4 relative tolerance to 3 ns and 3e−5 shifted the measured LO by about 71, 222 and 783 Hz at 530, 1000 and 1800 kHz RF. The last digits in the [measurements](startup.csv) support reproduction, with precision limited by these differences.

The oscillator check requires more than ten late cycles, regular output edges, under 1% period spread, over 150 mVpp and under 5% amplitude change between the final two 30 µs windows. It checks a broad ±5% frequency range, 40–60% duty on both mixer phases and opposite logic levels for over 95% of measured time. The separate ±5 kHz check uses about half the Stage 03d loaded IF width as a coarse screen. Sideband fidelity needs more margin near its edges.

Across the matrix the tank swing was 0.284–1.315 Vpp. The pad stayed between the simulated supply rails to numerical precision. The largest sampled absolute gate-source, drain-source or gate-drain voltage across the four inverter pairs was **1.923 V**. The per-run JSON retains each peak. These are observations for later device and shuttle stress review. The [model record](startup_models.json) identifies the MOS revision and typical passive models. Mismatch, noise-driven startup, phase noise, layout parasitics and stress signoff remain open.

## Tracking the RF dial

![Comparison of three tracking laws and loaded SPICE tuning points](tracking.svg)

The antenna planning model assumes a 240 µH RF coil and 15 pF fixed shunt capacitance. A common control moves both sections. The required variable RF capacitance is 1/(4π²f²L) minus the fixed capacitance. The oscillator section must follow a different law to keep the high-side difference at 455 kHz. The RF input in the current receiver still uses a 50 Ω source and blocking capacitor.

The [tracking calculation](../../scripts/plan_stage04.py) estimates parasitic loading from three oscillator settings by fitting effective capacitance against inverse LO frequency. It sweeps the dial in 1 kHz steps. For the first two examples the effective tuning section is the parallel trim plus the series combination of the LO gang and padder.

| LO gang model | Series padder | Parallel trim | Largest modeled error |
|---|---:|---:|---:|
| Same capacitance as RF | 998.69 pF | 26.32 pF | 38.18 kHz |
| 1.2604 × RF capacitance | 519.67 pF | 20.88 pF | 6.69 kHz |
| Shaped LO section | Included in target law | Included in target law | 2.17 kHz |

The shaped model interpolates linearly in **RF capacitance** between 16 nominal [settings](../../config/stage04.json). Loaded SPICE runs at those points and 15 intervening RF frequencies all meet the window. The worst measured midpoint was 650 kHz RF, +2.169 kHz. The [tracking table](tracking.csv) samples the analytic sweep every 10 kHz. A physical gang, padder, coil and trim range still need selection and measurement. The calculated curve specifies a target for that work.

## Receiver results

![Nominal complete receiver trace](nominal.svg)

Seven of eight complete receiver cases passed. The audio screen during the initial power ramp is the open case. All readings below use the standard profile at TT, 1.8 V and 27 °C.

| RF and case | Mean LO (kHz) | Selected audio | Other measurement |
|---|---:|---:|---|
| 530 kHz | 985.006 | 1 kHz, 3.563 mV peak | 0.211% harmonics 2–5 |
| 1000 kHz | 1455.017 | 1 kHz, 3.574 mV peak | 0.233% harmonics 2–5 |
| 1800 kHz | 2255.126 | 1 kHz, 3.582 mV peak | 0.271% harmonics 2–5 |
| Three, tune 980 kHz | 1435.003 | 4 kHz, 2.908 mV peak | Other tone bins ≥67.0 dB down |
| Three, tune 1000 kHz | 1455.017 | 1 kHz, 3.575 mV peak | Other tone bins ≥73.3 dB down |
| Three, tune 1020 kHz | 1475.017 | 3.5 kHz, 3.097 mV peak | Other tone bins ≥63.4 dB down |
| RF off, LO running | 1455.028 | 1.40 nV peak maximum bin | 500 Hz spacing, 500 Hz to 20 kHz, limit 1 µV |
| Unpowered start, 1000 kHz | 1455.027 | 1 kHz, 0.0216 mV peak | Below the 0.1 mV minimum |

An independent run with the installed SKY130A library in the TinyTapeout VM measured 985.005 kHz and 0.524 Vpp at the 530 kHz startup setting. All 31 nominal dial and midpoint cases in that run met the ±5 kHz window. With the full powered receiver at 1000 kHz RF, the VM measured a 455.017 kHz IF, 3.574 mV peak at 1 kHz and 0.233% harmonics 2–5. The 980 kHz Xschem trace showed eight audio periods in 2 ms, about 5.8 mV peak to peak. The VM sweeps were stopped early, so the full tables here remain the upstream-model runs.

![Three-station IF and audio spectra for the 980 kHz setting](station-selection.svg)

The figure uses a Hann window and fourfold zero padding on the final 2 ms. The mixer and filtered IF use the same absolute scale. For the low selection the filtered 455 kHz line measures 495 µV peak. The 435 and 415 kHz lines measure 12.0 and 1.31 µV peak. RF-off results describe deterministic feedthrough in a transient simulation. A receiver noise floor requires a noise analysis.

The full tests use the original three transformer cans, 100 pF return link, 100 nF output blocks, 100 kΩ audio load and 30 µV peak RF carriers with 50% AM. Single-station acceptance is over 100 µV peak audio and under 5% harmonics 2–5. Three-station acceptance is over 100 µV peak, with each other tone more than 20 dB down. The relative audio-tone bins can include harmonics and intermodulation. In particular 4 kHz coincides with the fourth harmonic of 1 kHz. The 20 kHz spacing experiment leaves 9/10 kHz rejection and stronger blockers for later tests.

The [full measurements](reception.json) use the last 2 ms for coherent audio bins, with a separate time-domain projection check to within 1%. Mixer and IF amplitudes use DC-removed projection at the observed mean LO minus each RF carrier. The last 30 µs frequency in [the summary](receiver.csv) can differ slightly from this longer mean. The [receiver model record](receiver_models.json) describes the simulation source. These standard-profile results are for functional comparison. The nominal supply current of about 589 µA includes the external divider, which alone draws about 191 µA at 1.8 V.

## Power-on behavior

The reception runs initialize at a powered DC operating point and raise the supply by 100 µV over 10 µs. The separate full-chain `powerup` run ramps 0–1.8 V in 10 µs. The oscillator sustained 1.455 MHz, but the 0.5–2.5 ms audio window contained only 21.6 µV at 1 kHz. It fails the receiver screen. The IF output was still charging toward its DC operating point.

A [100 ms bias diagnostic](bias.csv) retains the input, mixer, transformer networks and IF chain while grounding the mixer clock in place of the oscillator and disabling RF. It uses second-order Gear integration, 5 µs maximum step and 1e−3 relative tolerance. The IF output is 0.117 V at 2.5 ms and 0.668 V at 20 ms. The RF gate reaches 0.894 V by 50 ms, consistent with the roughly 10 ms time constant from the 10 nF input capacitor and 1 MΩ bias resistor. The reported bias run uses the diagnostic tolerances. A separate tighter bias run was stopped before completion and is excluded. Confirming time to useful audio requires a longer full switched transient after a true power ramp.

## Physical area

![Block area estimates and initial placement reservations](area.svg)

The [hierarchy estimate](area.json) uses the Stage 03 planning multipliers. The oscillator adds four MOS devices, three poly resistors and two MIM capacitors. The receiver totals 57.5 pF and about 58,986 µm². The assumed 334 × 225 µm rectangle leaves about 16,164 µm² beyond that estimate. The rectangles allocate space for the five blocks, with channels between them. Magic placement, individual passive segmentation, physical isolation between LO and RF, pad access, DRC, LVS and extraction remain to be verified.
