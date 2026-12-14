# Try Stage 05E

Run from the repository root in the existing Python environment. The first command reads the stored data and writes a plot to `build/stage05e/review/comparison.svg`. It takes no simulator time. The second command checks the new schematic with Xschem.

```bash
python scripts/review_stage05e.py
python scripts/run_stage05e.py --check-netlist
python -m unittest discover -s tests
```

## One short live check

If you want to run one transistor experiment, try cold AM. The IF source is 5.4 mV peak at 455 kHz, with a 1 kHz tone and 50% depth. The simulation ends at 6 ms and measures 4–6 ms.

```bash
pdk="$PDK_ROOT/sky130A/libs.tech/ngspice/sky130.lib.spice"
python scripts/run_stage05e.py --case cold --pdk-library "$pdk" --reuse
```

Expect roughly **61.9 mV peak, 50% depth and 3.62% envelope H2–H5**. Model installations and simulator builds can shift the last digits. The published data use ngspice 44.2 with the pinned upstream SKY130 MOS models and typical modeled passives. The saved data include the model identification for each run. To use the pinned checkout after `python scripts/fetch_models.py`, replace `--pdk-library "$pdk"` with `--raw-models _deps/sky130_fd_pr`.

For the noise result only, run the following. This uses a fresh AC and noise sweep with the IF input at 0.65 V and no carrier. Expect about 75.7 V/V and 6.25 µV RMS input-referred over 450–460 kHz.

```bash
python scripts/run_stage05e.py --pdk-library "$pdk"
```

## Open the loop in Xschem

Use this path **instead of repeating the batch cold run** if you want to inspect the devices. The subshell returns you to the repository root when Xschem closes.

```bash
python scripts/run_stage05e.py --case cold --prepare-only --pdk-library "$pdk"
(
  cd xschem
  xschem --rcfile xschemrc -N receiver_stage05e_step_gui.spice receiver_stage05e_step_tb.sch
)
python scripts/run_stage05e.py --case cold --read-gui --pdk-library "$pdk"
```

Netlist and simulate from **receiver_stage05e_step_tb.sch**. Follow XAGC to see TOP, BOT, FLOOR and FB. Return to the top sheet before netlisting again. After simulation, close Xschem without renetlisting. The read command checks the saved netlist, includes, timestamps and trace columns. It does not run ngspice. In the cold case, `v(amp)` is the constant 5.4 mV carrier setting. The bench applies modulation separately. The loop changes the gain inside the IF chain. Watch `v(xagc.ctrl)` and the envelope of `v(isolated)` for the response. For demodulated audio, use the [complete Stage 05E receiver](receiver/running.md).

If a GUI file contains only `agc_s5d.sch` or `agc_s5e.sch`, readback rejects it because the active sheet was a child. A matching batch result is independent and remains usable. If you need new GUI measurements, prepare the case again and netlist and simulate from the top. Rewriting only the netlist cannot authenticate a previous waveform.

## Optional experiments

Use `--variant 05d` to compare against the previous circuit and `--variant fixed` to remove the AGC in batch AM or noise tests. The default is 05E. Each run prints its results directory under `build/stage05e/`. A failed transient screen exits nonzero after writing the result and plot.

| Case | What changes |
|---|---|
| weak, nominal, medium, radio_level, strong, overload | 0.054, 0.54, 1.7, 2.8254, 5.4 or 17 mV peak drive |
| medium_late, cold_late | Extra 6 ms before measurement |
| cold, cold_medium, cold_fine, hot | −20 °C, intermediate level at −20 °C, tighter solver at −20 °C, or 85 °C |
| ff, ss, fs, sf | Strong input at 1.8 V and 27 °C with the named MOS corner |
| fast_high, fast_strong | FF at 1.95 V with nominal or strong drive |
| slow_low, slow_cold | SS at 1.62 V with strong drive at 27 °C or −20 °C |
| step | 0.54 → 5.4 → 0.54 mV, unmodulated, 32 ms |
| step_sink, step_source | Same step with 100 pA removed from or injected into the control node, batch only |
| noise | AC and noise, batch only |

For all comparison cases, `python scripts/review_stage05e.py --sweep --pdk-library "$pdk"` runs both circuits and two fixed-gain controls. **This is optional and can take many minutes.** It reuses matching transient files and runs the noise sweeps fresh. The combined JSON and comparison plot go under `build/stage05e/review/`. The archived 05D audio windows always come from the saved full-radio runs. The sweep never launches a full receiver transient.
