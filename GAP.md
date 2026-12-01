# Gap: where CRAIG's gradient approximation is checked

Paper: Coresets for Data-efficient Training of Machine Learning Models (CRAIG), Mirzasoleiman, Bilmes and Leskovec, ICML 2020, arXiv 1906.01827v3. Express read (3 of 18 pages in full, 15 skimmed); see READ_COVERAGE.json.

## Demonstrated

- Method (Sections 3.1 and 3.2): pick a weighted subset S so that the weighted subset gradient stays within epsilon of the full gradient for every parameter w (Eq. 2). The error is bounded by the sum over points of the gradient distance to the nearest selected point; for logistic regression that distance is at most the feature distance times O(||w||) when ||w|| is bounded (Appendix B, which gives no constant). The bound is minimized by facility location greedy, per class.
- Theory (Theorem 2): incremental gradient methods on S converge to a 2 epsilon / mu neighborhood of the optimum at the full-data rate.
- Evidence for the approximation (Figure 2, page 8): on covtype and ijcnn1 with L2-regularized logistic regression, the normalized gradient error of the CRAIG subset is below the average of same-size random subsets at every fraction from 0.1 to 0.9, and below the epsilon curve. Assumptions: convex loss, labels used for per-class selection, random subsets weighted by the inverse fraction.
- How the points were sampled: the published sentence says the full gradient was sampled at various points in the parameter space. The LaTeX source has the phrase "along the optimization path" commented out in that sentence, and the released code at commit b0374a27 takes the points from each method's saved training path (up to 20 epochs), with a block that draws uniform random parameters left commented out. So Figure 2 most likely shows path points only, and each method is evaluated on its own path. This is inferred from the source and the code; the paper does not say it.

## Reproducible here

- Ordering on ijcnn1 (actual local execution, development block 0, 2,000 of 49,990 points): CRAIG below the uniform random mean at 9 of 9 fractions with shared path points (BASELINE_FIDELITY.md).
- Not reproducible here: the plotted epsilon curve (no constant in Appendix B), the absolute error levels (our normalizer differs, see BASELINE_FIDELITY.md), covtype at full size (the per-class distance matrix for 290,506 points does not fit in memory), and every wall-clock speedup.

## Weakness

- Eq. 2 is a claim about all w in a bounded set, and the bound behind it holds for any w of bounded norm. The evidence checks path points only, where the decision boundary is being fitted to the data. Nothing reported shows the advantage at other points of the same norm, which is what the bound covers.
- The random control is uniform over the whole training set, while CRAIG uses the labels to select per class. A class-stratified random subset uses the same label information; it is the equally informed control and is not reported.
- Each method is evaluated on its own training path, so CRAIG and random are compared at different parameter points.

## Prior work

- Novelty was not searched at quick depth. Closest work met in the reading: the CRAIG paper itself, whose released code contains a disabled random-parameter evaluation, and the two papers it cites for the gradient distance bound (Allen-Zhu, Yuan and Sridharan 2016, Exploiting the structure: stochastic gradient methods using raw clusters; Hofmann, Lucchi, Lacoste-Julien and McWilliams 2015, Variance reduced stochastic gradient descent with neighbors), known here only from the bibliography. Later work from her group listed in the screen file (CREST, ICML 2023; CoLM, 2024) was not read.

## Outcomes

- Useful: a clear answer, on held-out blocks, to whether CRAIG's advantage over stratified random subsets at fraction 0.1 changes between path points and random-direction points of the same norm, with a mechanism check that either supports or rejects the stated reason.
- Tie: the ratio changes by less than a factor of 1.25 in either direction (log margin 0.223). That supports the bound's w-independent reading.
- Failure: the cohort interval is too wide to call either way, or the on-path ordering itself fails on the cohort. Either is reported as it comes out.
