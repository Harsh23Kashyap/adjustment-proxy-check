"""Write public/data.json from validated results only. Fails if a validation did not pass or its input hash changed."""
import hashlib
import json
import os

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(os.path.dirname(__file__), "..", "public", "data.json")
PRIORS = ("proxy", "noproxy")
SETS = ("z1", "both")


def sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def load(rel):
    return json.load(open(os.path.join(PKG, rel)))


def fmt(x):
    return f"{x:.4f}"


def build():
    validations = [f for f in os.listdir(os.path.join(PKG, "results")) if f.endswith("-validation.json")]
    assert validations, "no validation results"
    inputs = {}
    for name in validations:
        rec = load(os.path.join("results", name))
        assert rec["passed"] is True, f"{name} did not pass"
        for rel, digest in rec["inputs"].items():
            assert sha256(os.path.join(PKG, rel)) == digest, f"{rel} changed after {name}"
        inputs.update(rec["inputs"])
    claims = {c["id"]: c for c in load("claims.json")["claims"]}
    analysis = load("results/protocol/analysis.json")
    rerun = load("results/rerun.json")
    res = analysis["result"]

    # Every displayed figure is the claim's own display string; the analysis value is checked against it here.
    c13 = claims["C13"]["display_values"]
    c14 = claims["C14"]["display_values"]
    priors = {}
    for pi, prior in enumerate(PRIORS):
        runs = {}
        for si, s in enumerate(SETS):
            vals = c13[(pi * 2 + si) * 4:(pi * 2 + si) * 4 + 4]
            assert vals == [fmt(x) for x in analysis["cells"][prior][s]], f"C13 differs from analysis for {prior} {s}"
            runs[s] = vals
        gaps = c14[pi * 4:pi * 4 + 4]
        assert gaps == [fmt(x) for x in res[prior]["gaps"]], f"C14 differs from analysis for {prior}"
        claim = claims["C2" if prior == "proxy" else "C3"]["display_values"]
        assert claim[0] == fmt(res[prior]["mean"]) and claim[2] == fmt(res[prior]["ci95"][0]) and claim[3] == fmt(res[prior]["ci95"][1])
        positive = sum(1 for g in res[prior]["gaps"] if g > 0)
        assert claim[5] == str(positive)
        pairs = []
        for r in range(4):
            pairs.append({
                "pair": r + 1,
                "z1": {"run": f"{prior}-z1-r{r + 1}", "rmse": runs["z1"][r],
                       "receipt_sha256": inputs[f"results/protocol/receipts/{prior}-z1-r{r + 1}.json.gz"]},
                "both": {"run": f"{prior}-both-r{r + 1}", "rmse": runs["both"][r],
                         "receipt_sha256": inputs[f"results/protocol/receipts/{prior}-both-r{r + 1}.json.gz"]},
                "gap": gaps[r],
            })
        priors[prior] = {"mean": claim[0], "ci95": [claim[2], claim[3]], "positive": claim[5], "pairs": pairs,
                         "claim_ids": ["C2" if prior == "proxy" else "C3", "C13", "C14"]}
    c4 = claims["C4"]["display_values"]
    assert c4[0] == fmt(res["contrast"]["mean"])
    assert analysis["result"]["label"].startswith("inconclusive")
    c9 = claims["C9"]["display_values"]
    by_cell = {c["cell"]: c for c in rerun["cells"]}
    assert fmt(by_cell["proxy-both-r1"]["rerun_rmse"]) == c9[2] and fmt(by_cell["noproxy-z1-r1"]["rerun_rmse"]) == c9[4]
    rerun_cells = [
        {"run": "proxy-both-r1", "first": c9[3], "rerun": c9[2]},
        {"run": "noproxy-z1-r1", "first": c9[5], "rerun": c9[4]},
    ]
    data = {
        "schema": 1,
        "package_version": "1.0.0",
        "claims": [{k: c[k] for k in ("id", "text", "display_values")} for c in claims.values()],
        "label": analysis["result"]["label"],
        "paper": {"gap": claims["C7"]["display_values"][0], "z1": claims["C7"]["display_values"][1],
                  "both": claims["C7"]["display_values"][2]},
        "priors": priors,
        "contrast": {"mean": c4[0], "ci95": [c4[2], c4[3]]},
        "rerun": {"cells": rerun_cells, "matched": rerun["matched"], "scope": rerun["scope"]},
        "analysis_sha256": inputs["results/protocol/analysis.json"],
    }
    body = json.dumps(data, sort_keys=True)
    data["data_sha256"] = hashlib.sha256(body.encode()).hexdigest()
    return data


def main():
    data = build()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(data, f, indent=1)
    print("wrote", os.path.relpath(OUT, PKG))


if __name__ == "__main__":
    main()
