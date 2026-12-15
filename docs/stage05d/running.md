# Try Stage 05D

Start at the repository root with your usual Python environment active. [Circuit, assumptions and results](README.md) · [Full Xschem board](../../xschem/receiver_stage05d_tb.sch) · [Short Xschem bench](../../xschem/receiver_stage05d_step_tb.sch)

## First look without a simulation

```bash
python scripts/review_stage05d.py
python scripts/run_stage05d.py --check-netlist
python -m unittest discover -s tests
```

The review reads the archived measurements. Open `build/stage05d/review/step.svg` and `range.svg`. The two netlist checks compare the full radio and the short IF bench against their respective Xschem drawings. Unit tests include short checks for earlier stages. None of these commands starts a full receiver transient.

## One short experiment

```bash
pdk="$PDK_ROOT/sky130A/libs.tech/ngspice/sky130.lib.spice"
python scripts/run_stage05d.py --pdk-library "$pdk" --reuse
```

The default bench applies a 5.4 mV peak carrier at 455 kHz with 50% AM at 1 kHz. Look for about **56 mV peak at the isolation buffer, 50.6% depth and 2.1% envelope harmonics**. The script prints the directory containing `agc.svg`, `result.json` and `time.dat`. The installed PDK can differ slightly from the upstream models used here.

For a useful A/B comparison, add `--fixed-gain`. This removes XAGC in the batch copy of the short bench. Expect about 368 mV peak and 42% modulation. The envelope screen should read false in this deliberate overload case. Try `--if-mv 0.54` on either version to see how little changes around nominal input. The AM screen is a diagnostic so sweeps can include overload.

## Watch the gain change in Xschem

This takes longer than the AM test. The source is unmodulated so the attack and recovery are easy to distinguish from audio. Pick the GUI or the batch run once.

```bash
python scripts/run_stage05d.py --analysis step --prepare-only --pdk-library "$pdk"
(
  cd xschem
  xschem --rcfile xschemrc -N receiver_stage05d_step_gui.spice receiver_stage05d_step_tb.sch
)
```

Netlist and simulate in Xschem. Open **XAGC** to inspect the transistor circuit. On the top sheet, watch the following traces.

- `v(amp)` is the commanded carrier amplitude. It goes from 0.54 to 5.4 mV at 2 ms and back at 10 ms.
- `v(xagc.ctrl)` rises from about 1.21 V to 1.43 V, then falls more slowly.
- `v(isolated)` shows an early overshoot followed by compression. Zoom into the weaker carrier after 10 ms to see the recovery.

Close Xschem and read the same waveform without simulating again.

```bash
python scripts/run_stage05d.py --analysis step --read-gui --pdk-library "$pdk"
```

The batch alternative is `python scripts/run_stage05d.py --analysis step --reuse --pdk-library "$pdk"`. Look for about **16.8 dB gain reduction, 2.6 ms attack and 10.2 ms recovery**. Resolution is 0.2 ms. Both screen limits and the overshoot are explained in the [measurement notes](README.md).

For the shorter modulated version in Xschem use `--analysis am` on **both** the preparation and read commands. The short drawing serves both stimuli. Each preparation writes the settings for the next simulation. Keep the same arguments through readback.

## Optional full radio

The full receiver can take tens of minutes per case. Use it to inspect RF, mixer, IF and demodulated audio together. If you run only one full case, try the strong station.

```bash
python scripts/run_stage05d.py --analysis receiver --emf-uv 6 --prepare-only --pdk-library "$pdk"
(
  cd xschem
  xschem --rcfile xschemrc -N receiver_stage05d_gui.spice receiver_stage05d_tb.sch
)
python scripts/run_stage05d.py --analysis receiver --emf-uv 6 --read-gui --pdk-library "$pdk"
```

Netlist and simulate from **receiver_stage05d_tb.sch**. Return to that top sheet after exploring the hierarchy. Netlisting from a child can replace the GUI deck with just that cell, which invalidates readback. A completed batch run is independent. [The 7.5 ms strong-station result](../stage05e/README.md) is archived for review without a rerun.

In the GUI, netlist and simulate before closing. Follow **IC1 → XCORE → XIF → XAGC**. The two additional traces are the control voltage and the isolated IF. Compare the blue filtered audio with the red pad trace over 1.5–3.5 ms. The report also retains the earlier 0.5–2.5 ms measurements. The first 3.5 ms include AGC attack.

To run in batch, replace `--prepare-only` with `--reuse` and skip the GUI and readback. Reuse requires matching input files, models and ngspice version. For a later observation in batch, add `--delay-ms 4` to the receiver or AM fixture. This adds simulation time. A failed receiver or step screen exits nonzero **after** saving the measurements.

| Receiver options after `--analysis receiver` | Experiment |
|---|---|
| `--emf-uv 0.06`, `0.6` or `6` | Single 1 MHz station, 1 kHz tone, three signal levels |
| `--case three_low` | Select 980 kHz, listen for 4 kHz |
| `--case adjacent --spacing-khz 9` or `10` | Equal-strength higher neighbor |
| `--case adjacent --spacing-khz 9 --interferer-db 20` | Much stronger close neighbor, deliberately severe |
| `--case blocker` | +20 dB interferer at +20 kHz |

The full-board reference without AGC uses `python scripts/run_stage05c.py --analysis receiver --emf-uv 6 --reuse --pdk-library "$pdk"`. Stage 05C shares the 05B board. The replay, short IF bench and full radio have separate settings and data. Preparing one never configures the others.

## Optional bias and cold checks

These short batch experiments change one gate connection in a temporary deck. The two alternate connections are available only in the short bench. For the comparison below, leave the input at 0.54 mV and look at **output amplitude** as well as depth.

```bash
for gate in supply bias replica; do
  python scripts/run_stage05d.py --pdk-library "$pdk" --reuse \
    --if-mv 0.54 --corner ff --vdd 1.98 --floor-gate "$gate"
done
```

Expected outputs are about 7.9, 47.9 and 47.9 mV peak. To study the response time, use `--analysis step --floor-gate replica` or `--if-mv 1.7 --floor-gate replica` at the default supply and corner. Read the [trade-off](README.md#why-the-floor-voltage-needs-another-look) before interpreting the results.

```bash
python scripts/run_stage05d.py --pdk-library "$pdk" --temp -20 --reuse
```

At the default strong input this is an expected miss, roughly 5.3% envelope harmonics. Add `--profile fine` to tighten tolerances and reduce the maximum step, or `--delay-ms 6` to measure 10–12 ms instead of 4–6 ms.
