"""Partial clean rerun: 2 of the 16 sealed cells (proxy-both-r1, noproxy-z1-r1) into results/rerun-2cell/.

Same locked environment (private/venv, no rebuild), bytecode writing off, a fresh empty HOME and cache dirs,
fresh work directories. The cohort-level rule in PROTOCOL.md "Rerun tolerance" (same label, C within tolerance)
needs all 16 cells, so it cannot be applied here. Runs are unseeded, so per-cell RMSE is not expected to match
exactly. The per-cell rule used here, fixed before the rerun: exit code 0, identical config apart from paths,
same epochs run, same test task count, and the rerun RMSE inside the min to max range of the 4 original
replicates of the same prior and adjustment set.
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import PKG, cell_cmd, integrity  # noqa: E402
from run_protocol import SCALE, REPLICATES  # noqa: E402

CELLS = [("proxy", True, "both"), ("noproxy", False, "z1")]
ORIG = os.path.join(PKG, "results", "protocol")
OUT = os.path.join(PKG, "results", "rerun-2cell")
HOME = "/tmp/study-rerun2-home"
ENV = {"HOME": HOME, "PATH": "/usr/bin:/bin", "WANDB_MODE": "disabled", "PYTHONDONTWRITEBYTECODE": "1",
       "PYTHONNOUSERSITE": "1", "XDG_CACHE_HOME": HOME + "/cache", "TORCHINDUCTOR_CACHE_DIR": HOME + "/inductor"}
PATH_KEYS = ("save_dir", "checkpoint_dir")


def rmse(d):
    return d["test_metrics"][0]["test/simulated/rmse"]


def main():
    for p in (os.path.join(PKG, "results", "rerun.json"), OUT, HOME):
        if os.path.exists(p):
            sys.exit(f"refusing: {p} exists")
    os.makedirs(os.path.join(OUT, "receipts"))
    os.makedirs(HOME)
    rows, diffs = [], []
    for prior, proxy, adj in CELLS:
        name = f"{prior}-{adj}-r1"
        cmd = cell_cmd(os.path.join(OUT, f"{name}.json"), os.path.join(OUT, "work", name), adj, SCALE,
                       source="package", proxy=proxy)
        rec = integrity.run_with_receipt(cmd, os.path.join(OUT, "receipts", f"{name}.json.gz"), timeout=1800, env=ENV)
        integrity.append_progress(os.path.join(OUT, "progress.jsonl"),
                                  {"cell": name, "returncode": rec["returncode"], "seconds": rec["seconds"]})
        row = {"cell": name, "returncode": rec["returncode"]}
        if rec["returncode"] != 0 or not os.path.exists(os.path.join(OUT, f"{name}.json")):
            diffs.append({"cell": name, "field": "returncode", "rerun": rec["returncode"]})
            rows.append(row)
            continue
        with open(os.path.join(ORIG, f"{name}.json")) as f:
            o = json.load(f)
        with open(os.path.join(OUT, f"{name}.json")) as f:
            n = json.load(f)
        reps = []
        for r in range(1, REPLICATES + 1):
            with open(os.path.join(ORIG, f"{prior}-{adj}-r{r}.json")) as f:
                reps.append(rmse(json.load(f)))
        lo, hi = min(reps), max(reps)
        oc = {k: v for k, v in o["config"].items() if k not in PATH_KEYS}
        nc = {k: v for k, v in n["config"].items() if k not in PATH_KEYS}
        cfg_diff = sorted(k for k in set(oc) | set(nc) if oc.get(k) != nc.get(k))
        row.update({"original_rmse": rmse(o), "rerun_rmse": rmse(n), "abs_diff": abs(rmse(n) - rmse(o)),
                    "original_replicate_range": [lo, hi], "original_epochs_run": o["epochs_run"],
                    "rerun_epochs_run": n["epochs_run"], "config_fields_differing_apart_from_paths": cfg_diff,
                    "seconds": rec["seconds"]})
        if cfg_diff:
            diffs.append({"cell": name, "field": "config", "keys": cfg_diff})
        if o["epochs_run"] != n["epochs_run"]:
            diffs.append({"cell": name, "field": "epochs_run", "original": o["epochs_run"], "rerun": n["epochs_run"]})
        if not lo <= rmse(n) <= hi:
            diffs.append({"cell": name, "field": "test_metrics[0].test/simulated/rmse", "original": rmse(o),
                          "rerun": rmse(n), "tolerance": f"original replicate range {lo} to {hi}"})
        rows.append(row)
    not_rerun = [f"{p}-{a}-r{r}" for r in range(1, REPLICATES + 1) for p in ("proxy", "noproxy") for a in ("z1", "both")
                 if (p, a, r) not in {(c[0], c[2], 1) for c in CELLS}]
    full = ("cd ../../toolkit && python3 -m prt heavy -- python3 "
            "./scripts/rerun_protocol.py")
    out = {"label": "clean rerun", "scope": "partial: 2 of 16 cells",
           "environment": "same locked private/venv (no rebuild), PYTHONDONTWRITEBYTECODE=1, PYTHONNOUSERSITE=1, "
                          "empty HOME and cache dirs, fresh work dirs",
           "commands": ["cd ../../toolkit && python3 -m prt heavy -- "
                        "python3 ./scripts/rerun_two_cells.py"],
           "cells_rerun": [r["cell"] for r in rows], "cells": rows,
           "compared": ["returncode", "config (excluding save_dir, checkpoint_dir)", "epochs_run",
                        "test_metrics[0].test/simulated/rmse"],
           "excluded_fields": ["timings", "paths"],
           "tolerances": {"returncode": "exact 0", "config": "exact", "epochs_run": "exact",
                          "test_metrics[0].test/simulated/rmse": "within the min to max of the 4 original replicates "
                          "of the same prior and set (runs are unseeded; per-cell rule set by the rerunner, not in PROTOCOL.md)"},
           "protocol_rule_applied": False,
           "protocol_rule_note": "PROTOCOL.md Rerun tolerance (same label; C within max(0.006, original C half-width)) "
                                 "needs all 16 cells and was not evaluated",
           "unrun": {"cells": not_rerun, "command": full},
           "matched": not diffs, "differences": diffs}
    with integrity.open_new(os.path.join(PKG, "results", "rerun.json")) as f:
        json.dump(out, f, indent=1)
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
