# Retained preliminary netlists

These are intermediate engineering probes, not the selected Xschem hierarchy. They use the physical SKY130 subcircuits from Stage 03 with the carrier-control change. The recorded JSON supplies each exact parameter/stimulus set.

- `isolated_large_caps.spice`: matches `../full_probe/`; nominal and low-supply runs completed. Its no-RF precision attempt was stopped when this prototype was superseded; no negative-control pass is claimed.
- `direct_external.spice`: matches `../sizing_probe/`; nominal with original limiter/audio capacitors and a failed 1 pF limiter experiment. The compact trial also changed the LP resistors/capacitors, so compare it with Stage 03b (4 pF limiter, same compact LP) when isolating the limiter effect.

Example, from the repository root:

```bash
python scripts/replay_stage03_prototype.py docs/stage03/rework/sizing_probe/compact_nominal/quick.json --topology direct_external --raw-models _deps/sky130_fd_pr --reuse
```

Use `--corner ss` for `compact_ss_cold`. Results go to a separate replay directory. Use the Stage 03c runner for the implemented candidate; these probes do not rewrite its schematics or includes.
