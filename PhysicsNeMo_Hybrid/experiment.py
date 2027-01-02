"""Run matched physics/data comparisons, with NumPy or PhysicsNeMo.

Example: python experiment.py --problem heat --backend physicsnemo
No torch import is required for the inexpensive polynomial baseline.
"""
import argparse
import csv
import json
from pathlib import Path
from time import perf_counter

import numpy as np
from numpy.polynomial.legendre import Legendre

from problems import MODES, PROBLEMS, ROOT, observations, physical_rmse


def features(x, degree, derivative=0):
    # Shifted Legendre features on [0,1]. Chain rule contributes 2**order.
    return np.column_stack([Legendre.basis(i).deriv(derivative)(2*x-1)
                            * 2**derivative for i in range(degree+1)])


def fit_polynomial(p, x, y, mode, args):
    use_data, use_physics, biased = MODES[mode]
    factor = args.bias_factor if biased else 1.0
    degree = args.degree
    # Evaluate the affine residual at y=0 and each unit basis.
    # Its constant part is subtracted to construct A c = -b.
    z = np.linspace(.005, .995, args.collocation)
    f, d, dd = (features(z, degree, k) for k in range(3))
    zero = np.zeros_like(z)
    b = p.residual(z, zero, zero, zero, factor)
    a = p.residual(z[:, None], f, d, dd, factor) - b[:, None]
    left = features(np.array([0.]), degree)[0]
    right = features(np.array([1.]), degree)[0]
    dleft = features(np.array([0.]), degree, 1)[0]
    bc = np.stack(p.boundary(left, right, dleft))
    blocks, targets = [], []

    def add(matrix, target, weight):
        if weight > 0:
            w = np.sqrt(weight / len(matrix))
            blocks.append(w * matrix)
            targets.append(w * target)

    if use_data:
        add(features(x, degree), y, 1.)
    if use_physics:
        add(a, -b, args.physics_weight)
    add(bc, np.zeros(len(bc)), args.bc_weight)
    # Tiny identical coefficient penalty stabilizes underdetermined cases.
    add(np.eye(degree+1), np.zeros(degree+1), 1e-6)
    coef = np.linalg.lstsq(np.vstack(blocks), np.concatenate(targets), rcond=None)[0]
    return lambda xx: tuple(features(xx, degree, k) @ coef for k in range(3)), None


def fit_neural(p, x, y, mode, args):
    import torch
    from torch import nn

    if args.backend == "physicsnemo":
        from physicsnemo.models.mlp.fully_connected import FullyConnected

    use_data, use_physics, biased = MODES[mode]
    factor = args.bias_factor if biased else 1.
    torch.manual_seed(args.seed)  # same initialization across modes
    torch.set_num_threads(args.threads)
    device = torch.device(args.device)
    if args.backend == "physicsnemo":
        model = FullyConnected(in_features=1, out_features=1,
                               layer_size=32, num_layers=3,
                               activation_fn="silu")
    else:
        model = nn.Sequential(nn.Linear(1, 32), nn.SiLU(),
                              nn.Linear(32, 32), nn.SiLU(),
                              nn.Linear(32, 32), nn.SiLU(), nn.Linear(32, 1))
    model = model.to(device=device, dtype=torch.float32)

    def tensor(v, grad=False):
        return torch.tensor(v, dtype=torch.float32, device=device).reshape(-1, 1).requires_grad_(grad)

    def derivatives(t, second=True):
        f = model(t)
        d = torch.autograd.grad(f, t, torch.ones_like(f), create_graph=True)[0]
        dd = torch.autograd.grad(d, t, torch.ones_like(d), create_graph=True)[0] if second else torch.zeros_like(d)
        return f, d, dd

    def mse(t):
        return t.square().mean()

    optimizer = torch.optim.Adam(model.parameters(), lr=args.lr)
    train_x, train_y = tensor(x), tensor(y)
    z = tensor(np.linspace(.005, .995, args.collocation), True)
    walls = tensor([0., 1.], True)
    history = []
    for step in range(args.epochs):
        optimizer.zero_grad(set_to_none=True)
        z.grad = None
        walls.grad = None
        f, d, _ = derivatives(walls, second=False)
        bc = mse(torch.stack(p.boundary(f[0], f[1], d[0])))
        loss = args.bc_weight * bc
        data_loss = mse(model(train_x) - train_y) if use_data else None
        if data_loss is not None:
            loss = loss + data_loss
        physics_loss = None
        if use_physics:
            f, d, dd = derivatives(z, second=(p.key != "heated"))
            physics_loss = mse(p.residual(z, f, d, dd, factor))
            loss = loss + args.physics_weight * physics_loss
        loss.backward()
        optimizer.step()
        if step % 100 == 0 or step == args.epochs-1:
            history.append([step+1, float(loss.detach()), float(bc.detach()),
                            None if data_loss is None else float(data_loss.detach()),
                            None if physics_loss is None else float(physics_loss.detach())])

    def evaluate(xx):
        # Evaluate physical derivatives at points not used for training.
        t = tensor(xx, True)
        f, d, dd = derivatives(t)
        return tuple(v.detach().cpu().numpy().ravel() for v in (f, d, dd))

    return evaluate, history


