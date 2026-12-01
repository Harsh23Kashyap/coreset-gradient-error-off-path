# Substance: study-028

## What an expert learns

On 20 of 20 held-out ijcnn1 blocks, CRAIG's error relative to an equally informed stratified random subset at fraction 0.1 was lower at random points with the path's norms than at the SGD path points Figure 2 uses (mean log difference -0.661, 95 percent interval -0.743 to -0.578), so on this setup the path-only check did not flatter CRAIG.

## Strongest objection

Theorem 2 depends on the error at the iterates of training on the CRAIG subset, and neither point set here measures that: the on-path points come from SGD on the full block, and the off-path points are random directions that training never visits. So the result says the path-point check in Figure 2 is not a favorable sample of the bounded set in Eq. 2, but it says nothing about the error where CRAIG training actually runs, or about training loss or speed. Two further limits sit under it: the per-point errors come from one numpy reimplementation that only a same-machine rerun has checked, and the direction of the hypothesis was chosen after three development blocks (development mean -0.53). What would answer the main objection is unrun: errors at the iterates of SGD on each method's own subset.

## Auditor verdict

Accept, for the setup stated in C12. Every number in the sentence above traces to results/extension/summary.json, and this audit recomputed it from the 20 block files: D below 0 in 20 of 20 blocks, mean -0.661, exp(mean) 0.517. The design held up under the checks run: the cohort is 20 blocks held out from the 3 development blocks that chose the direction, PROTOCOL.md was sealed before the run (check-seal PASS), the stratified control and the paper's uniform control agree in sign (0 of 20 blocks positive under each), the validator passed 22 of 22 checks and rejected 8 of 8 planted corruptions, and a same-machine rerun matched 1,320 of 1,320 block fields. The strongest objection stands: the result covers the evaluation points of Figure 2, not the iterates of CRAIG training, and the site, FINDINGS.md and the email all say so. It is one dataset and one reimplementation, which is enough for a quick-depth package and not enough for a general claim about CRAIG.
