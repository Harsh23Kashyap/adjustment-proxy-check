# src

- `prior.py`: the Bernoulli prior for the Figure 2a DAG, with a switch that removes the U to Z2 dependence (the no-proxy control).
- `drive_cell.py`: trains and tests one cell with the authors' metadentify code and writes its test metrics as JSON.

Both files are sealed with `PROTOCOL.md` (`python3 -m prt check-seal .`).
