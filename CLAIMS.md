# Claims: study-028

Every sentence and number meant for the site or the email, with its evidence label and source. claims.json holds the same 13 claims with their display values. Nothing outside this list goes on the site or in the email.

| ID | Claim | Label | Evidence |
|---|---|---|---|
| C1 | In 20 of 20 held-out ijcnn1 blocks of 2,000 points, CRAIG's error ratio against class-stratified random subsets at fraction 0.1 was lower at random parameter points than at SGD path points of the same norms. | actual local execution | results/extension/summary.json (primary k and positive_blocks); results/extension-validation.json (recomputed negative_blocks_primary) |
| C2 | The cohort mean of D, the log of the off-path ratio minus the log of the on-path ratio, was -0.661, with a 95 percent t interval of -0.743 to -0.578. | actual local execution | results/extension/summary.json (primary mean, ci95); recomputed in results/extension-validation.json |
| C3 | As a geometric mean over the 20 blocks, the off-path ratio was 0.52 times the on-path ratio. | actual local execution | exp of the primary mean in results/extension/summary.json: exp(-0.6605) = 0.5166, rounded to 0.52 |
| C4 | All three preregistered targets were met: mean at or below -0.223, interval upper end below 0, and at least 16 of 20 blocks negative. | actual local execution | targets in PROTOCOL.md (sealed, results/freeze.json); verdict in results/extension/summary.json |
| C5 | On the path, CRAIG's error was below the stratified random mean in 20 of 20 blocks, with ratios from 0.390 to 0.852, so the paper's ordering held on every block. | actual local execution | results/extension/summary.json (on_path_ratio_below_1); range from the 20 block files, checked by results/extension-validation.json check 21 |
| C6 | Against the paper's uniform random control, D was -0.492, with a 95 percent interval of -0.575 to -0.410 and 0 of 20 blocks positive. | actual local execution | results/extension/summary.json (secondary uniform_D) |
| C7 | At 10 times the path norms D was -0.294 (interval -0.404 to -0.184), and at fraction 0.3 it was -0.389 (interval -0.523 to -0.254); each was positive in 1 of 20 blocks. | actual local execution | results/extension/summary.json (secondary stratified_D10 and stratified_D_f0.3) |
| C8 | The top 10 percent of points carried 0.475 to 0.550 of the summed per-point gradient norm on the path and 0.199 to 0.284 off it; the on-path share was higher in 20 of 20 blocks. | actual local execution | results/extension/summary.json (mechanism); ranges from the 20 block files, checked by results/extension-validation.json check 21 |
| C9 | A separately written validator passed 22 of 22 checks and rejected 8 of 8 planted corruptions; it recomputes block and cohort statistics, not per-point gradient errors. | separately implemented local validation | results/extension-validation.json (passed, checks, corruption_tests, scope) |
| C10 | A clean rerun on the same laptop matched 1,320 of 1,320 block fields bitwise, which shows determinism, not that the reimplementation is correct. | clean rerun | results/rerun.json (stats, matched) |
| C11 | On a development block, CRAIG's ratio to the uniform random mean at fraction 0.1 was 0.219, against about 0.70 read by eye from Figure 2; one visible cause is a difference in setup, our normalizer including the gradient at w = 0, and that explanation is unverified. | actual local execution | results/baseline/baseline-block0.json (rows); BASELINE_FIDELITY.md |
| C12 | Scope: ijcnn1 only, 2,000-point blocks, L2-regularized logistic regression, one SGD schedule, and this package's numpy reimplementation of CRAIG rather than the released code. | locally frozen | PROTOCOL.md, Validation scope (sealed, results/freeze.json) |
| C13 | Not run: a covtype replica, a rerun on another machine, an independent reimplementation of the per-point errors, and errors at the iterates of training on the CRAIG subset. | unrun | PROTOCOL.md Unrun; CONTINUATION.md |

Notes for the site and email writers:

- The result agrees with the paper's ordering on every block and extends it; it does not contradict the paper. The only differences from the paper are in magnitude on the development block (C11), framed as a difference in setup.
- Keep C12 and C13 next to C1 and C2 wherever those appear.
