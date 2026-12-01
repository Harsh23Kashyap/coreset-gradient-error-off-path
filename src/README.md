# src

- `craig_check.py`: data loading and the block partition, per-class CRAIG (greedy facility location with cluster-size weights), the stratified and uniform random controls, logistic regression gradients, the SGD path, the off-path directions and the error measures, in numpy.
- `endpoint.py`: the endpoint and cohort settings from `PROTOCOL.md` (block size, seed, fractions, D and the verdict rule).

Both files are sealed in `results/freeze.json`; change them only through an amendment. Tests: `environment/.venv/bin/python -B -m pytest -q tests` from the package folder.
