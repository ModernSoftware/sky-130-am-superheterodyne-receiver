# Stage 03 validation status

The circuit improves the previously observed detector overload and audio-load bias problems. It is still a development experiment. Do not merge it as a completed validation milestone until the no-input numerical checks are resolved.

## Completed checks

- Xschem-generated netlist agrees with the checked-in hierarchy; 18 source/analysis tests pass.
- Six analog pins and all three external transformer models are preserved. Earlier circuit files are unchanged.
- Normal reception and all three station selections recover their assigned audio tones. The low-station run uses 4 kHz, matching the user's recent GUI test.
- Buffer-only DC, AC-loop and input-step tests pass for seven load/corner combinations. Minimum phase margin is about 75 degrees; maximum tested DC tracking error is about 2.6 mV.
- Nominal quick versus reference receiver amplitudes differ by at most 0.05 dB; harmonic ratio differs by about 0.027 percentage points.
- Typical-supply, high/low-supply, 10 kΩ-load, fast/hot and slow/cold operating-point results are recorded. They are a selected screen, not an exhaustive PVT/noise/mismatch signoff.
- Saving only measurement vectors produces exactly the same short-run sampled traces as saving all internal vectors.

## Numerical issue under investigation

With no RF applied but the controlled LO running, the default KLU/trapezoidal simulation produces a large, nonstationary detector bias jump. FFT and fitted-amplitude checks disagree. Using SPARSE/trapezoidal or KLU/Gear removes that jump but leaves smaller deterministic residuals. These runs fail the chosen negative-control screen (every 500 Hz bin from 500 Hz to 20 kHz below 1 µV peak).

The failed traces are retained deliberately. A Fourier bin in a drifting waveform is not a recovered broadcast tone. There is no transient device-noise source in these runs, so the residuals are not a demonstrated physical receiver noise floor. Tighter-tolerance normal/no-RF/LO-off runs are the next check; merely selecting the best-looking solver result is not sufficient.

## Remaining design limits

Overall gain still varies with supply and MOS corner. The slow/cold result is about 0.65 mV peak; the fast/hot result is about 16.2 mV peak. Low-supply distortion is near the chosen 5% screen. AGC, input dynamic range and sensitivity remain open.

The present planning estimate is about 65,900 µm² against a four-tile area of about 75,150 µm². It leaves approximately 9,250 µm² for the real LO and integration overhead, by assumptions rather than layout. Two tiles is not credible for the current 71 pF capacitor inventory. Actual fit, segmented passives, DRC/LVS and extracted behavior remain unverified.

Keep the branch and draft PR as the complete, reviewable record. Physical LO development should follow resolution of the numerical control and an initial four-tile floorplan check.
