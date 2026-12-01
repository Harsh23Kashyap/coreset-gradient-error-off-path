# scripts

- `run_baseline.py`: the Figure 2 baseline on development block 0.
- `power_check.py`: the discriminating-power check on development blocks 0 to 2; takes an output name.
- `run_extension.py`: the sealed cohort run (blocks 3 to 22). It checks the seal and refuses to start while `results/extension/` exists.
- `rerun_extension.py`: the clean rerun into `results/rerun/`; not sealed, it calls the sealed `src/` code unchanged and needs `python -B`.
- `receipt_run.py`: wraps a run and writes a gzip receipt.
- `_paths.py`: package, toolkit (`PRT_TOOLKIT`) and data (`STUDY028_DATA`) paths.

Start runs through `prt heavy` with the commands in `PROTOCOL.md` (Unrun) and `results/rerun.json`.
