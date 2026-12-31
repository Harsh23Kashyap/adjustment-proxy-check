# Does Z2 help because it proxies U? A small test of Computational Identifiability

[Open the interactive study](https://harsh23kashyap.github.io/adjustment-proxy-check/)

An independent study of Computational Identifiability (Bynum, Ranganath and Cho, arXiv 2606.19361v1). It reruns the paper's Bernoulli adjustment-set comparison (Table 1) at laptop scale and adds a no-proxy control.

## Question

In Table 1, the {Z1, Z2} adjustment set has lower RMSE than {Z1} under the Bernoulli prior. Does that benefit depend on Z2 being a proxy for the unobserved U?

## Finding: inconclusive

Over 16 of 16 training runs (2 priors, 2 adjustment sets, 4 replicates each; every run exited 0 after 100 of 100 epochs):

- Paper's prior: gap RMSE({Z1}) minus RMSE({Z1, Z2}) averaged 0.0120, 95% interval -0.0409 to 0.0650, over 4 replicate pairs; 2 of 4 pairs were positive.
- Control (U to Z2 link removed): the same gap averaged 0.0094, 95% interval -0.0612 to 0.0800, over 4 pairs; 3 of 4 were positive.
- Contrast between the two gaps: 0.0026, 95% interval -0.0549 to 0.0602.

No interval excludes zero. Interval half-widths of 0.053 to 0.071 were about 9 to 12 times the planned 0.006 floor, because training variance between unseeded runs is large. The paper's own Bernoulli gap is 0.0018, so this design cannot check it. Details and claims: `FINDINGS.md`, `CLAIMS.md`, `claims.json`.

## What was reproduced, extended and built

- Reproduced: a 20-epoch baseline slice of the paper's Bernoulli setting with the authors' code. RMSE was 0.0930 to 0.1455 against the paper's 0.0425 to 0.0444, with the ordering reversed; see `BASELINE_FIDELITY.md`.
- Extended and measured: a sealed protocol (`PROTOCOL.md`) that adds a no-proxy prior (`src/prior.py`) and compares the gap under both priors.
- The site (`website/`) shows the question, the result with its control, and a bench to step through each of the 8 replicate pairs, with an export that carries provenance.

## Run it

Environment setup is in `environment/README.md` (Python 3.12, uv, the authors' `uv.lock`, CPU only).

```
private/venv/bin/python -B -m unittest discover -s tests
python3 -B validate/validate_protocol.py results/protocol "$(mktemp -d)/validation.json"
cd website && npm ci && npm run build && npm run check && npm run preview
```

The full protocol run (`scripts/run_protocol.py`) took about 90 minutes on CPU. It refuses to overwrite `results/protocol/`. The clean rerun scripts are `scripts/rerun_two_cells.py` (run) and `scripts/rerun_protocol.py` (all 16 cells, not run).

## Evidence labels

- actual local execution: the 16 protocol runs and the baseline slice.
- separately implemented local validation: `validate/validate_protocol.py` passed 60 of 60 checks and rejected 6 of 6 planted corruptions.
- clean rerun, partial: 2 of 16 cells rerun in fresh directories, both inside the range of their 4 original replicates. The protocol's 16-cell rerun rule was not evaluated.
- unrun: the other 14 rerun cells, the RandomMLP prior, and a cohort large enough to resolve a gap of about 4% of RMSE.

## Limits

100 of the paper's 500 epochs, offline instead of online data, 4 replicate pairs per prior, Q-CNP only, Bernoulli prior only, unseeded upstream code, CPU on a shared machine. An inconclusive result at this scale does not show the mechanism is absent at the paper's scale.

## Licenses and credits

Our code is MIT (`LICENSE`). The authors' metadentify code (MIT) was used unmodified as the training pipeline. See `THIRD_PARTY_NOTICES.md` and `DATA_AND_LICENSES.md`.

Built by Harsh Kashyap.

An independent study of Computational Identifiability; not affiliated with or endorsed by its authors.

## Running the scripts from this repository

The scripts import one helper module, prt.integrity (file hashes and run receipts), which is included in vendor/prt/. Run them from the repository root with PYTHONPATH=vendor, for example `PYTHONPATH=vendor python3 -B scripts/<script>.py`. Where a command above sets PYTHONPATH=../../toolkit, use PYTHONPATH=vendor instead.
