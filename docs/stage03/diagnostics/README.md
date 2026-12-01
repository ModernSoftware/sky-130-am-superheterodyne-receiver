# Retained Stage 03 diagnostics

`unisolated/` records the first Stage 03 circuit at commit a63d35fb403c6f091558e40ab8dfd08b1be3089b. Its no-RF controls failed. These results are not measurements of the revised circuit.

`isolation_candidate/` records the first transistor isolation experiment, before the final regression. Its normal signal recovery passed, but its default-tolerance full-chain no-RF control still failed. The `detector_drive_range_v` field in these two prototype files describes the pre-isolation IF node.

Full 2 ms precision runs of the original circuit were interrupted after a shorter, completed strict-tolerance test reproduced activity in the isolated detector. No passing result is claimed for those interrupted runs. The isolated DC probe retained about 2.9 mV peak-to-peak IF activity and about 1.52 V peak-to-peak limiter activity at strict tolerances. An ideal isolation buffer strongly suppressed it; a physical inverter buffer plus removal of two redundant product-carrier inverters made the isolated DC probe quiet. The complete RF path still needs the updated strict-tolerance negative controls.

Earlier source and documentation are retained in Git history. Do not combine these diagnostic results with the current `results/` measurements when claiming a validation pass.

## Carrier-restoration probes

The current two-phase circuit is the Xschem implementation. A plain third inverter after its second limiter stage supplies two restored phases, but reintroduced activity in the isolated DC-input test; it was not adopted. A further exploratory variant reduces the second inverter PMOS width from 6 to 4 µm, keeps its NMOS at 2 µm and both lengths at 0.5 µm, and adds the normal third inverter. This shifts the second switching threshold away from its no-input operating point. It is an intentional offset requiring process/mismatch/input-range validation, not a robust comparator design.

The portable `scripts/probe_carrier_stage03.py` generates these netlist-only variants in `build/`, leaving all Xschem circuits unchanged. It checks the expected source topology before transforming it. The transformation was compared byte-for-byte with the two full-receiver short diagnostic netlists used here.

- [Current circuit, no RF, precision, 200–400 µs](carrier_probes/no_rf/short.json): audio spans about **5.46 µV peak-to-peak**, linear IF about **3.08 µV peak-to-peak**, limiter output about **15.3 mV peak-to-peak**. These include all frequencies and possible settling. The short window does not replace the complete 2 ms, 500 Hz-bin no-input test or prove stability.
- [Three phases with skewed inverter, 1.71 V, precision, 200–400 µs](carrier_probes/vdd_low_skew4/short.json): valid simulator exit and recovered small output for a 10 kHz modulation probe. Ten kilohertz is strongly attenuated by this receiver; this short probe is not a nominal-audio distortion comparison, and does not resolve the recorded 1 kHz low-supply failure. This variant is **not adopted**.
- A width-5 intermediate probe reported an initial operating-point arithmetic error. It was rejected even though ngspice subsequently returned zero; no valid operating-range result is claimed for it.
- [Interrupted current full no-RF run](interrupted_runs.json): no completed output was available. A short completed diagnostic does not fill that missing acceptance result.

Reproduce the completed short probes:

```bash
python scripts/probe_carrier_stage03.py --raw-models _deps/sky130_fd_pr --variant current --case no_rf --short --name no_rf
python scripts/probe_carrier_stage03.py --raw-models _deps/sky130_fd_pr --variant skew4 --case single --param VDDVAL=1.71 --short --name vdd_low_skew4
```

Without `--short`, the same utility runs the regular full receiver analysis using the selected candidate. For a future low-supply comparison use a fresh name, for example `--variant skew4 --case single --param VDDVAL=1.71 --name skew4_low_full`. No completed result for that full candidate test is claimed here. All these are diagnostics, not a substitute for regenerating schematics and repeating the accepted regression before adopting a topology.
