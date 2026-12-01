# Ideas

Quick depth: at least 2 candidates, no literature search.

## Candidates

1. Off-path check (chosen). Compare CRAIG's error ratio against random subsets at SGD path points and at random-direction points with the same norms. Tests the all-w claim of Eq. 2 within the norm range the path covers. Cost: CPU minutes on 2,000-point blocks.
2. Equally informed control. Replace uniform random subsets with class-stratified random subsets of the same per-class sizes and see how much of CRAIG's advantage is class stratification alone. Folded into candidate 1 as its control arm.
3. Norm growth. Repeat the off-path check at 10 times the path norms, where Appendix B's O(||w||) factor is larger and the sigmoid is sharper. Kept as a secondary measure; on development blocks 0 to 2 its per-block values had an SD of 0.41 on the log scale, too noisy for a primary endpoint at the available cohort size.
4. Feature scaling. CRAIG's distances are Euclidean on raw features; covtype mixes features with very different ranges. Compare selection on raw and standardized covtype features. Not chosen: needs the covtype download and per-class distance matrices that only fit after heavy subsampling.

## Novelty check

Not searched (quick depth). The closest paper met in the reading is the CRAIG paper itself: its text says the gradients were sampled at various points in the parameter space, while its released code samples the training path and leaves a random-parameter variant disabled. The papers it cites for the gradient distance bound (Allen-Zhu, Yuan and Sridharan 2016; Hofmann, Lucchi, Lacoste-Julien and McWilliams 2015) were seen only in its bibliography. Whether later work (for example CREST, ICML 2023) already reports off-path errors was not checked.

## Chosen hypothesis

Stated after the development blocks 0 to 2 were seen (results/exposure-ledger.md); the evaluation blocks 3 to 22 are untouched.

- H1: on ijcnn1 at fraction 0.1, CRAIG's error ratio against stratified random subsets is lower at random directions with the path's norms than at the path points. In log terms, D = log(ratio off path) - log(ratio on path) has a cohort mean at or below -log(1.25) with a 95 percent interval below 0. The development blocks gave D of -0.27, -0.63 and -0.70.
- Mechanism proposed: along a training path the per-point gradient mass concentrates on the few points near the decision boundary, and a medoid that stands for about 10 points cannot represent a sum dominated by a few of them. At a random direction of the same norm, about half the points sit on the wrong side, gradient mass is spread over many points, and same-class neighbors keep similar gradients. Check: the share of summed gradient norm carried by the top 10 percent of points is higher on path than off path in at least 80 percent of cohort blocks. This measure was added before the seal and was not computed on the development blocks.
- Outcomes that can be told apart: H1 (advantage grows off path); a tie (interval inside plus or minus log 1.25, which fits the bound's w-independent reading); the reverse (advantage shrinks off path, the concern that path points flatter CRAIG); or inconclusive. If H1 holds and the mechanism check fails, the effect is reported without the proposed reason.
