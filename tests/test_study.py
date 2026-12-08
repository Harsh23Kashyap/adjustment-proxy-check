"""Run with the package venv: private/venv/bin/python -m unittest discover -s tests"""
import os
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "scripts"))
sys.path.insert(0, os.path.join(HERE, "..", "src"))

import analysis  # noqa: E402
import run_protocol  # noqa: E402


class PriorTests(unittest.TestCase):
    def test_noproxy_ties_z2_to_u(self):
        import prior
        values = iter([0.1 * i for i in range(1, 13)])
        p = prior.bernoulli_params(lambda: next(values), proxy=False)
        for z_1 in (0, 1):
            self.assertEqual(prior.z2_prob(p, 1, z_1), prior.z2_prob(p, 0, z_1))

    def test_proxy_keeps_u_dependence(self):
        import prior
        values = iter([0.1 * i for i in range(1, 13)])
        p = prior.bernoulli_params(lambda: next(values), proxy=True)
        self.assertNotEqual(prior.z2_prob(p, 1, 1), prior.z2_prob(p, 0, 1))

    def test_adjustment_sets_match_table_1(self):
        import prior
        self.assertEqual(prior.ADJUSTMENT_SETS["z1"], ["y", "t", "z_1"])
        self.assertEqual(prior.ADJUSTMENT_SETS["both"], ["y", "t", "z_1", "z_2"])


class AnalysisTests(unittest.TestCase):
    def test_supported(self):
        cells = {"proxy": {"z1": [0.050, 0.051, 0.049, 0.050], "both": [0.045, 0.046, 0.044, 0.045]},
                 "noproxy": {"z1": [0.050, 0.051, 0.049, 0.050], "both": [0.0501, 0.0509, 0.0491, 0.0500]}}
        self.assertEqual(analysis.verdict(cells, 0.015)["label"], "mechanism supported")

    def test_not_resolved(self):
        cells = {"proxy": {"z1": [0.050, 0.040, 0.060], "both": [0.049, 0.061, 0.041]},
                 "noproxy": {"z1": [0.05, 0.05, 0.05], "both": [0.05, 0.05, 0.05]}}
        self.assertTrue(analysis.verdict(cells, 0.015)["label"].startswith("inconclusive"))


class RunnerGuardTests(unittest.TestCase):
    def test_refuses_without_seal(self):
        with tempfile.TemporaryDirectory() as pkg:
            self.assertIn("no seal", run_protocol.preflight(pkg, os.path.join(pkg, "results", "protocol")))

    def test_refuses_overwrite(self):
        with tempfile.TemporaryDirectory() as pkg:
            os.makedirs(os.path.join(pkg, "results", "protocol"))
            with open(os.path.join(pkg, "results", "freeze.json"), "w") as f:
                f.write('{"files": {}}')
            self.assertIn("refusing to overwrite", run_protocol.preflight(pkg, os.path.join(pkg, "results", "protocol")))


if __name__ == "__main__":
    unittest.main()
