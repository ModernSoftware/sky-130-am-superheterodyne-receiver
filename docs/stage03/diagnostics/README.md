# Retained Stage 03 diagnostics

`unisolated/` records the first Stage 03 circuit at commit a63d35fb403c6f091558e40ab8dfd08b1be3089b. Its no-RF controls failed. These results are not measurements of the revised circuit.

`isolation_candidate/` records the first transistor isolation experiment, before the final regression. Its normal signal recovery passed, but its default-tolerance full-chain no-RF control still failed. The `detector_drive_range_v` field in these two prototype files describes the pre-isolation IF node.

Full 2 ms precision runs of the original circuit were interrupted after a shorter, completed strict-tolerance test reproduced activity in the isolated detector. No passing result is claimed for those interrupted runs. The isolated DC probe retained about 2.9 mV peak-to-peak IF activity and about 1.52 V peak-to-peak limiter activity at strict tolerances. An ideal isolation buffer strongly suppressed it; a physical inverter buffer plus removal of two redundant product-carrier inverters made the isolated DC probe quiet. The complete RF path still needs the updated strict-tolerance negative controls.

Earlier source and documentation are retained in Git history. Do not combine these diagnostic results with the current `results/` measurements when claiming a validation pass.