def run(p, args, out):
    out.mkdir(parents=True, exist_ok=True)
    x, y = observations(p, args.sensors, args.noise, args.seed)
    # Independent validation grid: midpoints, remove any coincident training points.
    grid = (np.arange(401) + .5) / 401
    train_grid = np.linspace(.005, .995, args.collocation)
    grid = grid[~np.isclose(grid[:, None], np.r_[x, train_grid][None, :], atol=1e-8, rtol=0).any(axis=1)]
    truth = p.truth(grid)
    metrics, predictions, histories = {}, {}, {}
    for mode in MODES:
        t0 = perf_counter()
        fit = fit_polynomial if args.backend == "numpy" else fit_neural
        predict, history = fit(p, x, y, mode, args)
        elapsed = perf_counter() - t0
        v, d, dd = predict(grid)
        wall, dwall, _ = predict(np.array([0., 1.]))
        true_r = p.residual(grid, v, d, dd)
        fitted_r = p.residual(grid, v, d, dd, args.bias_factor if mode == "hybrid_biased" else 1.)
        gap = (grid < .2) | (grid > .8)
        metrics[mode] = {
            "rmse_normalized": float(np.sqrt(np.mean((v-truth)**2))),
            "rmse_physical": physical_rmse(p, v, truth),
            "sensor_gap_rmse_normalized": float(np.sqrt(np.mean((v[gap]-truth[gap])**2))),
            "true_pde_rms": float(np.sqrt(np.mean(true_r**2))),
            "assumed_pde_rms": float(np.sqrt(np.mean(fitted_r**2))),
            "bc_rms": float(np.sqrt(np.mean(np.array(p.boundary(wall[0], wall[1], dwall[0]))**2))),
            "training_seconds": elapsed,
        }
        predictions[mode] = (v, true_r)
        if history is not None:
            histories[mode] = history

    with (out / "metrics.json").open("w") as stream:
        json.dump({"problem": p.key, "unit": p.unit, "backend": args.backend,
                   "configuration": {k: v for k, v in vars(args).items() if k != "output"},
                   "metrics": metrics}, stream, indent=2, allow_nan=False)
    with (out / "observations.csv").open("w") as stream:
        w = csv.writer(stream)
        w.writerow(["normalized_position", "noisy_normalized_measurement"])
        w.writerows(zip(x, y))
    with (out / "predictions.csv").open("w") as stream:
        w = csv.writer(stream)
        w.writerow(["normalized_position", "reference", *MODES,
                    *[m+"_true_residual" for m in MODES]])
        w.writerows(zip(grid, truth, *[predictions[m][0] for m in MODES],
                        *[predictions[m][1] for m in MODES]))
    if histories:
        with (out / "training_history.csv").open("w") as stream:
            w = csv.writer(stream)
            w.writerow(["mode", "epoch", "total_loss", "bc_mse", "data_mse", "physics_mse"])
            for mode, history in histories.items():
                w.writerows([[mode, *h] for h in history])

    plot(p, x, y, grid, truth, predictions, metrics, args.backend, out)
    print(f"\n{p.title}: {args.backend}")
    print(f"{'Method':20} {'RMSE ('+p.unit+')':>14} {'True PDE RMS':>15} {'Gap RMSE':>12}")
    for m, v in metrics.items():
        print(f"{m:20} {v['rmse_physical']:14.5g} {v['true_pde_rms']:15.5g} {v['sensor_gap_rmse_normalized']:12.5g}")
    print(f"Saved to {out}")
    return metrics


