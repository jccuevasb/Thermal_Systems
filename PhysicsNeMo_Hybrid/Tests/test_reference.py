"""Run with python -m unittest discover -s Tests."""
import unittest
from types import SimpleNamespace
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import numpy as np

from problems import BETA, MODES, PROBLEMS, observations
from experiment import fit_polynomial, features


class ReferenceTests(unittest.TestCase):
    def test_exact_residuals(self):
        x = np.linspace(.01, .99, 100)
        deriv = {
            "heat": (4-8*x, -8*np.ones_like(x)),
            "pipe": (-2*x, -2*np.ones_like(x)),
            "heated": (BETA*np.exp(-BETA*x), -BETA**2*np.exp(-BETA*x)),
        }
        for k, p in PROBLEMS.items():
            d, dd = deriv[k]
            np.testing.assert_allclose(p.residual(x, p.truth(x), d, dd), 0, atol=1e-12)

    def test_boundaries(self):
        for k, p in PROBLEMS.items():
            dleft = {"heat": 4, "pipe": 0, "heated": BETA}[k]
            np.testing.assert_allclose(p.boundary(p.truth(0), p.truth(1), dleft), 0, atol=1e-12)

    def test_legendre_derivatives(self):
        x = np.array([.2, .4, .8])
        np.testing.assert_allclose(features(x, 2, 1)[:, 2], 12*x-6)
        np.testing.assert_allclose(features(x, 2, 2)[:, 2], 12)

    def test_observation_seed(self):
        p = PROBLEMS["heat"]
        _, a = observations(p, 5, .04, 7)
        _, b = observations(p, 5, .04, 7)
        np.testing.assert_equal(a, b)

    def test_fixed_seed_baseline(self):
        args = SimpleNamespace(degree=5, collocation=64, physics_weight=1.,
                               bc_weight=10., bias_factor=.65)
        grid = np.linspace(0, 1, 401)
        for p in PROBLEMS.values():
            x, y = observations(p, 5, .04, 7)
            errors = {}
            for mode in MODES:
                fit, _ = fit_polynomial(p, x, y, mode, args)
                predicted = fit(grid)[0]
                self.assertTrue(np.isfinite(predicted).all())
                errors[mode] = np.sqrt(np.mean((predicted - p.truth(grid))**2))
            self.assertLess(errors["physics_only"], .001)
            # Regression checks for this exact configuration, not universal claims.
            self.assertLess(errors["hybrid"], errors["data_only"])
            self.assertGreater(errors["hybrid_biased"], errors["hybrid"])


if __name__ == "__main__":
    unittest.main()
