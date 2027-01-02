"""Reference physics for three dimensionless, one-dimensional test problems."""
from dataclasses import dataclass
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent
BETA = 1.5  # h P L / (mass flow rate * cp)


@dataclass(frozen=True)
class Problem:
    key: str
    folder: str
    title: str
    x_label: str
    y_label: str
    offset: float
    scale: float
    unit: str

    def truth(self, x):
        x = np.asarray(x)
        if self.key == "heat":
            return 4 * x * (1 - x)
        if self.key == "pipe":
            return 1 - x**2
        return -np.expm1(-BETA * x)

    def residual(self, x, y, dy, ddy, factor=1.0):
        """Normalized signed operator; works for NumPy arrays or torch tensors.

        factor=1 is correct physics; otherwise deliberately change the
        source/pressure gradient/heat transfer coefficient.
        """
        if self.key == "heat":
            return ddy / 8 + factor
        if self.key == "pipe":
            return (x * ddy + dy) / 4 + factor * x
        return dy / BETA + factor * (y - 1)

    def boundary(self, left, right, dleft):
        """All competitors get the same known boundary conditions."""
        if self.key == "heat":
            return [left, right]
        if self.key == "pipe":
            return [dleft, right]
        return [left]


PROBLEMS = {
    "heat": Problem("heat", "01_Heat_Conduction",
                    "Internally heated slab", "x / L", "Temperature rise / 25 K",
                    300, 25, "K"),
    "pipe": Problem("pipe", "02_Laminar_Pipe_Flow",
                    "Laminar circular pipe", "r / R", "Velocity / 0.125 m/s",
                    0, 0.125, "m/s"),
    "heated": Problem("heated", "03_Heated_Pipe",
                      "Heated pipe: bulk temperature", "z / L",
                      "Temperature rise / 40 K", 300, 40, "K"),
}

MODES = {
    "data_only": (True, False, False),
    "physics_only": (False, True, False),
    "hybrid": (True, True, False),
    "hybrid_biased": (True, True, True),
}


def observations(problem, count, noise, seed):
    """Synthetic sensors, confined to central 60% to leave a spatial gap."""
    if count < 2 or noise < 0:
        raise ValueError("count >= 2; noise >= 0")
    x = np.linspace(.2, .8, count)
    y = problem.truth(x) + np.random.default_rng(seed).normal(0, noise, count)
    return x, y


def physical_rmse(problem, prediction, target):
    return float(problem.scale * np.sqrt(np.mean((prediction - target)**2)))
