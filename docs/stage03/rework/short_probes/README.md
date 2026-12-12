# Short no-RF diagnostic

`precision.json` and `precision.svg` record a 100 µs transient with RF removed and the controlled LO running. The transient starts from a solved DC operating point, not a supply ramp. The plotted last 5 µs show a small IF-frequency residual, consistent with decaying startup ringing; this short capture alone does not establish long-term stability.

Over 50–100 µs the detector-input span is about 30.3 µV peak-to-peak and the audio span about 0.630 µV peak-to-peak. The limiter amplifies small residuals, but the audio does not show a large oscillation in this interval. This is **not** a substitute for the full 2 ms audio FFT negative control. The large DC biases are retained in the stored ranges; the graph uses scientific axis offsets.

There is also small overshoot/undershoot in the RF mixer's internal LO-buffer nodes. The stored extrema are observations, not a device terminal-stress signoff; that requires checking every relevant voltage difference over the final operating range.

Reproduce from the repository root with:

```bash
python scripts/probe_stage03c.py --raw-models _deps/sky130_fd_pr --profile precision
```
