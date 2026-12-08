# scripts

- `run_baseline.py`: the 20-epoch baseline slice (3 cells).
- `run_protocol.py`: the sealed 16-cell protocol run, then `analysis.py`.
- `analysis.py`: the primary endpoint (gaps, contrast, 95% t intervals). Standard library only.
- `common.py`: shared paths and the cell command.
- `rerun_two_cells.py`: the partial clean rerun (2 of 16 cells) into `results/rerun-2cell/`.
- `rerun_protocol.py`: the full 16-cell clean rerun. Not run; it refuses to start while `results/rerun.json` exists.

Every runner refuses to overwrite earlier results.
