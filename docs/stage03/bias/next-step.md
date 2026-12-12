# Gate to the physical oscillator

The AM receiver remains the active project. The separate SKY130 preparation experiments are deferred.

The remaining pre-LO work is to close the selected Stage 03d startup, no-input and numerical-repeat checks in [validation](validation.md). Powered-DC AM recovery alone cannot close the startup gate. Retain the initial 100 nF-link results as diagnostic evidence and use the selected 100 pF-link configuration for new integration work.

Once that gate is satisfied, use a retained Stage 04 branch for the oscillator. Keep Stage 03d and its controlled test LO available as a regression bench.

1. Establish an initial physical area plan, retaining the user's four-tile ceiling. The current 54,800 µm² estimate leaves roughly 20,400 µm² in the planning rectangle for the oscillator and integration overhead. This is not a demonstrated Magic fit.
2. Design an on-chip MOS oscillator and internal mixer drive using one external analog tank connection. Check the actual existing pad model (500 Ω series and 5 pF total in the current experiment), external coil loss, tank capacitance and mixer loading. No spare analog pin is assumed.
3. Cover high-side LO frequencies 985–2255 kHz for RF 530–1800 kHz and 455 kHz IF. Simulate startup from an unpowered state, amplitude limiting, device voltages and supply/temperature/process changes before connecting the full receiver.
4. Model the two variable-capacitor sections together, with padding/trimming as needed. Identical capacitor laws in two fixed-L tanks do not automatically maintain a constant 455 kHz difference across the band. Quantify RF/LO tracking error against the IF passband.
5. Replace the test LO in the accumulated receiver and repeat selected-station tone recovery, three-station spectra, no-signal tests and band endpoints. Extend later to noise, strong signals/AGC, 9/10 kHz channel spacing and image rejection with the antenna tank.

The LO is an active on-chip design goal. The current controlled waveform source is test equipment, not the intended final implementation. An external audio amplifier remains necessary for an 8 Ω speaker.
