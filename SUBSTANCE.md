# SUBSTANCE

## What an expert learns
At laptop scale (Q-CNP, 100 epochs, 4 unseeded replicates per cell), the RMSE range across replicates of one cell (0.052 to 0.131, a range of 0.079) is about 44 times the paper's 0.0018 Bernoulli gap, so Table 1's ordering of adjustment sets cannot be checked, or explained by the Z2 proxy mechanism, without seeds and many more replicates.

## Strongest objection
The run is too small and too short to say anything about the paper: 100 of the paper's 500 epochs, offline instead of online data, and K = 4 pairs, so the 95% intervals are about 9 to 12 times wider than planned. An inconclusive label here may only reflect under-training. Training variance at the paper's full scale is not measured, and the paper gives one number per cell with no spread, so it is open whether the paper's 0.0018 gap would itself survive replicates.

## Auditor verdict
Accept. All 14 claims in claims.json trace to results/protocol/analysis.json, results/rerun.json, results/protocol-validation.json or the paper's Table 1 as quoted in BASELINE_FIDELITY.md, and the site states them with denominators. The finding is thin in effect size (inconclusive, intervals 9 to 12 times the planned floor), but it reports the miss as a miss and names the cause, so it is accepted as a stated null at laptop scale, not parked. The rerun is partial (2 of 16 cells) and is described that way everywhere it appears.
