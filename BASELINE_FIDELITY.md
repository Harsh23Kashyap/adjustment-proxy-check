# BASELINE_FIDELITY

Written 2026-12-05 before the baseline run. The Verdict section is filled after it.

## Reported
Table 1 of arXiv 2606.19361v1 (Section 4.1), test RMSE of a Q-CNP predicting PATE, Bernoulli SCM prior: empty set 0.0444, {Z1} 0.0443, {Z1, Z2} 0.0425 (lowest, bold). RandomMLP prior: empty 0.9024 (lowest), {Z1} 0.9588, {Z1, Z2} 0.9218. One number per cell; no seed count or spread is given. Settings from Appendix B, Table 2: dataset size 1000, 30 query points, online training, test size 1000, 500 epochs, embedding 128, 2 layers, 32 quantiles per batch.

The authors release code (MIT) but no checkpoints, logs or per-task outputs, so a released-output replay is not possible. This baseline retrains at reduced scale.

## Ours
- Code: upstream `experiments/paper/adjustment.py` and the `metadentify` package at commit 01ad90548ce573f8c985c5dc53aa283a3fc89f0d, called through `src/drive_cell.py` with the W&B logger off.
- Bernoulli prior only, three cells (empty, {Z1}, {Z1, Z2}), one run each. RandomMLP is not run here (time box).
- Offline data instead of online: 2000 training tasks, 200 validation tasks, 500 test tasks (paper: online, test size 1000).
- 20 epochs instead of 500. Embedding 128, 2 layers, 32 quantile samples, 30 query points, dataset size 1000, as in the paper.
- Upstream code sets no seed; each run draws its own SCMs and tasks, so the three cells do not share test tasks.
- CPU only (Apple laptop), no GPU.
- Runner: `scripts/run_baseline.py`, receipts in `results/baseline/receipts/`, progress in `results/baseline/progress.jsonl`.

## Tolerance
Stated before running:
- Ordering: reproduced on this slice if RMSE({Z1, Z2}) is below both RMSE(empty) and RMSE({Z1}). With one unseeded run per cell this is weak evidence either way; it is a pipeline check, not a test of the paper's claim.
- Absolute level: within tolerance if each cell's RMSE lies in 0.021 to 0.089 (half to twice the reported 0.0425 to 0.0444). Outside that band the run is labelled reduced-scale and the absolute numbers are not compared.
- Pipeline: every cell exits 0 and writes its JSON.

## Verdict
Filled 2026-12-05 after the run (actual local execution; receipts in `results/baseline/receipts/`, summary in `results/baseline/summary.json`). All 3 cells exited 0, in 69 to 80 seconds each.

| Adjustment set | Our test RMSE (500 tasks) | Reported RMSE |
|---|---|---|
| empty | 0.1234 | 0.0444 |
| {Z1} | 0.0930 | 0.0443 |
| {Z1, Z2} | 0.1455 | 0.0425 |

- Pipeline: within tolerance (3 of 3 cells ran and wrote JSON).
- Absolute level: outside tolerance. All 3 cells sit above 0.089; this is a reduced-scale run (20 of 500 epochs, offline data).
- Ordering: not reproduced. {Z1} is lowest and {Z1, Z2} highest, the reverse of the paper's bold entry. The cell-to-cell spread here (0.093 to 0.146) is about 29 times the paper's 0.0018 gap, so with one unseeded, under-trained run per cell the ordering carries no information about the paper's claim.
- Decision: the discrepancy is attributed to under-training until replicates show otherwise; this is an untested explanation. The protocol raises training to 100 epochs, adds replicates and states an explicit precision floor (PROTOCOL.md). No claim about Table 1 is made from this slice.
