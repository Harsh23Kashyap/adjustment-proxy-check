"""Development-slice baseline: upstream Bernoulli prior, three adjustment sets, one run each."""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import CLEAN_ENV, PKG, cell_cmd, integrity  # noqa: E402

SCALE = {"num_train_tasks": 2000, "num_val_tasks": 200, "num_test_tasks": 500, "max_epochs": 20,
         "num_query_points": 30, "embed_dim": 128, "num_layers": 2, "num_tau_samples": 32,
         "dataset_size": 1000, "num_datagen_workers": 6, "patience": 30}


def main():
    out = os.path.join(PKG, "results", "baseline")
    if os.path.exists(out):
        sys.exit(f"refusing to overwrite {out}")
    os.makedirs(os.path.join(out, "receipts"))
    os.makedirs(os.path.join(CLEAN_ENV["HOME"]), exist_ok=True)
    for adjustment in ("none", "z1", "both"):
        cell_json = os.path.join(out, f"{adjustment}.json")
        cmd = cell_cmd(cell_json, os.path.join(out, "work", adjustment), adjustment, SCALE)
        receipt = integrity.run_with_receipt(cmd, os.path.join(out, "receipts", f"{adjustment}.json.gz"),
                                             timeout=1800, env=CLEAN_ENV)
        integrity.append_progress(os.path.join(out, "progress.jsonl"),
                                  {"adjustment": adjustment, "returncode": receipt["returncode"],
                                   "seconds": receipt["seconds"]})
    rows = {}
    for adjustment in ("none", "z1", "both"):
        path = os.path.join(out, f"{adjustment}.json")
        if os.path.exists(path):
            rows[adjustment] = json.load(open(path))["test_metrics"][0]["test/simulated/rmse"]
    with integrity.open_new(os.path.join(out, "summary.json")) as f:
        json.dump({"scale": SCALE, "test_rmse": rows}, f, indent=1)


if __name__ == "__main__":
    main()
