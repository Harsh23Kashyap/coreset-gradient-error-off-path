# Data and licenses: study-028

## Data

- ijcnn1 (training file `ijcnn1.bz2`, 49,990 points), from the LIBSVM binary datasets page: https://www.csie.ntu.edu.tw/~cjlin/libsvmtools/datasets/binary.html
- Download: https://www.csie.ntu.edu.tw/~cjlin/libsvmtools/datasets/binary/ijcnn1.bz2
- sha256: 450dee8470b168e47b9fae1fc160396b8a809c675737837fce3acd51dcdc0481
- Kept outside the package at `../../cache/datasets/study-028/ijcnn1.bz2` and not redistributed. `STUDY028_DATA` points the scripts at another copy.
- Used here: 20 held-out blocks of 2,000 points (blocks 3 to 22) and development blocks 0 to 2, from a partition with `default_rng(20261201)`.

## Code

- This package's code (`src/`, `scripts/`, `tests/`, `validate/`, `website/`): MIT, see `LICENSE`.
- The released CRAIG code (github.com/baharanm/craig, commit b0374a27f2503e9058ac529b556b8f5dc8b68577) has no license. It was read in `private/` only. Nothing from it is copied here; the method is reimplemented from the paper in numpy.

## Python dependencies (pinned in `environment/uv.lock`)

- numpy 2.5.5: BSD 3-Clause
- scipy 1.18.1: BSD 3-Clause
- scikit-learn 1.9.1: BSD 3-Clause
- pytest 9.2.0: MIT

## Site dependencies (development only)

Vite (MIT), esbuild (MIT) and TypeScript (Apache 2.0). Details in `THIRD_PARTY_NOTICES.md`.

## Paper

Mirzasoleiman, Bilmes and Leskovec, "Coresets for Data-efficient Training of Machine Learning Models", ICML 2020, arXiv 1906.01827v3. The PDF is not redistributed; figures are not copied onto the site.
