"""Primary endpoint for the proxy-ablation protocol. Standard library only."""
import math
import statistics

T95 = {1: 12.706, 2: 4.303, 3: 3.182, 4: 2.776, 5: 2.571, 6: 2.447, 7: 2.365, 8: 2.306, 9: 2.262,
       10: 2.228, 11: 2.201, 12: 2.179, 13: 2.160, 14: 2.145, 15: 2.131, 19: 2.093, 29: 2.045}


def t95(df):
    if df in T95:
        return T95[df]
    return T95[max(k for k in T95 if k <= df)] if df > 1 else T95[1]


def mean_ci(values):
    k = len(values)
    m = statistics.fmean(values)
    if k < 2:
        return m, float("nan"), float("nan")
    half = t95(k - 1) * statistics.stdev(values) / math.sqrt(k)
    return m, m - half, m + half


def gaps(rmse_z1, rmse_both):
    """Per-replicate gap RMSE({Z1}) minus RMSE({Z1, Z2}); replicate i of each arm is paired by index."""
    return [a - b for a, b in zip(rmse_z1, rmse_both, strict=True)]


def verdict(cells, margin_fraction):
    """cells[prior][adjustment] is a list of test RMSEs, one per replicate."""
    out = {}
    for prior in ("proxy", "noproxy"):
        g = gaps(cells[prior]["z1"], cells[prior]["both"])
        m, lo, hi = mean_ci(g)
        margin = margin_fraction * statistics.fmean(cells[prior]["z1"])
        out[prior] = {"gaps": g, "mean": m, "ci95": [lo, hi], "margin": margin}
    contrast = [a - b for a, b in zip(out["proxy"]["gaps"], out["noproxy"]["gaps"], strict=True)]
    cm, clo, chi = mean_ci(contrast)
    out["contrast"] = {"values": contrast, "mean": cm, "ci95": [clo, chi]}
    p, n = out["proxy"], out["noproxy"]
    if not p["ci95"][0] > 0:
        label = "inconclusive: proxy gap not resolved from zero"
    elif -n["margin"] <= n["ci95"][0] and n["ci95"][1] <= n["margin"] and clo > 0:
        label = "mechanism supported"
    elif clo <= 0 <= chi and -p["margin"] <= clo and chi <= p["margin"]:
        label = "mechanism not supported"
    else:
        label = "inconclusive: no-proxy gap or contrast not resolved"
    out["label"] = label
    return out
