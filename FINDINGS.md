# Findings

Paper: Computational Identifiability (Bynum, Ranganath, Cho), arXiv 2606.19361v1, Table 1, Bernoulli prior. Question: does the lower RMSE of the {Z1, Z2} adjustment set over {Z1} depend on Z2 being a proxy for the unobserved U?

## Primary result: inconclusive

Label from `scripts/analysis.py`: "inconclusive: proxy gap not resolved from zero" (actual local execution, 16 of 16 cells exited 0, all ran 100 of 100 epochs; `results/protocol/analysis.json`).

- Proxy prior (the paper's prior): gap = RMSE({Z1}) minus RMSE({Z1, Z2}) has mean 0.0120, 95% t interval -0.0409 to 0.0650, over 4 replicate pairs. 2 of 4 pairs have a positive gap.
- No-proxy prior (the control, with the U to Z2 dependence removed): mean gap 0.0094, 95% interval -0.0612 to 0.0800, over 4 pairs. 3 of 4 pairs have a positive gap.
- Contrast C (proxy gap minus no-proxy gap): mean 0.0026, 95% interval -0.0549 to 0.0602, over 4 index-paired differences.

None of the three intervals excludes zero. The run neither supports nor rules out the proxy mechanism. The sign of the proxy gap agrees with the paper's ordering, but at this precision that agreement carries no weight.

## Why it is inconclusive: the precision floor was missed

The protocol planned a minimum detectable effect of about 0.006 RMSE per gap. The observed interval half-widths are 0.053 (proxy gap), 0.071 (no-proxy gap) and 0.058 (C), about 9 to 12 times that floor. The spread comes from run-to-run training variance between unseeded replicates, not from test sampling. Example: the four {Z1} runs under the proxy prior gave RMSE 0.0524, 0.1313, 0.0526 and 0.0764. The paper's own Bernoulli gap is 0.0018 (0.0443 minus 0.0425), far below what this design can resolve.

## What failed

- Baseline slice (20 epochs, 1 run per cell, 500 test tasks): all 3 cells ran, but RMSE was 0.0930 to 0.1455 against the paper's 0.0425 to 0.0444, and the ordering was reversed ({Z1} lowest, {Z1, Z2} highest). The spread between cells was about 29 times the paper's gap, so this slice says nothing about Table 1. See `BASELINE_FIDELITY.md`.
- The precision target of the protocol, as above.

## Checks that passed

- Separate validator (`validate/validate_protocol.py`, no imports from the producing code): 60 of 60 checks passed, and 6 of 6 planted corruptions were rejected (`results/protocol-validation.json`).
- Partial clean rerun: 2 of 16 cells rerun in fresh work directories with empty caches (`results/rerun.json`). proxy-both-r1 gave RMSE 0.0588 against 0.0535 first; noproxy-z1-r1 gave 0.0826 against 0.0723 first. Both fall inside the range of the 4 original replicates for that cell. This per-cell range rule was set at rerun time and is not the protocol's rule. The protocol's cohort rule (same label, C within tolerance) needs all 16 cells and was not evaluated.

## Limits

- Reduced scale: Q-CNP at 100 epochs with offline data (2000 training, 200 validation, 1000 test tasks per run). The paper trains for 500 epochs with online data. A null or unclear result here does not show the mechanism is absent at the paper's scale.
- Only the Bernoulli prior and the {Z1} and {Z1, Z2} sets were tested. RandomMLP, the empty set and the Q-TNP backbone were not.
- Upstream code sets no seed, so replicates do not share tasks and pairs are matched by index only.
- CPU only, on a shared machine; wall time per cell was 174 to 702 seconds.

## Unrun

- The other 14 of 16 cells of the clean rerun, and the protocol's cohort-level rerun rule: `cd <workspace>/toolkit && python3 -m prt heavy -- python3 ./scripts/rerun_protocol.py` (about 90 minutes; it refuses to run while `results/rerun.json` exists, so that record must be renamed first, never edited).
- A cohort large enough to resolve a gap of about 4% of RMSE once training variance is included: not designed; it is outside this package's 2-hour budget.
- The RandomMLP column of Table 1 at any scale.
