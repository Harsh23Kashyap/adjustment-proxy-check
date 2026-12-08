"""Bernoulli SCM prior for the Figure 2a DAG, with a switch that removes the U -> Z2 dependence.

proxy=True draws the same parameters as the upstream Bernoulli prior
(experiments/paper/adjustment.py in lbynum/metadentify@01ad905).
proxy=False ties p(Z2 | U=1, Z1) to p(Z2 | U=0, Z1), so Z2 carries no information about U.
"""
import networkx as nx
import numpy as np
from dowhy import gcm
from scipy import stats

from metadentify.mechanisms import build_synthetic_causal_model
from metadentify.mixture import CausalMixtureDistribution
from metadentify.queries import make_pate_query_fn

ADJUSTMENT_SETS = {
    "none": ["y", "t"],
    "z1": ["y", "t", "z_1"],
    "both": ["y", "t", "z_1", "z_2"],
}

CAUSAL_GRAPH = nx.DiGraph([("u", "z_2"), ("u", "y"), ("z_1", "z_2"), ("z_1", "t"), ("t", "y")])


def bernoulli_params(rng_uniform, proxy):
    p = {k: rng_uniform() for k in ("u", "z1", "z2_11", "z2_10", "z2_01", "z2_00", "t0", "t1", "y11", "y10", "y01", "y00")}
    if not proxy:
        p["z2_11"] = p["z2_01"]
        p["z2_10"] = p["z2_00"]
    return p


def z2_prob(p, u, z_1):
    return (p["z2_11"] * u * z_1 + p["z2_10"] * u * (1 - z_1)
            + p["z2_01"] * (1 - u) * z_1 + p["z2_00"] * (1 - u) * (1 - z_1))


def node_functions(proxy):
    p = bernoulli_params(lambda: np.random.uniform(0.0, 1.0), proxy)

    def z_2_function(x):
        return np.random.binomial(n=1, p=z2_prob(p, x[:, 0], x[:, 1])).astype(int)

    def t_function(x):
        z_1 = x[:, 0]
        return np.random.binomial(n=1, p=p["t1"] * z_1 + p["t0"] * (1 - z_1)).astype(int)

    def y_function(x):
        t, u = x[:, 0], x[:, 1]
        prob = p["y11"] * u * t + p["y10"] * u * (1 - t) + p["y01"] * (1 - u) * t + p["y00"] * (1 - u) * (1 - t)
        return np.random.binomial(n=1, p=prob).astype(int)

    zero = gcm.ScipyDistribution(stats.norm, loc=0, scale=0)
    return {
        "u": (None, gcm.ScipyDistribution(stats.bernoulli, p=p["u"])),
        "z_1": (None, gcm.ScipyDistribution(stats.bernoulli, p=p["z1"])),
        "z_2": (z_2_function, zero),
        "t": (t_function, zero),
        "y": (y_function, zero),
    }


def build_mixture(scm):
    mix = CausalMixtureDistribution(causal_model=scm)
    mix.add_observational(weight=1.0)
    return mix


def setup_dict(adjustment, proxy):
    name = f"bern_{'proxy' if proxy else 'noproxy'}_{adjustment}"
    return {
        "experiment_name": name,
        "observed_covariates": ADJUSTMENT_SETS[adjustment],
        "outcome_name": "y",
        "treatment_name": "t",
        "causal_model_prior_fn": lambda: build_synthetic_causal_model(
            causal_graph=CAUSAL_GRAPH, node_function_dict=node_functions(proxy)),
        "mixture_builder_fn": build_mixture,
        "queries": {"PATE": make_pate_query_fn(
            outcome="y", treatment_intervention={"t": lambda x: 1},
            control_intervention={"t": lambda x: 0}, num_mc_samples=1000)},
        "source_names": ["Observational"],
        "empirical_max_len": None,
        "data_generation_keys": [],
    }
