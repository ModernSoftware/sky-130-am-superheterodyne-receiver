# Model sources

No PDK model files are vendored here. Use an installed open_pdks SKY130A library when available, or fetch the pinned public core MOS source for this first experiment.

## Reproducing the published results

Upstream: https://github.com/google/skywater-pdk-libs-sky130_fd_pr

Commit: `f62031a1be9aefe902d6d54cddd6f59b57627436`

`scripts/fetch_models.py` downloads that exact revision into ignored `_deps/`. `scripts/models.py` refuses a different revision or modified tracked files for the raw-model route. It includes the unmodified `nfet_01v8` and `pfet_01v8` corner files, their mismatch parameter defaults and `lod.spice`. It sets `scale=1u` and the two `dlc_rotweak=0` defaults exactly as defined by the upstream common model setup. Each device corner file in turn includes its upstream model implementation.

The full raw repository's top-level library references other device families and is not a replacement for an open_pdks-installed library. We use a scoped include for the two device types actually present. No electrical model parameters are fitted or altered to obtain the result. Reading the mismatch defaults does **not** enable statistical mismatch: these runs do not perform Monte Carlo analysis.

The schematic's W/L and diffusion geometries use micrometre units. Source/drain areas are a preliminary `W*0.29` square-micrometre estimate; perimeters are `2*(W+0.29)` micrometres. These are schematic assumptions, not extracted layout geometry. Update them or replace the schematic device network with the extracted network later.

## Installed PDK route

Pass `--pdk-library /path/to/sky130A/libs.tech/ngspice/sky130.lib.spice`, or set `PDK_ROOT` to the directory containing `sky130A`. The generated include selects `tt`, `ss`, `ff`, `sf` or `fs` with `.lib`. Installed-library setup is supported in the scripts but was not exercised for the published initial results. Record its PDK build revision when comparing; the script records the top-level library hash, which does not identify every included file.

No Magic technology files, device PCells, extraction rules or Netgen setup are supplied by the raw-model fallback. A complete, shuttle-compatible PDK is required before layout. The upstream files retain their own licenses in the downloaded repository.
