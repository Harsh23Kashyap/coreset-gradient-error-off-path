# validate

- `validate_extension.py`: the separately written validator. It imports no package code, checks the input and output hashes, rebuilds the partition from the raw data and recomputes the block and cohort statistics. It does not recompute per-point gradient errors. Run: `environment/.venv/bin/python -B validate/validate_extension.py` (add `--write` to rewrite `results/extension-validation.json`).
- `compare_rerun.py`: compares `results/rerun/` with `results/extension/` field by field, stdlib only. Run: `python3 -B validate/compare_rerun.py`.
