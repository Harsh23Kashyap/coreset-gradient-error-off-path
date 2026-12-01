# tests

`test_craig_check.py` has 9 tests: the CRAIG greedy and weights, point gradients against finite differences, random subset weights, the off-path directions, the decision rule, the blocks-needed formula and the runner's refusals (no seal, changed seal, existing output).

Run from the package folder: `environment/.venv/bin/python -B -m pytest -q -p no:cacheprovider tests`
