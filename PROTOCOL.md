# PROTOCOL: does the {Z1, Z2} advantage under the Bernoulli prior come from Z2 being a proxy for U?

## Status at registration
UNRUN; locally frozen on 2026-12-05 with `python3 -m prt seal`. Before the seal only the development slice in `results/exposure-ledger.md` was run (upstream prior, 20 epochs, 1 run per cell). No cell of the evaluation cohort below has run.

## Question
In the optimal adjustment set experiment of arXiv 2606.19361v1 (Table 1, Bernoulli prior), does the RMSE advantage of {Z1, Z2} over {Z1} depend on Z2 carrying information about the unobserved U?

## Hypothesis
Z2 lowers the estimator's error because it is a proxy for U, a parent of Y. Removing the U to Z2 dependence (Z2 then depends on Z1 only, so Z2 is independent of Y given T and Z1) should remove the advantage. Prediction: gap = RMSE({Z1}) minus RMSE({Z1, Z2}) is above zero under the paper's prior and within the equivalence margin of zero under the no-proxy prior.

## Data
Synthetic tasks sampled at run time, 1000 observations each, from the Figure 2a DAG.
- Proxy prior: the paper's Bernoulli prior, every parameter drawn from U(0, 1). Reimplemented in `src/prior.py` with the same parameter draws as upstream `experiments/paper/adjustment.py`.
- No-proxy prior: the same, except p(Z2 | U = 1, Z1 = z) is set equal to p(Z2 | U = 0, Z1 = z) for z in {0, 1}.
- Query: PATE from 1000 Monte Carlo samples per intervention (upstream `make_pate_query_fn`).

## Evaluation cohort
Rule fixed now: 4 replicate runs per cell, 4 cells (2 priors by 2 adjustment sets), 16 runs. Each run draws its own 2000 training, 200 validation and 1000 test tasks; nothing is shared with the development slice. Replicate r of {Z1} is paired with replicate r of {Z1, Z2} under the same prior by index only (the upstream code sets no seed, so runs do not share tasks). The development slice (upstream prior, 20 epochs) was used before the seal and is not part of the cohort.

## Methods
Upstream `metadentify` training (`run_meta_training_pipeline`) through `src/drive_cell.py`: Q-CNP, embedding 128, 2 layers, 32 quantile samples, 30 query points, batch 64, learning rate 1e-3, offline data, at most 100 epochs with early stopping on validation RMSE (patience 30), best checkpoint restored and calibrated before test. Runner: `scripts/run_protocol.py`, which checks the seal, refuses to overwrite `results/protocol/`, keeps one gzip receipt per cell and a JSONL progress log, then writes `results/protocol/analysis.json`.

Mechanism check: the no-proxy prior is the mechanism check itself; `tests/test_study.py` verifies that under it p(Z2 | U, Z1) does not change with U and that under the proxy prior it does.

## Control
The {Z1} adjustment set under the same prior, trained with the same code, scale and budget. It is the strongest equally informed comparison: it differs from {Z1, Z2} only by the one covariate whose role is being tested. The no-proxy prior is the control for the mechanism.

## Primary endpoint
Contrast C = mean proxy gap minus mean no-proxy gap, where each gap is RMSE({Z1}) minus RMSE({Z1, Z2}) on that run's 1000 test tasks. Numerical target for "mechanism supported": the 95% t interval of the proxy gap lies above 0, the 95% interval of the no-proxy gap lies within plus or minus the margin, and the 95% interval of C lies above 0.

## Analysis plan
- Independent unit: one replicate pair (one {Z1} run and one {Z1, Z2} run under the same prior). K = 4 per prior. No clustering beyond that.
- Method: per-prior mean gap with a 95% t interval on K - 1 = 3 degrees of freedom (t = 3.182); the same for C over the 4 index-paired differences. Code: `scripts/analysis.py`.
- Equivalence margin for a tie: 1.5% of the mean {Z1} RMSE under that prior. For scale, the paper's Bernoulli gap is 4.2% of its {Z1} RMSE (0.0018 of 0.0443).
- Discriminating-power check (development slice, one calculation): the standard error of an RMSE on n test tasks is about RMSE / sqrt(2n) if per-task errors are near normal. At the slice's RMSE of about 0.12 and n = 1000, that is 0.0027 per cell and 0.0038 per gap from test sampling alone. With K = 4 the interval half-width is at least 3.182 x 0.0038 / 2 = 0.006, about 5% of the RMSE, before any run-to-run training variance is added. So this design can resolve a proxy gap only if it is at least about 5% of RMSE, which is larger than the paper's 4.2%. The 20-epoch slice could not show the paper's ordering at all (spread between cells 0.052, 29 times the paper's gap). Changes made before the seal because of this: epochs 20 to 100, test tasks 500 to 1000, replicates 1 to 4. A cohort large enough to resolve a 4% gap with training variance included is outside this package's 2-hour budget.
- Minimum detectable effect: about 0.006 RMSE per gap under the assumptions above; the realised floor is the observed interval half-width, reported as is.
- Discordant-pair floor: not applicable (the endpoint is continuous). The count of replicate pairs with a positive gap is reported per prior as a secondary measure.
- Seeds: none settable in upstream code; replicates are independent draws.
- Inconclusive: the proxy-gap interval includes 0, or the no-proxy gap or C is resolved neither way. Labels are produced by `analysis.verdict` exactly as coded.

## Secondary measures
Per-cell test MAE, R2, 95% interval coverage and interval width (upstream metrics); count of replicate pairs with a positive gap per prior; epochs run before early stopping; wall time per cell.

## Costs
16 cells. Cost per cell at 100 epochs is not measured; estimate 3 to 5 minutes each, 48 to 80 minutes total, CPU only, about 0.1 GB of task files per cell. Run through `python3 -m prt heavy`.

## Rerun tolerance
A clean rerun of the whole cohort counts as consistent if it gives the same `label` and C differs by at most the larger of 0.006 RMSE and the original interval half-width of C. Single-cell RMSEs are not expected to match because runs are unseeded.

## Failure handling
A cell that exits non-zero or times out (30 minutes) keeps its receipt and log; the run stops at the analysis step because a cell file is missing. A fix goes in `AMENDMENT-1.md` with a new run directory; the failed directory is kept. Results are never overwritten.

## Validation scope
Covers only the Bernoulli prior of Table 1, the {Z1} and {Z1, Z2} sets, Q-CNP at 100 epochs and offline data. It does not test the RandomMLP prior, the empty set, the paper's 500-epoch online setting, or the Q-TNP backbone. A null result at this scale would not show the mechanism is absent at the paper's scale.

## Unrun
- The evaluation cohort: `cd <workspace>/toolkit && python3 -m prt heavy -- python3 ./scripts/run_protocol.py`
- RandomMLP column of Table 1 at any scale: not planned in this package.
- Cost per cell at 100 epochs: not timed before the seal.