def plot(p, x, y, grid, truth, predictions, metrics, backend, out):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams.update({"font.size": 10, "svg.fonttype": "none", "svg.hashsalt": "hybrid"})
    colors = dict(zip(MODES, ["#ef8a18", "#5085b7", "#14836d", "#b34a63"]))
    labels = {"data_only": "Data + BC", "physics_only": "Physics + BC",
              "hybrid": "Hybrid", "hybrid_biased": "Hybrid, wrong physics"}
    fig, ax = plt.subplots(1, 2, figsize=(10.2, 3.9), layout="constrained")
    fig.suptitle(p.title + f" | {backend} | synthetic benchmark", fontsize=13, weight="bold")
    for a in ax:
        a.axvspan(0, .2, color="#e6ebf1", alpha=.7)
        a.axvspan(.8, 1, color="#e6ebf1", alpha=.7)
        a.grid(alpha=.18)
        a.set_xlabel(p.x_label)
        a.set_xlim(0, 1)
    ax[0].plot(grid, truth, "k--", label="Analytical truth", lw=2, zorder=6)
    ax[0].scatter(x, y, facecolor="white", edgecolor="black", marker="o", s=32,
                  zorder=7, label="Noisy sensors")
    for m, (v, r) in predictions.items():
        ax[0].plot(grid, v, color=colors[m], label=labels[m], lw=1.7)
        ax[1].plot(grid, r, color=colors[m],
                   label=f"{labels[m]} ({metrics[m]['true_pde_rms']:.3g})", lw=1.6)
    ax[0].set_ylabel(p.y_label)
    ax[0].set_title("Predicted field")
    ax[1].axhline(0, color="black", ls="--", lw=1)
    ax[1].set_title("Residual of correct physics (RMS in legend)")
    ax[1].set_ylabel("Normalized signed residual")
    ax[0].legend(fontsize=8, loc="best")
    ax[1].legend(fontsize=8, loc="best")
    fig.savefig(out / "comparison.svg", metadata={"Date": None})
    plt.close(fig)


def parser():
    a = argparse.ArgumentParser(description=__doc__)
    a.add_argument("--problem", choices=[*PROBLEMS, "all"], default="all")
    a.add_argument("--backend", choices=["numpy", "torch", "physicsnemo"], default="physicsnemo")
    a.add_argument("--sensors", type=int, default=5)
    a.add_argument("--noise", type=float, default=.04)
    a.add_argument("--seed", type=int, default=7)
    a.add_argument("--physics-weight", type=float, default=1.)
    a.add_argument("--bc-weight", type=float, default=10.)
    a.add_argument("--bias-factor", type=float, default=.65)
    a.add_argument("--collocation", type=int, default=64)
    a.add_argument("--degree", type=int, default=5)
    a.add_argument("--epochs", type=int, default=1500)
    a.add_argument("--lr", type=float, default=.003)
    a.add_argument("--threads", type=int, default=1)
    a.add_argument("--device", default="cpu")
    a.add_argument("--output", type=Path)
    return a


def main():
    a = parser()
    args = a.parse_args()
    if not (args.sensors >= 2 and args.noise >= 0 and args.physics_weight > 0
            and args.bc_weight > 0 and args.bias_factor > 0 and args.collocation >= 4
            and args.degree >= 2 and args.epochs >= 1 and args.lr > 0 and args.threads >= 1):
        a.error("Invalid settings: use positive weights and counts; noise may be zero.")
    for p in (PROBLEMS.values() if args.problem == "all" else [PROBLEMS[args.problem]]):
        out = args.output / p.key if args.output else ROOT / p.folder / "outputs" / args.backend
        run(p, args, out)


if __name__ == "__main__":
    main()
