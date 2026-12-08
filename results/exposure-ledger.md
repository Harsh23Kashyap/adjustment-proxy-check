# Exposure ledger

What was seen before the seal, so later readers can judge how much the protocol was tuned to it.

| Date | What was run | Data seen | Used for |
|---|---|---|---|
| 2026-12-05 | Smoke run, upstream Bernoulli prior, {Z1, Z2}, 256 training tasks, 3 epochs | test RMSE 0.2797 on 128 tasks | timing only (33 s pipeline time) |
| 2026-12-05 | Baseline, upstream Bernoulli prior, 3 sets, 2000 training tasks, 20 epochs, 1 run each | test RMSE 0.1234, 0.0930, 0.1455 on 500 tasks each | BASELINE_FIDELITY.md; the discriminating-power check; raising epochs to 100 and adding replicates |

Nothing from the no-proxy prior has been run. No evaluation-cohort cell (results/protocol/) has been run.
