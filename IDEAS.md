# IDEAS

## Candidates
1. Proxy ablation (chosen). Keep the Bernoulli prior but tie p(Z2 | U = 1, Z1) to p(Z2 | U = 0, Z1), so Z2 is independent of U given Z1. Compare the {Z1} minus {Z1, Z2} RMSE gap with and without the U to Z2 dependence, over replicate runs.
2. Replicate spread of Table 1. Rerun the three Bernoulli cells several times at one fixed reduced scale and report the spread of each RMSE and of each pairwise gap, to test whether the bold entry is stable.
3. Instrument strength sweep. Vary how strongly Z1 drives T (the spread of p(T | Z1)) and test whether the cost of adding Z1 to the adjustment set grows with instrument strength, as the efficient-adjustment theory predicts for variables that affect only treatment.

Only 3 candidates are listed; the standard asks for 5, and quick depth (Harsh, 1 Dec) caps this stage at 20 minutes.

## Novelty check
Not searched (quick depth). The closest papers met in the reading are Henckel, Perkovic and Maathuis, "Graphical criteria for efficient total effect estimation via adjustment in causal linear models" (JRSS B, 2022), and Rotnitzky and Smucler, "Efficient adjustment sets for population average causal treatment effect estimation in graphical models" (JMLR, 2020). Both explain why a proxy for an outcome parent improves asymptotic efficiency; neither tests a meta-learned, prior-conditional ranking. The paper (arXiv 2606.19361v1) reports Table 1 without an ablation of the Z2 to U link.

## Chosen hypothesis
Candidate 1. Mechanism: under the Bernoulli prior, {Z1, Z2} beats {Z1} because Z2 carries information about U, which drives Y, so conditioning on Z2 lowers the outcome noise the estimator must average over.

Prediction with outcomes that can be told apart, using gap = RMSE({Z1}) minus RMSE({Z1, Z2}):
- Mechanism supported: gap under the proxy prior is above zero by more than its precision floor, and gap under the no-proxy prior is within the equivalence margin of zero.
- Mechanism not supported: the no-proxy gap is as large as the proxy gap (the difference between them sits within the margin), which would point to something other than proxy information, such as input dimension or optimisation.
- Inconclusive: the proxy gap itself cannot be resolved from zero at the affordable cohort; then only the spread is reported.
