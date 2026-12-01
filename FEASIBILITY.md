# Feasibility

Checked 2026-12-01 on the Apple laptop (arm64, macOS), CPU only.

## Tools

- uv 0.11.31 (Homebrew), CPython 3.12.13 managed by uv.
- Direct pins in `environment/pyproject.toml`: numpy 2.5.5, scipy 1.18.1, scikit-learn 1.9.1, pytest 9.2.0. The full resolution (14 packages) is in `environment/uv.lock`, sha256 f065f5310b8cd21bca809d76cc2f2b4897bcbf758819ea9f7ce9a56af61d0f3b. All wheels, nothing compiled.

Install commands used:

```
cd environment
export UV_CACHE_DIR=<workspace>/cache/uv
uv lock --python 3.12
uv sync --frozen --python 3.12
```

## Pinned inputs

| Input | Source | sha256 |
|---|---|---|
| ijcnn1.bz2 (training, 49,990 points, 4,853 positive) | https://www.csie.ntu.edu.tw/~cjlin/libsvmtools/datasets/binary/ijcnn1.bz2 | 450dee8470b168e47b9fae1fc160396b8a809c675737837fce3acd51dcdc0481 |
| ijcnn1.t.bz2 (test, downloaded, not used) | https://www.csie.ntu.edu.tw/~cjlin/libsvmtools/datasets/binary/ijcnn1.t.bz2 | acd1db430684fdd3f0c768ecc49aa8e749d0004fc117611220c2aa576a7b6a24 |
| Paper PDF, arXiv 1906.01827v3 | https://arxiv.org/pdf/1906.01827v3 | 0b1d7d169887b38223bd294ebc6618de562aae2d8cacf707a16b6ac626f43819 |
| Released code (read only, unlicensed, not run) | https://github.com/baharanm/craig | commit b0374a27f2503e9058ac529b556b8f5dc8b68577 |

Both data files sit in the shared cache at `cache/datasets/study-028/`. The LIBSVM page gives no license text for ijcnn1; the data is used locally and not redistributed.

## Preflight

- `environment/.venv/bin/python -m pytest -q tests`: 9 passed in 5.51 s.
- Baseline on development block 0: exit 0, 84.9 s wall in the receipt (24.6 s inside the script).
- Discriminating-power checks on development blocks 0 to 2: exit 0, 37.4 s with 5 random subsets per control and 46.0 s with 20.
- Memory: not measured. The largest array is one class's distance matrix, at most 2,000 x 2,000 float64 (32 MB) per block.
- Extension estimate, not measured: 20 blocks at about 15 s each, about 5 minutes.

## Not feasible here

- Covtype at the paper's size: per-class distance matrices for 290,506 training points need hundreds of GB.
- Wall-clock speedups: the README says the paper's times come from an external greedy implementation.
- The released code under its pinned 2019 stack (TensorFlow 1.14, CUDA libraries); it is unlicensed and only read.
