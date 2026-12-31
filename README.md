# CRAIG's gradient error off the training path

An independent study of "Coresets for Data-efficient Training of Machine Learning Models" (CRAIG), Mirzasoleiman, Bilmes and Leskovec, ICML 2020, arXiv 1906.01827v3; not affiliated with or endorsed by its authors.

Built by Harsh Kashyap.

Website: https://harsh23kashyap.github.io/coreset-gradient-error-off-path/

## The question

Figure 2 of the paper measures how well a CRAIG subset approximates the full gradient at points along an SGD training path. The bound it illustrates (Eq. 2) covers every parameter vector of bounded norm. Does CRAIG's advantage over random subsets hold, shrink or grow at parameter points away from the path?

## The finding

- In 20 of 20 held-out ijcnn1 blocks of 2,000 points, CRAIG's error ratio against class-stratified random subsets at fraction 0.1 was lower at random parameter points than at SGD path points of the same norms (actual local execution).
- D is log(ratio off path) minus log(ratio on path). The cohort mean was -0.661, 95 percent t interval -0.743 to -0.578. As a geometric mean over the 20 blocks, the off-path ratio was 0.52 times the on-path ratio.
- All three preregistered targets were met: mean at or below -0.223, interval upper end below 0, and at least 16 of 20 blocks negative.
- The control on the path: CRAIG's error was below the stratified random mean in 20 of 20 blocks, ratios 0.390 to 0.852, so the paper's ordering held on every block.
- Against the paper's uniform random control, D was -0.492 (interval -0.575 to -0.410), positive in 0 of 20 blocks.
- Secondary arms: at 10 times the path norms D was -0.294 (interval -0.404 to -0.184), at fraction 0.3 it was -0.389 (interval -0.523 to -0.254); each was positive in 1 of 20 blocks.

Full numbers with their sources: `FINDINGS.md`, `CLAIMS.md`, `claims.json`.

## What was reproduced, extended and built

- Reproduced: the Figure 2 ordering on a development block (CRAIG below the uniform random mean at 9 of 9 fractions). The size did not match: the ratio at fraction 0.1 was 0.219 against about 0.70 read by eye from the figure. One visible cause is a difference in setup, our normalizer including the gradient at w = 0; that explanation is unverified. See `BASELINE_FIDELITY.md`.
- Extended and measured: the same error ratio at random directions scaled to the path norms, on 20 held-out blocks, under the protocol in `PROTOCOL.md`, sealed before the run (`results/freeze.json`).
- Built: a static site (`website/`) with one chart over the 20 blocks and a block inspector. You pick a block, compare it with a second one, switch between the stratified and uniform controls, and download a JSON record that `website/tools/check_export.py` checks against the result files.

## How to run

Start each numbered step from the repository root. The commands below keep directory changes inside each step. The toolkit sits at `../../toolkit` and the dataset at `../../cache/datasets/study-028/ijcnn1.bz2`.

1. Environment (uv, CPython 3.12): `(cd environment && uv sync --frozen --python 3.12)`. Details and the dataset download with its sha256 are in `environment/README.md`.
2. Tests: `environment/.venv/bin/python -B -m pytest -q tests`
3. Seal check: `PYTHONPATH=../../toolkit python3 -B -m prt check-seal .`
4. Validator on the saved outputs: `environment/.venv/bin/python -B validate/validate_extension.py`
5. Rerun comparison on the saved outputs: `python3 -B validate/compare_rerun.py`
6. Site: `(cd website && npm ci && npm run build && npm run check && npm run preview)` (binds 127.0.0.1).
7. Export check: `python3 -B website/tools/check_export.py qa/exports/study-028-block-11-stratified.json`

The extension itself (about 4 minutes of CPU here) is started with `scripts/run_extension.py` through `prt heavy`, as written under Unrun in `PROTOCOL.md`. It refuses to start while `results/extension/` exists, so it never overwrites the first run.

## Evidence labels

- actual local execution: the baseline, the extension and its secondary arms, run on one laptop.
- locally frozen: the protocol, code and lockfile sealed in `results/freeze.json` before the cohort run.
- separately implemented local validation: `validate/validate_extension.py` passed 22 of 22 checks and rejected 8 of 8 planted corruptions. It recomputes block and cohort statistics, not per-point gradient errors.
- clean rerun: 1,320 of 1,320 block fields matched bitwise on the same laptop. This shows determinism, not that the reimplementation is correct.
- locally QA checked: the current build passed 39 of 39 fresh Chromium checks on December 30, 2026. Axe reported no violations in the checked states. It marked 24 SVG text nodes for incomplete automatic contrast analysis, so those colors were checked against the declared light, dark and selected-row palette pairs. A VoiceOver/NVDA session and usability study remain unrun.
- unrun: everything listed under Limits as not run.

## Limits

- Scope: ijcnn1 only, 2,000-point blocks, L2-regularized logistic regression, one SGD schedule, and this package's numpy reimplementation of CRAIG rather than the released code.
- "Off path" means standard normal directions scaled to the path norms; that is one probe of the set Eq. 2 covers, not its worst case.
- CRAIG and the controls were compared at shared points from one SGD run on the full block, not on each method's own training path.
- The hypothesis direction, the number of control subsets and the mechanism check were chosen after development blocks 0 to 2 and before the seal (`results/exposure-ledger.md`).
- Not run: a covtype replica, a rerun on another machine, an independent reimplementation of the per-point errors, and errors at the iterates of training on the CRAIG subset.

## Licenses and credits

- Our code: MIT (`LICENSE`).
- The released CRAIG code has no license. It was read, not copied or run; the experiments use our own reimplementation.
- ijcnn1 comes from the LIBSVM datasets page and is not redistributed here. See `DATA_AND_LICENSES.md`.
- Build tools and the design review method are credited in `THIRD_PARTY_NOTICES.md`.
