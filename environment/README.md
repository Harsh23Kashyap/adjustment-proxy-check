# Environment

Python 3.12.13 (uv-managed), uv 0.11.31, macOS on Apple silicon, CPU only.

The lockfile is the authors' own `uv.lock` from https://github.com/lbynum/metadentify at commit 01ad90548ce573f8c985c5dc53aa283a3fc89f0d (MIT), copied here as `environment/uv.lock` (sha256 8ab4b4c9ee32e78e65d4ccc69807fac7266405d59381b15858d59ea47059973f) with its `pyproject.toml` as `environment/upstream-pyproject.toml` (one change from upstream: the author email in the `authors` list is removed from this copy). Key pins it resolves to: torch 2.12.0, pytorch-lightning 2.6.1, dowhy 0.14, numpy 2.4.5, wandb 0.27.0.

Fresh machine:

```
git clone https://github.com/lbynum/metadentify private/code/metadentify
git -C private/code/metadentify checkout 01ad90548ce573f8c985c5dc53aa283a3fc89f0d
cd private/code/metadentify
UV_PROJECT_ENVIRONMENT=<package>/private/venv uv sync --frozen --no-dev --python 3.12
```

The virtual environment lives in `private/venv` (about 1.1 GB) and is not part of the public files. W&B runs with `WANDB_MODE=disabled`; no account or key is needed. Runs use a cleared environment (`HOME=/tmp/study-run-home`, `PATH=/usr/bin:/bin`) so no credentials reach the training process.

Checkpoints and task files written during a run are produced locally by `torch.save` in the same run and read back by the same code; no third-party pickle is loaded.
