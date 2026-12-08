# CLAIMS

Every sentence and number meant for the site or the email. The machine-readable copy is `claims.json`; ids match.

| Id | Claim | Label | Evidence |
|---|---|---|---|
| C1 | Across 16 of 16 training runs (4 replicates of 4 cells), the test of whether Z2's benefit comes from proxying U was inconclusive. | actual local execution | results/protocol/analysis.json (label), results/extension-run.json |
| C2 | Under the paper's Bernoulli prior, RMSE({Z1}) minus RMSE({Z1, Z2}) averaged 0.0120, with a 95% interval of -0.0409 to 0.0650 over 4 replicate pairs; 2 of 4 pairs were positive. | actual local execution | results/protocol/analysis.json (result.proxy) |
| C3 | With the U to Z2 link removed, the same gap averaged 0.0094, with a 95% interval of -0.0612 to 0.0800 over 4 pairs; 3 of 4 pairs were positive. | actual local execution | results/protocol/analysis.json (result.noproxy) |
| C4 | The contrast between the two gaps averaged 0.0026, with a 95% interval of -0.0549 to 0.0602. | actual local execution | results/protocol/analysis.json (result.contrast) |
| C5 | Interval half-widths of 0.053 to 0.071 were about 9 to 12 times the planned 0.006 floor, driven by training variance between unseeded runs. | actual local execution | results/protocol/analysis.json, PROTOCOL.md (Analysis plan) |
| C6 | The four {Z1} runs under the paper's prior gave RMSE 0.0524, 0.1313, 0.0526 and 0.0764. | actual local execution | results/protocol/analysis.json (cells.proxy.z1) |
| C7 | The paper reports a Bernoulli gap of 0.0018 (0.0443 for {Z1}, 0.0425 for {Z1, Z2}). | proposed | arXiv 2606.19361v1 Table 1, quoted in BASELINE_FIDELITY.md |
| C8 | A separate validator passed 60 of 60 checks and rejected 6 of 6 planted corruptions. | separately implemented local validation | results/protocol-validation.json |
| C9 | A partial clean rerun of 2 of 16 cells gave RMSE 0.0588 (first 0.0535) and 0.0826 (first 0.0723), both inside the range of the original 4 replicates; the protocol's 16-cell rerun rule was not evaluated. | clean rerun | results/rerun.json |
| C10 | Runs used 100 epochs and offline data with 2000 training, 200 validation and 1000 test tasks, against the paper's 500 epochs with online data. | actual local execution | results/protocol/analysis.json (scale), BASELINE_FIDELITY.md |
| C11 | A 20-epoch baseline slice gave RMSE 0.0930 to 0.1455 with the paper's ordering reversed, a spread about 29 times the paper's gap. | actual local execution | results/baseline/summary.json, BASELINE_FIDELITY.md |
| C12 | The other 14 of 16 rerun cells, the RandomMLP prior and a cohort large enough to resolve a 4% gap are unrun. | unrun | results/rerun.json (unrun), PROTOCOL.md |
| C13 | Per-run test RMSE, replicates 1 to 4: proxy prior {Z1} 0.0524, 0.1313, 0.0526, 0.0764; proxy prior {Z1, Z2} 0.0535, 0.0709, 0.0682, 0.0719; no-proxy prior {Z1} 0.0723, 0.1427, 0.0606, 0.0729; no-proxy prior {Z1, Z2} 0.0603, 0.0834, 0.0456, 0.1217. | actual local execution | results/protocol/analysis.json (cells) |
| C14 | Per-pair gaps, RMSE({Z1}) minus RMSE({Z1, Z2}), pairs 1 to 4: proxy prior -0.0012, 0.0603, -0.0156, 0.0045; no-proxy prior 0.0119, 0.0593, 0.0150, -0.0488. | actual local execution | results/protocol/analysis.json (result) |

Notes:
- C7 quotes the paper, not a run of ours. None of the standard evidence labels covers a quoted published number; `proposed` is a placeholder for the auditor to confirm or replace.
- C9 uses a per-cell range rule set at rerun time, not the rule in PROTOCOL.md. It must never be shown as a cohort-level clean rerun or as "fresh reproduced".
- No claim says the paper's result failed to reproduce. The 100-epoch result is inconclusive, and the 20-epoch reversal is below the precision needed to say anything about Table 1.
