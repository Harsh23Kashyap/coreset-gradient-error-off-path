# Paper selection: Baharan Mirzasoleiman

Depth: quick (Harsh, 1 Dec): at most 2 candidates, take the first that passes the feasibility gate. She has not named or offered a paper. The eligibility preliminary review path named in the stage card does not exist; a local screen file (fetched 2026-11-30) lists 25 Semantic Scholar papers. It was used only as a pointer. Both candidates below were checked against primary sources on 2026-12-01.

## Candidate 1: Coresets for Data-efficient Training of Machine Learning Models (CRAIG)

- Venue and year: ICML 2020 (PMLR 119). arXiv 1906.01827v3, 16 Nov 2020.
- Authors, verified on page 1 of the arXiv v3 PDF: Baharan Mirzasoleiman (first of 3 authors; Department of Computer Science, UCLA; corresponding author), Jeff Bilmes (Department of Electrical Engineering, University of Washington), Jure Leskovec (Department of Computer Science, Stanford University).
- Open access: https://arxiv.org/abs/1906.01827v3
- Code: https://github.com/baharanm/craig, commit b0374a27f2503e9058ac529b556b8f5dc8b68577 (2020-12-07). License: none. The shallow clone has no LICENSE file at the root, and raw.githubusercontent.com returned 404 for LICENSE, LICENSE.md and LICENSE.txt on the default branch. The code is therefore used only in private/, and the mechanism (per-class facility location greedy with cluster-size weights) gets reimplemented for anything public.
- Data: ijcnn1 from the LIBSVM binary datasets page (source cited there as DP01a; 49,990 training and 91,701 test points, 22 features). The page has no license text. Covertype comes from the UCI Machine Learning Repository under Creative Commons Attribution 4.0 International. The paper uses the LIBSVM covtype.binary version, 581,012 points and 54 features.

Feasibility gate:

- Authorship: pass. She is first author with a UCLA affiliation on v3.
- Access: pass. The arXiv PDF and LaTeX source bundle were downloaded.
- Artifact: pass, with a condition. The Python code is public but unlicensed. requirements.txt pins 2019 CUDA-era versions (tensorflow-gpu 1.14, pycuda, scikit-cuda, torch 1.4). The logistic regression path (logistic.py, util.py, lazy_greedy.py) needs only numpy, scipy and scikit-learn, all pip wheels on an Apple laptop. Nothing has to be compiled.
- Data: pass. ijcnn1.bz2 returned HTTP 200 on 2026-12-01. Covertype is on UCI and is also available through scikit-learn's fetch_covtype.
- Compute fit: pass at reduced scale. This is an estimate, not a measurement. Selection builds a pairwise distance matrix per class, so memory grows with the square of the class size. A 10,000-point training subsample needs at most 10,000 x 10,000 distances, about 0.8 GB in float64, which fits. The full covtype training half (290,506 points) does not fit, which is why the released code partitions the data (GreeDi). The Figure 2 replica at 10,000 points should take minutes on CPU; a run has to confirm that.
- Scale: in Figure 2 the weighted CRAIG subset's gradient error stays below that of same-size random subsets at every fraction from 0.1 to 0.9. This is a coverage property of each point and its nearest selected point, so it should still show on a subsample. Unverified until it runs.
- Wall-clock: every speedup number in the paper (2.75x, 4.5x, 2.5x, 5.6x, up to 6x) is a wall-clock time. The README says the reported times use the greedy implementation from summary analytics (smr.ai). Timing will not be reproduced. The primary target, Figure 2, measures gradient error and involves no timing. Figure 1's loss residual can be compared per epoch instead of per second.
- Gate result: PASS. Primary experiment: Figure 2, the gradient approximation error of CRAIG subsets against random subsets and the theoretical bound, on ijcnn1 and a covtype subsample, CPU only, numpy and scikit-learn.

Substance scores (judgment from the sections read):

- Scientific value 26/30: the first gradient-matching coreset for incremental gradient methods that comes with a convergence result. Theorem 2 says IG on the subset converges to a 2ε/µ neighborhood of the optimum at the same rate as IG on the full data.
- Centrality 23/25: she is first and corresponding author, and coresets for data-efficient training run through her later work (the screen file lists CREST, ICML 2023, and CoLM, 2024).
- Headroom 15/20: the error and the bound are checked only at parameter points from the optimization path, while Eq. (2) claims all w. The released gradient_difference code has a list accumulation pattern to check (reading notes). How the gap depends on subset fraction, dataset size and feature scaling is not reported.
- Scale invariance 12/15: the CRAIG versus random comparison at a fixed fraction should hold at 10,000 points. The absolute normalized errors will differ from the plot.
- Application and fit 7/10: the area recorded for her is "Data-efficient robust LM training". CRAIG is where that line starts, but its result is convex logistic regression, not an LM.
- Total: 83/100.

## Candidate 2: Beyond Semantic Entropy: Boosting LLM Uncertainty Quantification with Pairwise Semantic Similarity (SNNE)

- Venue and year: ACL Findings 2025 per the repository README. arXiv 2506.00245v1, 30 May 2025. One of three papers listed for her in local records.
- Authors: Dang Nguyen (UCLA CS), Ali Payani (Cisco Systems Inc.), Baharan Mirzasoleiman (last of 3 authors). Nguyen's and Payani's affiliations come from page 1 of the arXiv PDF. Her affiliation line was not in the extract read.
- Open access: https://arxiv.org/abs/2506.00245v1
- Code: https://github.com/BigML-CS-UCLA/SNNE, MIT License (LICENSE read: "Copyright (c) 2025 BigML-CS-UCLA"). Read from the main branch via raw.githubusercontent.com; no commit recorded.
- Data: the code downloads Hugging Face datasets for most tasks; BioASQ needs a manual download (README). Licenses were not checked because the paper failed the gate first.

Feasibility gate:

- Authorship: pass. Access: pass.
- Artifact: fail on this laptop. The README sets up a conda environment and installs flash-attn 2.6.1 with --no-build-isolation, which is a CUDA build. The pipeline generates answers with Phi3 and Llama3 (abstract) before any uncertainty score is computed, and the README lists no released generations to replay.
- Compute fit: fail. The primary experiment needs repeated LLM sampling across question answering, summarization and translation before scoring. That is not a 30 minute CPU run.
- Gate result: FAIL on compute and toolchain. Not pursued.

Substance scores (judgment from the abstract and README only): scientific value 20/30, centrality 18/25, headroom 12/20, scale invariance 6/15, application and fit 9/10. Total: 65/100.

## Chosen paper

Winner: Candidate 1, CRAIG (ICML 2020). It was the first candidate to pass the gate, she is its first author, and its primary result that involves no timing (Figure 2) runs on CPU with numpy and scikit-learn on public data. Two conditions carry forward. The code has no license, so it stays in private/ and the mechanism is reimplemented. No wall-clock speedup is reproduced.
