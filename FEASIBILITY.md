# FEASIBILITY

Checked 2026-12-05 on this laptop (Apple silicon, macOS, CPU only, 38 GB free disk at start).

## Tools
- uv 0.11.31 (Homebrew), Python 3.12.13 (uv-managed).
- Resolved from the authors' `uv.lock`: torch 2.12.0, pytorch-lightning 2.6.1, dowhy 0.14, numpy 2.4.5, wandb 0.27.0 (disabled at run time).

## Install commands run
```
cd private/code/metadentify
UV_PROJECT_ENVIRONMENT=<package>/private/venv uv sync --frozen --no-dev --python 3.12
```
The same command was first run into `environment/.venv` (58 s wall time); that copy served the baseline and was then deleted so the public `environment/` folder holds only text files.

## Pinned inputs
| Input | Revision | sha256 |
|---|---|---|
| metadentify code | 01ad90548ce573f8c985c5dc53aa283a3fc89f0d | n/a (git commit) |
| `environment/uv.lock` (authors' lockfile, MIT) | same commit | 8ab4b4c9ee32e78e65d4ccc69807fac7266405d59381b15858d59ea47059973f |
| Paper PDF, arXiv 2606.19361v1 | v1 | ab5d24ca6497bc78fb33dac9d1aa4c09c5b32e60bdabefd4bb325c1897b4509f |

No dataset is downloaded; every task is sampled from the SCM prior at run time.

## Preflight
- Smoke run (256 training tasks, 3 epochs): exit 0, 33 s pipeline time, about 6.5 minutes wall time including the wait for the shared heavy-job lock.
- Baseline (3 cells, 2000 training tasks, 20 epochs, 500 test tasks): 3 of 3 cells exit 0, 69 to 80 s each.
- Unit tests (`private/venv/bin/python -m unittest discover -s tests`): 7 of 7 pass.
- Disk: `private/venv` 1.1 GB; `results/` 178 MB after deleting baseline checkpoints.

## Fit for the protocol
The protocol runs 16 cells at 100 epochs and 1000 test tasks. Cost per cell at that scale is not measured; scaling the 20-epoch timing by epochs gives an estimate of 3 to 5 minutes per cell, so 48 to 80 minutes in total. That estimate assumes training time grows linearly with epochs and data generation is a fixed share; neither is measured.
