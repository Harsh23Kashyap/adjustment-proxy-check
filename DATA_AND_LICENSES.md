# Data and licenses

| Item | Source | License | Where |
|---|---|---|---|
| Training, validation and test tasks | Sampled at run time from the Figure 2a DAG (Bernoulli prior) by the authors' code and `src/prior.py`; no external dataset downloaded | ours (MIT) for `src/prior.py`; upstream sampling code MIT | `results/protocol/` holds per-cell metrics, not the tasks |
| metadentify | https://github.com/lbynum/metadentify, commit 01ad90548ce573f8c985c5dc53aa283a3fc89f0d | MIT | cloned into `private/code/`, not shipped |
| `environment/uv.lock`, `environment/upstream-pyproject.toml` | copied from the same commit | MIT | `environment/` |
| Paper text and Table 1 numbers | arXiv 2606.19361v1 | arXiv default license | quoted only as numbers; the PDF stays in `private/` |
| Our code, scripts, validator and site | this package | MIT (`LICENSE`) | `src/`, `scripts/`, `tests/`, `validate/`, `website/` |

Python dependencies (torch, pytorch-lightning, dowhy, numpy, wandb and their pins) are installed from the lockfile and not redistributed. W&B runs with `WANDB_MODE=disabled`.
