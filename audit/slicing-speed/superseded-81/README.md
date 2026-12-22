# Superseded: timings with the unequal Prusa mirror

These files are the 2026-12-20 runs of the slicing-speed study. They are kept so the change can be checked. **Do not quote their PrusaSlicer times.** The Prusa settings differed from the Orca preset in 32 options ([#81](https://github.com/dvystrcil/quality-first-slicer/issues/81)). The current data is one level up.

- `runs.jsonl`, `summary.json`, `env.json`: the CLI study.
- `gui-runs.jsonl`, `gui-summary.json`, `gui-env.json`: the GUI reslice.
- `runs-contended.jsonl`: an even earlier CLI run, discarded because of other load.

Also superseded, but left in place because the same files hold valid Orca rows: the Prusa rows (`"slicer": "prusa"`) of `../export-profiling/export-runs.jsonl`, `export-summary.json`, `export-log-phases.jsonl` and `export-runs-contended-base.jsonl`, and `../export-profiling/logs/*-prusa-*.log`. Their replacement is `../export-profiling/rerun-81/`.

The Orca rows stay valid: Orca's settings did not change, and its G-code in the rerun is byte-identical in every mode (same SHA-256).
