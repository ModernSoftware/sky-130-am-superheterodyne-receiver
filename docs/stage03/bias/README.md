# Stage 03d — current-biased IF amplification

This experiment continues the AM receiver directly. The separate SKY130 preparation experiments remain deferred until later, as requested.

Stage 03c recovers tones and gives useful selectivity at nominal conditions, but loses IF gain at slow MOS / −20 °C / 1.71 V. Stage 03d replaces its five IF gain/isolation inverter stages with NMOS common-source stages and PMOS current-mirror loads. A shared, resistor-fed MOS reference sets their currents. No ideal active element is added inside the chip.

- [Design and boundaries](design.md)
- [Run in Xschem or Python](running.md)
- [Validation decision and remaining limits](validation.md)
- [Completed DC/AC points](ac-results.md)
- [Completed receiver runs](receiver-results.md)
- [Startup measurements](startup-results.md)
- [Local feedback estimates](loop-results.md) and [external capacitor sweep](link_cap_probe.json)
- [Area estimate](area.json)
- [IF hierarchy](schematics/if_chain.svg) and [bias circuit](schematics/bias.svg)

![IF gain comparison](if_gain_comparison.svg)

![Startup correction with one smaller external capacitor](startup_link_comparison.svg)

Earlier Stage 03c schematics, settings and measurements remain intact. The new entry point is `xschem/receiver_stage03d_tb.sch`. The result tables list only completed measurements; see the validation decision before treating this as ready for integration or merging.
