"""Independent validator for results/protocol: recomputes the primary endpoint from raw cell outputs.

Uses only the cell JSON files, the gzip receipts, results/freeze.json and the rules in PROTOCOL.md.
Does not import any module from src/ or scripts/.

Usage: python3 validate/validate_protocol.py [run_dir] [out_json]
"""
import copy
import gzip
import hashlib
import json
import math
import os
import re
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PRIORS = ("proxy", "noproxy")
SETS = ("z1", "both")
K = 4
T_CRIT = 3.182  # PROTOCOL.md: 95% t on 3 degrees of freedom
MARGIN_FRACTION = 0.015  # PROTOCOL.md: 1.5% of the mean {Z1} RMSE
SPLITS = {"num_train_tasks": 2000, "num_val_tasks": 200, "num_test_tasks": 1000, "dataset_size": 1000}
TOL = 1e-9


def sha256(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def load_run(run_dir):
    cells, receipts, analysis = {}, {}, None
    for name in sorted(os.listdir(run_dir)):
        if re.fullmatch(r"(proxy|noproxy)-(z1|both)-r\d+\.json", name):
            with open(os.path.join(run_dir, name)) as f:
                cells[name[:-5]] = json.load(f)
    rdir = os.path.join(run_dir, "receipts")
    for name in sorted(os.listdir(rdir)):
        with gzip.open(os.path.join(rdir, name), "rt") as f:
            receipts[name[:-8]] = json.load(f)
    with open(os.path.join(run_dir, "analysis.json")) as f:
        analysis = json.load(f)
    return cells, receipts, analysis


def mean_ci(values):
    n = len(values)
    m = sum(values) / n
    sd = math.sqrt(sum((v - m) ** 2 for v in values) / (n - 1))
    h = T_CRIT * sd / math.sqrt(n)
    return m, [m - h, m + h]


def recompute(rmse):
    """rmse[prior][set] is a list of K values ordered by replicate index."""
    out = {}
    for p in PRIORS:
        gaps = [a - b for a, b in zip(rmse[p]["z1"], rmse[p]["both"])]
        m, ci = mean_ci(gaps)
        margin = MARGIN_FRACTION * sum(rmse[p]["z1"]) / len(rmse[p]["z1"])
        out[p] = {"gaps": gaps, "mean": m, "ci95": ci, "margin": margin, "positive_pairs": sum(g > 0 for g in gaps)}
    c = [a - b for a, b in zip(out["proxy"]["gaps"], out["noproxy"]["gaps"])]
    cm, cci = mean_ci(c)
    out["contrast"] = {"values": c, "mean": cm, "ci95": cci}
    proxy_above = out["proxy"]["ci95"][0] > 0
    nop = out["noproxy"]
    nop_equiv = -nop["margin"] <= nop["ci95"][0] and nop["ci95"][1] <= nop["margin"]
    c_above = cci[0] > 0
    if proxy_above and nop_equiv and c_above:
        cat = "supported"
    elif not proxy_above and out["proxy"]["ci95"][0] <= 0 <= out["proxy"]["ci95"][1]:
        cat = "inconclusive"
    else:
        cat = "not supported" if out["proxy"]["ci95"][1] < 0 or cci[1] < 0 else "inconclusive"
    out["category"] = cat
    return out


def close(a, b):
    return abs(a - b) <= TOL


def receipt_rmse(rec):
    found = re.findall(r"test/simulated/rmse\s*[│|]?\s*([0-9.]+)", rec.get("stdout", ""))
    return float(found[-1]) if found else None


def checks_for(cells, receipts, analysis):
    checks = []

    def add(name, ok, detail=""):
        checks.append({"name": name, "ok": bool(ok), "detail": detail})

    expected = {f"{p}-{s}-r{r}" for p in PRIORS for s in SETS for r in range(1, K + 1)}
    add("membership: 16 expected cells, no extras", set(cells) == expected,
        f"{len(set(cells) & expected)} of {len(expected)} present, extras {sorted(set(cells) - expected)}")
    add("membership: one receipt per cell", set(receipts) == expected, f"{len(set(receipts) & expected)} of 16 receipts")
    if set(cells) != expected:
        return checks, None

    rmse = {p: {s: [] for s in SETS} for p in PRIORS}
    for r in range(1, K + 1):
        for p in PRIORS:
            for s in SETS:
                name = f"{p}-{s}-r{r}"
                c = cells[name]
                cfg = c.get("config", {})
                ident = (c.get("proxy") is (p == "proxy") and c.get("adjustment") == s and c.get("prior") == "binary"
                         and cfg.get("experiment_name") == f"bern_{p}_{s}" and cfg.get("save_dir", "").endswith(f"/{name}/data"))
                add(f"identity {name}", ident, f"proxy={c.get('proxy')} adjustment={c.get('adjustment')} name={cfg.get('experiment_name')}")
                bad = {k: cfg.get(k) for k, v in SPLITS.items() if cfg.get(k) != v}
                add(f"splits {name}", not bad and cfg.get("max_epochs") == 100 and not cfg.get("online_data"), str(bad or "2000/200/1000, 1000 obs, 100 epochs, offline"))
                val = c["test_metrics"][0]["test/simulated/rmse"]
                rec = receipts.get(name, {})
                rr = receipt_rmse(rec)
                add(f"receipt {name}", rec.get("returncode") == 0 and rr is not None and abs(rr - val) < 1e-12,
                    f"returncode {rec.get('returncode')}, receipt rmse {rr}, cell rmse {val}")
                rmse[p][s].append(val)

    stored = analysis.get("cells", {})
    for p in PRIORS:
        for s in SETS:
            sv = stored.get(p, {}).get(s, [])
            add(f"analysis.cells {p}/{s} equals cell files in replicate order",
                len(sv) == K and all(close(a, b) for a, b in zip(sv, rmse[p][s])), f"stored {sv}")
    rc = recompute(rmse)
    res = analysis.get("result", {})
    for p in PRIORS:
        sp = res.get(p, {})
        ok = (all(close(a, b) for a, b in zip(sp.get("gaps", []), rc[p]["gaps"])) and len(sp.get("gaps", [])) == K
              and close(sp.get("mean", 1e9), rc[p]["mean"]) and all(close(a, b) for a, b in zip(sp.get("ci95", []), rc[p]["ci95"]))
              and close(sp.get("margin", 1e9), rc[p]["margin"]))
        add(f"{p} gap mean, CI and margin recomputed", ok, f"mean {rc[p]['mean']:.6f}, ci {rc[p]['ci95'][0]:.6f} to {rc[p]['ci95'][1]:.6f}, {rc[p]['positive_pairs']} of {K} positive")
    sc = res.get("contrast", {})
    add("contrast C recomputed", close(sc.get("mean", 1e9), rc["contrast"]["mean"])
        and all(close(a, b) for a, b in zip(sc.get("ci95", []), rc["contrast"]["ci95"])),
        f"C {rc['contrast']['mean']:.6f}, ci {rc['contrast']['ci95'][0]:.6f} to {rc['contrast']['ci95'][1]:.6f}")
    label = str(res.get("label", ""))
    add("label category matches PROTOCOL.md rule", label.startswith(rc["category"]), f"stored '{label}', recomputed category '{rc['category']}'")
    add("replicate counts", analysis.get("replicates") == K and all(len(rmse[p][s]) == K for p in PRIORS for s in SETS), "4 per cell")
    return checks, rc


def passed(checks):
    return all(c["ok"] for c in checks)


def corruption_tests(cells, receipts, analysis):
    tests = []

    def run(name, cc, rr, aa):
        ch, _ = checks_for(cc, rr, aa)
        tests.append({"name": name, "rejected": not passed(ch)})

    a = copy.deepcopy(analysis)
    a["cells"]["proxy"]["z1"][0], a["cells"]["proxy"]["z1"][1] = a["cells"]["proxy"]["z1"][1], a["cells"]["proxy"]["z1"][0]
    run("reorder: swap replicates 1 and 2 of proxy {Z1} in analysis.json", cells, receipts, a)
    c = copy.deepcopy(cells)
    c["proxy-both-r3"]["test_metrics"][0]["test/simulated/rmse"] -= 0.01
    run("score change: proxy {Z1, Z2} r3 RMSE lowered by 0.01 in the cell file", c, receipts, analysis)
    a = copy.deepcopy(analysis)
    a["result"]["contrast"]["mean"] += 0.001
    run("score change: contrast mean raised by 0.001 in analysis.json", cells, receipts, a)
    c = copy.deepcopy(cells)
    c.pop("noproxy-z1-r4")
    run("membership: drop noproxy {Z1} r4", c, receipts, analysis)
    c = copy.deepcopy(cells)
    c["noproxy-z1-r4"], c["proxy-z1-r4"] = c["proxy-z1-r4"], c["noproxy-z1-r4"]
    run("membership: swap proxy and noproxy {Z1} r4 files", c, receipts, analysis)
    a = copy.deepcopy(analysis)
    a["result"]["label"] = "supported: proxy gap above zero"
    run("label flip: inconclusive to supported", cells, receipts, a)
    return tests


def main():
    run_dir = sys.argv[1] if len(sys.argv) > 1 else os.path.join(PKG, "results", "protocol")
    out = sys.argv[2] if len(sys.argv) > 2 else os.path.join(PKG, "results", "protocol-validation.json")
    cells, receipts, analysis = load_run(run_dir)
    checks, rc = checks_for(cells, receipts, analysis)
    with open(os.path.join(PKG, "results", "freeze.json")) as f:
        seal = json.load(f)["files"]
    bad = [p for p, h in seal.items() if sha256(os.path.join(PKG, p)) != h]
    checks.append({"name": "seal hashes unchanged", "ok": not bad, "detail": f"{len(seal) - len(bad)} of {len(seal)} sealed files match"})
    inputs = {os.path.relpath(os.path.join(run_dir, n), PKG): sha256(os.path.join(run_dir, n))
              for n in sorted(os.listdir(run_dir)) if n.endswith(".json")}
    inputs.update({os.path.relpath(os.path.join(run_dir, "receipts", n), PKG): sha256(os.path.join(run_dir, "receipts", n))
                   for n in sorted(os.listdir(os.path.join(run_dir, "receipts")))})
    tests = corruption_tests(cells, receipts, analysis)
    record = {"validator": "validate/validate_protocol.py", "inputs": inputs,
              "passed": passed(checks) and all(t["rejected"] for t in tests), "checks": checks,
              "corruption_tests": tests,
              "recomputed": {"primary_endpoint": rc["contrast"]["mean"] if rc else None,
                             "contrast_ci95": rc["contrast"]["ci95"] if rc else None,
                             "proxy_gap_mean": rc["proxy"]["mean"] if rc else None,
                             "noproxy_gap_mean": rc["noproxy"]["mean"] if rc else None,
                             "positive_pairs": {p: rc[p]["positive_pairs"] for p in PRIORS} if rc else None,
                             "category": rc["category"] if rc else None}}
    with open(out, "x") as f:
        json.dump(record, f, indent=1)
    print(f"passed={record['passed']} checks_ok={sum(c['ok'] for c in checks)}/{len(checks)} "
          f"corruptions_rejected={sum(t['rejected'] for t in tests)}/{len(tests)} C={record['recomputed']['primary_endpoint']}")


if __name__ == "__main__":
    main()
