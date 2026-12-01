# Findings: CRAIG's gradient approximation off the training path

Paper: Coresets for Data-efficient Training of Machine Learning Models (CRAIG), Mirzasoleiman, Bilmes and Leskovec, ICML 2020, arXiv 1906.01827v3. Data: ijcnn1 from the LIBSVM page, 20 held-out blocks of 2,000 points (40,000 of 49,990 training points). Code: this package's numpy reimplementation of per-class CRAIG. The released code has no license; it was read, not run.

## Primary result

- In 20 of 20 held-out blocks, CRAIG's error ratio against class-stratified random subsets at fraction 0.1 was lower at random parameter points than at SGD path points of the same norms (actual local execution, `results/extension/summary.json`).
- D is log(ratio off path) minus log(ratio on path). Cohort mean D was -0.661 (SD 0.177), 95 percent t interval -0.743 to -0.578, block range -0.959 to -0.367.
- exp(-0.661) is 0.52, so over the 20 blocks the off-path ratio was 0.52 times the on-path ratio as a geometric mean.
- The three preregistered targets were all met: mean at or below -0.223 (observed -0.661), interval upper end below 0 (observed -0.578), and at least 16 of 20 blocks negative (observed 20 of 20). The verdict under PROTOCOL.md is "advantage grows off path".
- Precision: the interval half-width was 0.083 against the 0.112 floor set before the run, so the protocol's inconclusive rule does not apply.

## The control beside it

- Stratified control, on path: CRAIG's largest error divided by the mean largest error of 20 stratified random subsets ranged from 0.390 to 0.852 and was below 1 in 20 of 20 blocks. The paper's ordering (CRAIG below random) held on every block. Off path the same ratio ranged from 0.228 to 0.360.
- The paper's own control, 20 uniform random subsets weighted by 1/fraction: D was -0.492 (95 percent interval -0.575 to -0.410), positive in 0 of 20 blocks. The on-path uniform ratio ranged from 0.308 to 0.648 and was below 1 in 20 of 20 blocks.
- The stratified control uses the same label information as CRAIG's per-class selection; the uniform one does not. D has the same sign under both.

## Secondary measures

- At 10 times the path norms: D was -0.294 (interval -0.404 to -0.184), positive in 1 of 20 blocks (block 11).
- At fraction 0.3: D was -0.389 (interval -0.523 to -0.254), positive in 1 of 20 blocks (block 21).
- Mechanism check, preregistered with 16 of 20 needed: the top 10 percent of points carried a larger share of the summed per-point gradient norm on path than off path in 20 of 20 blocks (on path 0.475 to 0.550 per block, off path 0.199 to 0.284). This fits the proposed reason, that on the path the gradient sits on a few points near the decision boundary which one pick per about 10 points represents poorly. The two move together across blocks, which is not a test of cause.
- Straddle fraction, the share of points on the other side of the decision boundary from their assigned pick: 0.005 to 0.020 on path, 0.041 to 0.059 off path.
- The Section 3.1 triangle bound at each point: 0.061 to 0.080 on path, 0.130 to 0.155 off path.

## Checks on the run

- Separately implemented local validation (`validate/validate_extension.py`, numpy only, no package imports): 22 of 22 checks pass. It recomputes the primary and the three secondary arms from the block files and agrees with summary.json within 1e-10. It rejected 8 of 8 planted corruptions. It does not recompute per-point gradient errors, CRAIG subsets or SGD paths.
- Clean rerun on the same laptop in the same locked environment: 1,320 of 1,320 block fields bitwise equal, largest D difference 0.0 against a 1e-9 tolerance, same 4 verdicts. This shows the run is deterministic. It does not show the CRAIG reimplementation is correct.

## What failed or differed

- Baseline gap size (development block 0, 2,000 points, actual local execution): the ordering reproduced, with CRAIG below the uniform random mean at 9 of 9 fractions. The CRAIG to random ratio at fraction 0.1 was 0.219 against about 0.70 read by eye from Figure 2, outside the 0.45 to 0.95 band set before the run. Absolute normalized errors were about 19 times below the paper's (0.021 against about 0.40 for CRAIG at 0.1). One visible cause is a difference in setup: our normalizer includes the full gradient norm at w = 0. That explanation is unverified.
- The epsilon curve of Figure 2 was not reproduced because Appendix B gives no constant.
- No run crashed and no amendment was written.

## Limits

- One dataset (ijcnn1), 2,000-point blocks, L2-regularized logistic regression with lambda 1e-5, one SGD schedule, fractions 0.1 and 0.3. The 20 blocks are disjoint but all come from one dataset.
- "Off path" means standard normal directions scaled to the path norms. Eq. 2 covers every w of bounded norm; random directions are one probe of that set, not its worst case.
- CRAIG and the controls were compared at shared points from one SGD run on the full block. The released code appears to evaluate each method on its own training path; this is inferred from the code, and the paper does not say.
- Three design choices were made after seeing development blocks 0 to 2 and before the seal: the direction of the hypothesis (development mean -0.53), raising the control subsets from 5 to 20, and adding the mechanism check. All three are in `results/exposure-ledger.md`. The 20 cohort blocks were not touched before the seal.
- The paper was an express read: 3 of 18 pages in full.
- The validation and the rerun both ran on this laptop. The 1e-6 cross-machine rule is untested. Memory use was not measured.

## Unrun

- Covtype replica of Figure 2: `python3 -c "from sklearn.datasets import fetch_covtype; fetch_covtype(data_home='<workspace>/cache/datasets/sklearn')"`, then a subsampled run. No runner is written.
- An independent reimplementation of the per-point error, the CRAIG greedy and the SGD path, checked against one block. No command is written.
- A rerun on another machine under the 1e-6 rule.
- Errors at the iterates of SGD on the CRAIG subset itself, the points Theorem 2 depends on. No runner is written.
- The Figure 1 per-epoch loss residual check. No runner is written.
- A novelty search for off-path gradient error checks in later coreset work; CREST (ICML 2023) and CoLM (2024) were not read.
