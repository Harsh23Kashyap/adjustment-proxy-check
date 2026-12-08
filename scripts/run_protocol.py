"""Sealed proxy-ablation run: 2 priors x 2 adjustment sets x REPLICATES runs, then the primary analysis."""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import analysis  # noqa: E402
from common import CLEAN_ENV, PKG, cell_cmd, integrity  # noqa: E402

REPLICATES = 4
MARGIN_FRACTION = 0.015
SCALE = {"num_train_tasks": 2000, "num_val_tasks": 200, "num_test_tasks": 1000, "max_epochs": 100,
         "num_query_points": 30, "embed_dim": 128, "num_layers": 2, "num_tau_samples": 32,
         "dataset_size": 1000, "num_datagen_workers": 6, "patience": 30}
PRIORS = {"proxy": True, "noproxy": False}
ADJUSTMENTS = ("z1", "both")


def preflight(pkg, out):
    if not os.path.exists(os.path.join(pkg, "results", "freeze.json")):
        return "no seal at results/freeze.json"
    changed = integrity.check_seal(pkg)
    if changed:
        return "seal check failed: " + "; ".join(changed)
    if os.path.exists(out):
        return f"refusing to overwrite {out}"
    return None


def main(pkg=PKG):
    out = os.path.join(pkg, "results", "protocol")
    problem = preflight(pkg, out)
    if problem:
        sys.exit(problem)
    os.makedirs(os.path.join(out, "receipts"))
    os.makedirs(CLEAN_ENV["HOME"], exist_ok=True)
    for rep in range(1, REPLICATES + 1):
        for prior, proxy in PRIORS.items():
            for adjustment in ADJUSTMENTS:
                name = f"{prior}-{adjustment}-r{rep}"
                cmd = cell_cmd(os.path.join(out, f"{name}.json"), os.path.join(out, "work", name), adjustment,
                               SCALE, source="package", proxy=proxy)
                receipt = integrity.run_with_receipt(cmd, os.path.join(out, "receipts", f"{name}.json.gz"),
                                                     timeout=1800, env=CLEAN_ENV)
                integrity.append_progress(os.path.join(out, "progress.jsonl"),
                                          {"cell": name, "returncode": receipt["returncode"],
                                           "seconds": receipt["seconds"]})
    cells = {p: {a: [] for a in ADJUSTMENTS} for p in PRIORS}
    for rep in range(1, REPLICATES + 1):
        for prior in PRIORS:
            for adjustment in ADJUSTMENTS:
                with open(os.path.join(out, f"{prior}-{adjustment}-r{rep}.json")) as f:
                    cells[prior][adjustment].append(json.load(f)["test_metrics"][0]["test/simulated/rmse"])
    result = analysis.verdict(cells, MARGIN_FRACTION)
    with integrity.open_new(os.path.join(out, "analysis.json")) as f:
        json.dump({"replicates": REPLICATES, "scale": SCALE, "cells": cells, "result": result}, f, indent=1)


if __name__ == "__main__":
    main()
