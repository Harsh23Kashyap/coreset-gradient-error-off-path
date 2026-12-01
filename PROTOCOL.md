# Protocol: CRAIG's gradient approximation off the training path

## Status at registration

UNRUN; locally frozen. Registered 2026-12-01 and sealed with `prt seal` before any evaluation block was touched. The development blocks 0 to 2 were used before the seal (results/exposure-ledger.md). Nothing in this file is a result.

## Question

Figure 2 of the CRAIG paper (ICML 2020) checks the subset gradient error at parameter points from training paths, while Eq. 2 and its bound cover every w of bounded norm. On ijcnn1, does CRAIG's advantage over an equally informed random subset at fraction 0.1 change when the parameter points are random directions with the same norms as the path points?

## Hypothesis

- H1 (direction chosen after development blocks 0 to 2): the ratio of CRAIG's error to the stratified random error is lower off the path than on it. D = log(ratio off) - log(ratio on) has a cohort mean at or below -log(1.25) = -0.223.
- Mechanism proposed: on the path, per-point gradient mass concentrates on the few points near the decision boundary, which one medoid per about 10 points represents poorly; at a random direction the mass is spread over many points.
- Other outcomes the design can show: a tie (the bound's w-independent reading), the reverse (path points flatter CRAIG), or inconclusive.

## Data

- ijcnn1 training file, LIBSVM binary datasets page, 49,990 points, 22 features, 4,853 positive (9.7 percent), sha256 450dee8470b168e47b9fae1fc160396b8a809c675737837fce3acd51dcdc0481. Labels mapped to -1 and +1. Features used as given.
- Partition: permutation of the 49,990 indices with numpy default_rng(20261201), cut into 24 blocks of 2,000 points. The test file is not used.

## Evaluation cohort

- Rule fixed now: blocks 3 to 22, 20 blocks, 40,000 points. Blocks 0 to 2 are the development slice and are excluded. Block 23 is a spare and is not used, including to rescue a wide interval.
- 20 is the smallest number of blocks whose 95 percent t interval half-width is at most log(1.25)/2 = 0.112 when the block SD of D is 0.232, the development estimate (half-width 0.109 at 20 blocks, 0.112 at 19, which misses the floor).

## Methods

For each block b, in `src/endpoint.py` (`block_endpoint`), with the model and selection in `src/craig_check.py`:

1. Path: 20 epochs of per-sample SGD on the block from w = 0, b = 0, step 0.1 / (1 + epoch), shuffle seed 20261201 + b, L2 penalty 1e-5. On-path points: the 20 end-of-epoch parameter vectors (w and bias, 23 numbers each).
2. Off-path points: for each on-path point, a standard normal direction in 23 dimensions scaled to that point's norm (SeedSequence [20261201, b, 2]). Secondary: the same at 10 times the norm (SeedSequence [20261201, b, 3]).
3. CRAIG at fraction 0.1: per class, facility location greedy on Euclidean feature distances with similarity equal to the class's largest distance minus the distance, round(0.1 x class size) picks, each pick weighted by the number of same-class points nearest to it.
4. Error at a point: norm of (full gradient minus weighted subset gradient) divided by the block size. For a point set and a subset, take the largest error over the set.
5. Ratio for a point set: CRAIG's largest error divided by the mean over the control subsets of their largest errors.
6. D for the block: log(ratio off path) minus log(ratio on path).

The runner `scripts/run_extension.py` checks the seal, refuses to start if `results/extension/` exists, writes one JSON per block with exclusive-create files, a progress JSONL, `results/extension/summary.json` and `results/extension-run.json`. It is started through `prt heavy` with a gzip receipt (command under Unrun).

## Control

Class-stratified random subsets: 20 per block and fraction, the same per-class sizes as CRAIG, each point weighted by class size over picks in its class. It uses the same label information as CRAIG, so it is the strongest equally informed random control. The paper's control (20 uniform random subsets, size floor(0.1 x 2,000), weight 1/fraction) is a secondary arm.

## Primary endpoint

Cohort mean of D at fraction 0.1 against the stratified control, with its 95 percent t interval. Numerical target for H1: mean at or below -0.223, interval upper end below 0, and D negative in at least 16 of 20 blocks.

## Analysis plan

- Independent unit: the block. Each block has its own data, path, CRAIG subset, control subsets and directions.
- Clustering: parameter points and subsets are nested in blocks and are summarized inside each block (largest error, mean over control subsets) before any cohort statistic. All blocks come from one dataset.
- Minimum detectable effect: with SD 0.232 and 20 blocks, 0.153 on the log scale at two-sided 5 percent and 80 percent power; 0.307 if the true SD is twice the development estimate. The development mean was -0.53.
- Discordant-pair floor: D is continuous, so there are no pairs to count. Its stand-in is the sign floor: a directional verdict also needs at least 16 of 20 blocks (80 percent) with the same sign.
- Equivalence margin for a tie: plus or minus log(1.25) = 0.223. Tie: the whole 95 percent interval lies inside it.
- Method: one-sample t interval on the 20 block values of D (`endpoint.analyze`).
- Verdicts: advantage grows off path (H1): interval upper end below 0, mean at or below -0.223, sign floor met. Advantage shrinks off path: interval lower end above 0, mean at or above 0.223, sign floor met. Tie: interval inside the margin. Anything else: inconclusive.
- Seeds: partition 20261201; SGD 20261201 + b; directions SeedSequence [20261201, b, 2] and [20261201, b, 3]; control subsets SeedSequence [20261201, b, 10] at fraction 0.1 and [20261201, b, 30] at 0.3, stratified draws first, then uniform.
- Mechanism check: top 10 percent gradient share (`craig_check.top_decile_share`) averaged over on-path points above the off-path average in at least 16 of 20 blocks. If H1 holds and this fails, the effect is reported without the proposed mechanism.

## Secondary measures

- D against the uniform control (development values -0.06, -0.44, -0.46).
- D at 10 times the path norms (development values 0.17, -0.64, -0.20 with the stratified control).
- D at fraction 0.3.
- On-path ratio below 1 (the paper's ordering) in how many of 20 blocks.
- Straddle fraction: share of points on the other side of the decision boundary from their assigned pick (development: 0.011 to 0.014 on path, 0.040 to 0.050 off path).
- The Section 3.1 triangle bound evaluated at each point (development: 0.070 to 0.076 on path, 0.141 to 0.156 off path).
- Normalized CRAIG and control errors for each point set.

## Costs

CPU only. Estimated 20 blocks at about 15 s each, about 5 minutes; not measured. Memory not measured; the greedy step holds about four arrays the size of the larger class's distance matrix, about 26 MB each. Disk: estimated under 5 MB of JSON. No GPU, network or paid service.

## Rerun tolerance

The run is deterministic for a fixed lockfile and machine. A clean rerun on this laptop must match every block's D within 1e-9 and give the same verdict. On another machine, block values within 1e-6 and the same verdict; a greedy tie broken differently would show up as a larger gap and is reported as a rerun discrepancy, not averaged away.

## Failure handling

- A crash keeps the partial `results/extension/` directory, its progress JSONL and the receipt. A fix is written as AMENDMENT-1.md and runs into a new directory; nothing is overwritten.
- If the seal check fails, the runner refuses to start; the change is either reverted or registered as an amendment with a new seal.
- If the on-path ratio is at or above 1 in more than 4 of 20 blocks, the paper's ordering did not hold on the cohort; D is still reported, with that stated next to it.
- A wide interval is reported as inconclusive. Block 23 is not added.

## Validation scope

Covers ijcnn1 only, 2,000-point blocks, L2-regularized logistic regression with lambda 1e-5, fractions 0.1 (primary) and 0.3, one SGD schedule, parameter norms up to the path's end (about 8.3 to 8.6 on the development blocks) and 10 times that, and this package's numpy reimplementation of CRAIG. Not covered: covtype, the full 49,990-point training set, other losses, non-convex models, the paper's per-method paths, training loss or speed, and the released code.

## Unrun

- The extension. Command (not run in this stage):
  `cd <workspace>/toolkit && python3 -m prt heavy -- ./environment/.venv/bin/python ./scripts/receipt_run.py ./results/receipts/extension.json.gz <workspace>/cache/datasets/study-028/ijcnn1.bz2 -- ./environment/.venv/bin/python ./scripts/run_extension.py`
- Covtype replica of Figure 2: `python3 -c "from sklearn.datasets import fetch_covtype; fetch_covtype(data_home='<workspace>/cache/datasets/sklearn')"` then a subsampled run; no runner written.
- Per-epoch loss residual check for Figure 1; no runner written.
- Novelty search for off-path gradient error checks in later coreset work.
