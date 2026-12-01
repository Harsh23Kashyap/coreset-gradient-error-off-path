# Baseline fidelity: CRAIG Figure 2 (gradient approximation error), ijcnn1

Reported, Ours and Tolerance were written on 2026-12-01 before the baseline script existed or ran. Verdict is appended after the run.

## Reported

- Source: Mirzasoleiman, Bilmes and Leskovec, ICML 2020, arXiv 1906.01827v3, Figure 2 (page 8), right panel (ijcnn1, 49,990 training points, 22 features, L2-regularized logistic regression, lambda = 1e-5).
- Quantity: norm of the difference between the full gradient and the weighted subset gradient, divided by the largest full gradient norm sampled, against the fraction of data selected (0.1 to 1.0). Curves: CRAIG, several random subsets and their average, and the theoretical bound epsilon.
- Values read by eye from a 220 dpi render, so approximate: at fraction 0.1, CRAIG about 0.40, random average about 0.57, epsilon about 0.75; at fraction 0.2, CRAIG about 0.17, random average about 0.40, epsilon about 0.53. The CRAIG to random ratio is about 0.70 at 0.1 and about 0.43 at 0.2.
- Ordering: CRAIG is below the random average at every fraction shown, in both panels. Every curve reaches 0 at fraction 1.0.
- No released outputs, logs or checkpoints: the repository at commit b0374a27f2503e9058ac529b556b8f5dc8b68577 has code only, so a replay of released outputs is not possible. The baseline is a small separate run instead.

## Ours

- Data: ijcnn1 training file from the LIBSVM page (sha256 in FEASIBILITY.md). The 49,990 training points are shuffled with seed 20261201 and cut into 24 disjoint blocks of 2,000 points. Blocks 0 to 2 are the development slice (6,000 of 49,990 points, 12.0 percent). The baseline uses block 0 only (2,000 points, 4.0 percent); blocks 1 and 2 are used only by the discriminating-power check.
- Selection: per-class facility location greedy on Euclidean feature distances, similarity equal to the class's largest distance minus the distance, per-class subset size round(fraction x class size), weight of a selected point equal to the number of same-class points nearest to it. Reimplemented in numpy from the paper's description; the unlicensed released code is not used or copied.
- Random control: 5 uniform random subsets per fraction, size floor(fraction x 2,000), each point weighted 1/fraction, as described for Figure 2.
- Parameter points: one shared path for all methods, 20 epochs of per-sample SGD on the full 2,000-point slice from w = 0 (step 0.1 / (1 + epoch), seed 20261201), with w = 0 and the 20 end-of-epoch points, 21 points in total. The paper evaluates each method along the path of a model trained on that method's own subset, up to 20 epochs of its best run. This is a setting difference.
- Model: logistic loss with a bias term and L2 penalty 0.5 x 1e-5 x ||w||^2 on the weights, gradients evaluated at the parameter point given.
- Measure: for each subset, the largest error over the 21 points divided by the largest full gradient norm over the same points. For random subsets, the 5 values are averaged.
- Fractions: 0.1 to 0.9 in steps of 0.1 (9 fractions).
- Not compared: the epsilon curve. Appendix B bounds the logistic gradient distance by ||x_i - x_j|| O(||w||) and gives no constant, so the plotted epsilon cannot be rebuilt from the text. Absolute error values are recorded but not judged, because the slice is 25 times smaller than the paper's training set and the paths differ.

## Tolerance

Stated before running:

- Primary, the ordering: CRAIG normalized error below the random average at 9 of 9 fractions passes. 7 or 8 of 9 is a partial match. 6 or fewer is a failure to reproduce the ordering.
- Secondary, the size of the gap at fraction 0.1: the CRAIG to random ratio within 0.45 to 0.95 (the eye-read 0.70, plus or minus 0.25) is a match. Outside that range is recorded as a magnitude difference and does not change the primary verdict.
- Fraction 0.2 ratio: recorded, not judged.

## Verdict

Filled after the run, below this line.

Run: 2026-12-01, `scripts/run_baseline.py` through `prt heavy` and `scripts/receipt_run.py`; 24.6 s inside the script. Output `results/baseline/baseline-block0.json`, receipt `results/receipts/baseline-block0.json.gz`. Evidence label: actual local execution, development slice only.

| Fraction | CRAIG | Random mean (5 runs) | Random range | Ratio |
|---|---|---|---|---|
| 0.1 | 0.0214 | 0.0980 | 0.0900 to 0.1139 | 0.219 |
| 0.2 | 0.0098 | 0.0604 | 0.0513 to 0.0706 | 0.162 |
| 0.3 | 0.0068 | 0.0484 | 0.0436 to 0.0558 | 0.141 |
| 0.5 | 0.0033 | 0.0331 | 0.0248 to 0.0412 | 0.099 |
| 0.9 | 0.0010 | 0.0120 | 0.0096 to 0.0148 | 0.082 |

Fractions 0.4, 0.6, 0.7 and 0.8 are in the JSON; CRAIG is below the random mean there too.

- Primary, ordering: CRAIG below the random mean at 9 of 9 fractions, and below the lowest of the 5 random runs at 9 of 9. Within tolerance: the ordering reproduces.
- Secondary, gap size at 0.1: ratio 0.219, outside the 0.45 to 0.95 band. Recorded as a magnitude difference: on this slice CRAIG's advantage looks larger than in the paper's panel.
- Absolute values are about 19 times below the paper's (0.021 against about 0.40 for CRAIG at 0.1). One visible cause: the normalizer is the full gradient norm at w = 0 (0.444), while at the end of epoch 1 it is already 0.0204, so including w = 0 shrinks every normalized error. Whether the paper's sampled points include w = 0 is not stated. This explanation is unverified.
- The development blocks also show that the ratio depends on which points are included: without w = 0 (the 20 end-of-epoch points), the uniform-control ratio at 0.1 is 0.297 to 0.509 over blocks 0 to 2 (`results/power-check-2.json`).
- Decision: proceed. The ordering, the property the extension builds on, reproduces on the development slice.
