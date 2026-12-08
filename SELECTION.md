# SELECTION

Professor: Kyunghyun Cho, NYU. Speed-first shortlist (at most 2 candidates, take the first that passes). Candidate list from the arXiv author query `au:Kyunghyun_Cho`, newest 40 entries, read 2026-12-05.

Chosen paper: Computational Identifiability (arXiv 2606.19361v1), reproducing Table 1 (optimal adjustment set selection).

## Candidate 1: Computational Identifiability

- Venue and year: arXiv preprint 2606.19361v1, June 2026 (NeurIPS 2026 style file in the source bundle; acceptance not stated).
- Authors: Lucius E. J. Bynum, Rajesh Ranganath, Kyunghyun Cho. Cho is last author (3 of 3). All three list "New York University" in the paper's author block. Bynum is listed on Cho's research-group page as a CDS Faculty Fellow.
- Open access: https://arxiv.org/abs/2606.19361 (PDF and LaTeX source both downloaded).
- Code: https://github.com/lbynum/metadentify, commit 01ad90548ce573f8c985c5dc53aa283a3fc89f0d (2026-06-19). LICENSE file read: MIT License, "Copyright (c) Package contributors". Also on PyPI as `metadentify`.
- Data: none downloaded. All data are synthetic, sampled from structural causal models defined in `experiments/paper/adjustment.py` (Bernoulli and random-MLP mechanisms) through `dowhy.gcm`. No data license needed.

### Feasibility gate (candidate 1)
- Authorship: pass (verified in the paper's author block and arXiv metadata).
- Access: pass (arXiv PDF and source).
- Artifact: pass (MIT code, pip dependencies: torch, pytorch-lightning, dowhy, econml, scikit-learn, wandb; W&B runs in `mode="disabled"` with `--disable_wandb`, so no account is needed).
- Data: pass (synthetic, generated locally).
- Compute fit: pass with risk, estimated and not measured. The paper's Table 1 setting is a Q-CNP, dataset size 1000, 30 query points, online training, 500 epochs, embedding 128, 2 layers (Appendix B, Table 2), and the paper says each meta-training run used up to 1 GPU for up to 5 hours. The repository's own local example uses 1000 train tasks, 100 validation, 100 test, 100 epochs. Table 1 needs 6 runs (3 adjustment sets by 2 SCM classes). At the repository's small local scale I estimate a few minutes per run on a laptop CPU, which fits about 15 minutes for the 6 runs; this is an estimate to be timed in the baseline stage, and epochs or tasks may need to shrink further.
- Scale: risk. The reported RMSE gaps are small (Bernoulli: 0.0444 vs 0.0443 vs 0.0425; RandomMLP: 0.9024 vs 0.9588 vs 0.9218). At reduced scale the ranking may sit inside seed noise, so the baseline stage needs several seeds before calling the ranking reproduced.
- Result: pass (first candidate to pass; candidate 2 not gated in depth).

### Substance scores (candidate 1)
- Scientific value: 21 of 30. A new, practical definition of identifiability tied to a search procedure; Table 1 is a small but direct test of it.
- Centrality: 20 of 25. Last-author paper with his own group's faculty fellow; causal ML is one of his current lines rather than his best-known NMT work.
- Headroom: 14 of 20. Table 1 reports one number per cell with no seed count or spread, which leaves room for a seed and scale study.
- Scale invariance: 8 of 15. The claim is about rankings, which can survive a smaller run, but the gaps are small.
- Application and fit: 7 of 10. CPU, pip, synthetic data; fits the laptop.
- Total: 70 of 100.

## Candidate 2: Conformal Policy Control

- Venue and year: ICML 2026 (arXiv 2603.02196v4 comment line).
- Authors: Drew Prinster, Clara Fannjiang, Ji Won Park, Kyunghyun Cho, Anqi Liu, Suchi Saria, Samuel Stanton. Cho is author 4 of 7. Affiliations not checked.
- Code, license, data: not checked.
- Feasibility gate: not run, because candidate 1 passed first. The abstract names natural-language question answering and biomolecular engineering experiments, which suggests model inference that may not fit a CPU in 15 minutes.
- Substance scores: not assigned.

## Why the winner won
Candidate 1 was the first to pass: MIT code installable with pip, synthetic data, a main-text table (Table 1) produced by 6 small CPU-sized runs, and Cho as last author. Its main risk is that Table 1's RMSE gaps are small, so the reproduction must report seed spread.
