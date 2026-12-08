"""Clean rerun of the sealed cohort into results/rerun-1/, then a comparison written to results/rerun.json.

Same locked environment (private/venv), no new build. Bytecode writing off, a fresh empty HOME so no user caches,
fresh work directories so no task or checkpoint files are reused. Every cell (both priors, both sets, 4 replicates)
is re-run. Comparison follows PROTOCOL.md "Rerun tolerance": same label, and |C_rerun - C_original| at most
max(0.006, original C interval half-width). Single-cell RMSEs are not compared (runs are unseeded).
"""
import json
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import run_protocol  # noqa: E402
from common import CLEAN_ENV, PKG, integrity  # noqa: E402

OUT = os.path.join(PKG, "results", "rerun-1")
ENV = {**CLEAN_ENV, "HOME": "/tmp/study-rerun-home", "PYTHONDONTWRITEBYTECODE": "1", "PYTHONNOUSERSITE": "1",
       "XDG_CACHE_HOME": "/tmp/study-rerun-home/cache", "TORCHINDUCTOR_CACHE_DIR": "/tmp/study-rerun-home/inductor"}


def main():
    if os.path.exists(os.path.join(PKG, "results", "rerun.json")):
        sys.exit("refusing to overwrite results/rerun.json")
    if os.path.exists("/tmp/study-rerun-home"):
        sys.exit("/tmp/study-rerun-home exists; a clean rerun needs an empty HOME")
    run_protocol.CLEAN_ENV.clear()
    run_protocol.CLEAN_ENV.update(ENV)
    run_protocol.os.path.join = _redirect(run_protocol.os.path.join)
    try:
        run_protocol.main(PKG)
    finally:
        run_protocol.os.path.join = _ORIG_JOIN
    with open(os.path.join(PKG, "results", "protocol", "analysis.json")) as f:
        orig = json.load(f)["result"]
    with open(os.path.join(OUT, "analysis.json")) as f:
        new = json.load(f)["result"]
    lo, hi = orig["contrast"]["ci95"]
    tol = max(0.006, (hi - lo) / 2)
    dc = abs(new["contrast"]["mean"] - orig["contrast"]["mean"])
    diffs = []
    if new["label"] != orig["label"]:
        diffs.append({"field": "result.label", "original": orig["label"], "rerun": new["label"]})
    if dc > tol:
        diffs.append({"field": "result.contrast.mean", "original": orig["contrast"]["mean"],
                      "rerun": new["contrast"]["mean"], "abs_diff": dc, "tolerance": tol})
    val = subprocess.run([sys.executable, os.path.join(PKG, "validate", "validate_protocol.py"), OUT,
                          os.path.join(PKG, "results", "rerun-1-validation.json")], env={**os.environ, **ENV})
    rec = {"label": "clean rerun", "environment": "same locked private/venv (no rebuild), PYTHONDONTWRITEBYTECODE=1, "
           "empty HOME and cache dirs, fresh work dirs",
           "commands": ["cd ../../toolkit && python3 -m prt heavy -- "
                        "python3 ./scripts/rerun_protocol.py"],
           "compared": ["result.label", "result.contrast.mean"],
           "excluded_fields": ["cells (unseeded)", "timings", "per-cell RMSE"],
           "tolerances": {"result.label": "exact", "result.contrast.mean": tol},
           "rerun_validation_exit": val.returncode, "matched": not diffs, "differences": diffs}
    with integrity.open_new(os.path.join(PKG, "results", "rerun.json")) as f:
        json.dump(rec, f, indent=1)
    print(json.dumps(rec, indent=1))


_ORIG_JOIN = os.path.join


def _redirect(join):
    def wrapped(*parts):
        path = join(*parts)
        target = join(PKG, "results", "protocol")
        return OUT + path[len(target):] if path == target or path.startswith(target + os.sep) else path
    return wrapped


if __name__ == "__main__":
    main()
