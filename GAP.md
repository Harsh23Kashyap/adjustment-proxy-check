# GAP

Paper: Computational Identifiability, Bynum, Ranganath and Cho, arXiv 2606.19361v1. Result in scope: Table 1, choosing an adjustment set by meta-learned estimation error.

## Demonstrated
- Setting: the DAG of Figure 2a (Z1 to Z2, Z1 to T, T to Y, U to Z2, U to Y, with U unobserved). Three observed adjustment sets are valid for the effect of T on Y: empty, {Z1} and {Z1, Z2}. All three are identifiable in the classical sense.
- Method: a quantile conditional neural process (Q-CNP) is meta-trained on tasks drawn from a prior over SCMs, one model per adjustment set, to predict PATE from 1000 observations. The set with the lowest test RMSE is called the conditional O-set for that prior.
- Data: synthetic only. Two priors: Bernoulli SCMs with every parameter drawn from U(0, 1), and random 2-layer MLP mechanisms with N(0, 1) noise.
- Result: under the Bernoulli prior {Z1, Z2} has the lowest RMSE (0.0425 against 0.0443 for {Z1} and 0.0444 for empty); under the RandomMLP prior the empty set is lowest (0.9024 against 0.9218 and 0.9588).
- Assumptions: the ranking is conditional on the prior, the hypothesis space (Q-CNP, embedding 128, 2 layers) and the training budget (500 epochs, online data).

## Reproducible here
- The Bernoulli column on CPU at reduced scale (2000 offline training tasks, 20 epochs, one run per cell), using the authors' MIT code. See BASELINE_FIDELITY.md.
- Not here: the 500-epoch online setting (the paper reports up to 5 GPU hours per run) and the RandomMLP column, which the time box does not cover.

## Weakness
- Table 1 gives one number per cell with no seed count or spread. The Bernoulli gap between {Z1} and {Z1, Z2} is 0.0018 RMSE, about 4% of the RMSE. The upstream code sets no random seed, so the run-to-run spread of that gap is unknown.
- A rough sampling floor: if per-task errors are close to normal, the standard error of an RMSE estimated on n test tasks is about RMSE / sqrt(2n). At RMSE 0.043 and n = 1000 that is 0.00096 per cell, so the standard error of a difference between two independent cells is about 0.0014, close to the 0.0018 gap. From test-set sampling alone, one run per cell cannot separate {Z1} from {Z1, Z2}. This is a calculation, not a measurement.
- The paper does not test why {Z1, Z2} wins under the Bernoulli prior. The classical account is that Z2 is a proxy for U, a parent of Y, so it explains outcome variance; Z1 affects only T. If that is the mechanism, the advantage should vanish when Z2 carries no information about U.

## Prior work
- Henckel, Perkovic and Maathuis (JRSS B, 2022) and Rotnitzky and Smucler (JMLR, 2020), both cited by the paper, give graphical criteria for the asymptotically efficient adjustment set. Their theory covers the large-sample variance of specific estimators; the paper's contribution is a finite-sample, prior-conditional ranking by a learned estimator.
- The paper itself does not run seeds or a mechanism ablation for Table 1 (checked in the main text and Appendix B of v1). Later work was not searched (quick depth).

## Outcomes
- Useful: with replicate runs the {Z1} minus {Z1, Z2} RMSE gap is positive beyond its spread under the paper's Bernoulli prior and falls to within an equivalence margin of zero when the U to Z2 dependence is removed. That would tie the ranking to the proxy mechanism.
- Tie: the gap is positive under both priors, or within the margin under both. The ranking then does not depend on Z2 being a proxy for U at this scale.
- Failure: the gap cannot be resolved from its spread under the paper's prior at the affordable scale; the study then reports the spread and makes no mechanism claim.
