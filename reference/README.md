# Filter provenance

Stage 01 starts from the **three-can, three-IF-pin** experiment in:

https://github.com/ModernSoftware/sky-130-superhet-receiver-band-pass-filter/tree/0110372423c88a30f8ae3d970b3a8c8af3db0984

Source branch: `feat/three-pin-if-experiments`.

`config/pin_budget.json` and `xschem/simulation/pin3_ac_tb.spice` here preserve the source settings and electrical topology for comparison. `MODELS.md` is the source model note. The source repository is unchanged.

The transformer winding equivalents, pad-path model, gain cells and model-loading/measurement helpers derive from that project. The new receiver hierarchy, detector, audio buffer, can/chip graphics, wired board and integrated experiments are introduced in this repository. Source transformer documentation and supplied datasheets remain under the original repository's `docs/transformers/` directory; consult them before wiring physical transformer pins.

The source's nominal transformer Q/turns data do not specify every magnetic and parasitic parameter. The coupling coefficients, stray capacitance and effective series-loss approximations remain model assumptions, even when the nominal values agree with a datasheet.
