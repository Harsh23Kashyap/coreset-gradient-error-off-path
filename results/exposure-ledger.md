# Exposure ledger

What was looked at before the seal. Data: ijcnn1 training file, shuffled with seed 20261201 into 24 blocks of 2,000 points (block 23 ends at point 48,000; the last 1,990 shuffled points are in no block).

| Date | What | Blocks seen | Output |
|---|---|---|---|
| 2026-12-01 | Load the training file, count points and positives | all 49,990 points, labels and counts only | results/baseline/baseline-block0.json |
| 2026-12-01 | Baseline, Figure 2 ordering, 5 uniform random subsets | 0 | results/baseline/baseline-block0.json |
| 2026-12-01 | Discriminating-power check, 5 random subsets per control | 0, 1, 2 | results/power-check.json |
| 2026-12-01 | Discriminating-power check, 20 random subsets per control | 0, 1, 2 | results/power-check-2.json |

- The direction of H1 was chosen after seeing the power checks (D negative in 3 of 3 development blocks).
- The gradient concentration measure (top 10 percent share) was added after the power checks and was never computed on any block.
- Blocks 3 to 22, the evaluation cohort, have not been passed to any selection, gradient or endpoint code. Block 23 is a spare and is not used.
