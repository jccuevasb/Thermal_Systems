# PhysicsNeMo: hybrid physics and data learning

Three small, controlled thermal-fluid experiments, ordered from a second-order
heat equation to a pipe momentum balance and a first-order bulk energy balance.
The purpose is **learning and validation**, not outperforming simple formulas.
All labels are synthetic (no experimental or CFD data yet).

| Project | Prediction | Physics constraint | Start |
|---|---|---|---|
| 01. [Heat conduction](01_Heat_Conduction/) | Temperature through a slab | Steady heat equation | `--problem heat` |
| 02. [Laminar pipe flow](02_Laminar_Pipe_Flow/) | Radial velocity | Axial Navier–Stokes balance | `--problem pipe` |
| 03. [Heated pipe](03_Heated_Pipe/) | Axial bulk temperature | Energy balance with convection | `--problem heated` |

## The controlled experiment

1. Compute an analytical solution. It is a reference, not an input to the model.
2. Generate five noisy sensor readings at normalized coordinates 0.2–0.8.
   Noise is Gaussian (standard deviation 4% of the field scale, seed 7 by default).
3. Independently sample 64 unlabeled collocation points.
4. Train four models with the same architecture or polynomial basis, boundary
   conditions, optimizer settings (where applicable), and sensor realization.
5. Validate on a separate dense grid, including the unsensed end regions.

```mermaid
flowchart LR
 A["Synthetic sensors: position, field"] --> D["Data MSE"]
 B["Unlabeled collocation points"] --> N["Predict field and differentiate"]
 N --> P["Equation residual MSE"]
 C["Known boundary conditions"] --> E["Boundary MSE"]
 D --> L["Weighted total loss"]
 P --> L
 E --> L
 L --> T["Fit model"]
 T --> V["Independent analytical validation"]
```

In each problem the coordinate and field are made dimensionless before training.
The objective is

$$
\mathcal L=w_d\,\mathrm{MSE}(\hat y-y_{obs})+
w_p\,\mathrm{MSE}(\mathcal R)+w_b\,\mathrm{MSE}(\mathcal B).
$$

| Mode | Sensor loss | PDE loss | Boundary loss |
|---|---|---|---|
| Data + BC | 1 | 0 | 10 |
| Physics + BC | 0 | 1 (correct) | 10 |
| Hybrid | 1 | 1 (correct) | 10 |
| Hybrid, wrong physics | 1 | 1 (biased) | 10 |

The data-only baseline still receives exact boundary conditions, so this isolates
the value of the differential equation instead of withholding known wall data.
The biased model is intentionally supplied a coefficient equal to 65% of truth.

## Install and run on Ubuntu or Linux

Start in the root of this folder. Python 3.12 is a reasonable starting point;
check the [official installation guide](https://docs.nvidia.com/physicsnemo/latest/)
for supported Python, PyTorch and CUDA versions. Use an isolated virtual
environment. The examples run on CPU or optionally on a compatible NVIDIA GPU.

```bash
cd ~/Projects/Thermal_Systems/PhysicsNeMo_Hybrid
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
# Tested CPU combination; avoids downloading GPU-specific PyTorch wheels.
python -m pip install torch==2.13.0 torchvision==0.28.0 --index-url https://download.pytorch.org/whl/cpu
python -m pip install -r requirements.txt
python experiment.py --backend physicsnemo --problem all
```

The main neural implementation imports NVIDIA's
`physicsnemo.models.mlp.fully_connected.FullyConnected` (a 3-hidden-layer,
32-unit SiLU MLP), uses PyTorch automatic differentiation for derivatives,
and trains with a transparent Adam loop. This is an explicit hybrid PINN,
not a pretrained CFD model. We deliberately leave the residual implementation
visible in `problems.py`, rather than hiding the equations inside an abstraction.
With a GPU and matching drivers, append `--device cuda`.
There is also a plain PyTorch equivalent (`--backend torch`), useful for
understanding which part belongs to PhysicsNeMo.

### A fast, dependency-light starting point

If you are not ready to install NVIDIA's stack, use the NumPy polynomial
least-squares model: **it illustrates the same weighted residual objective
but is not a neural network or PhysicsNeMo runtime**.

```bash
python -m pip install -r requirements-lite.txt
python experiment.py --backend numpy --problem all
python -m unittest discover -s Tests
```

Open each project's baseline plot in GitHub, or open newly generated
`outputs/<backend>/comparison.svg` locally in a browser.
Output also includes `metrics.json`, `observations.csv`, `predictions.csv`,
and (neural models) `training_history.csv`. All outputs are ignored by Git to
avoid accidentally committing local overwrites. Add `--output /tmp/run-name`
to keep multiple runs; the script creates one subfolder per problem under
that output directory. Run `python experiment.py --help` for all settings.

## Experiments to perform yourself

Use the same seed and backend for matched comparisons, and save results
in different folders. For a quick first pass substitute `numpy` for
`physicsnemo`.

```bash
# Sensor scarcity and measurement noise
python experiment.py --problem all --backend physicsnemo --sensors 3 --output runs/sparse
python experiment.py --problem all --backend physicsnemo --noise 0.12 --output runs/noisy

# Sensitivity to a misspecified physical model
python experiment.py --problem all --backend physicsnemo --physics-weight 0.1 --output runs/weak-physics
python experiment.py --problem all --backend physicsnemo --physics-weight 10 --output runs/strong-physics
python experiment.py --problem all --backend physicsnemo --bias-factor 0.9 --seed 12 --output runs/biased90
```

`runs/` is ignored by Git. Repeat several seeds (e.g. 7, 12, 42) before
drawing conclusions. Assess every model with reference field RMSE in
physical units, normalized RMSE, error in the unsensed end regions,
boundary error, true residual and assumed residual. A small assumed
residual is not evidence of physical validity when the equation is wrong.
Training time is a rough local measure, not a performance benchmark.

## Limitations and advantages

- Correct conservation laws can constrain solutions between sensors and suppress
  noisy fluctuations. With complete, correct physics and boundary conditions,
  the physics-only or analytical model may be better than the hybrid model!
- Incorrect closure laws, parameters or assumptions can drive predictions away
  from measurements. Increase or decrease the residual weight and observe this.
- Training is an optimization, not a proof of PDE convergence. Residual weights,
  sampling, precision, initialization and optimizer settings affect the solution.
- These are fixed-parameter 1D interpolants. They are NOT general-purpose
  surrogates for unseen geometries, Reynolds numbers or operating conditions.
  Learning this larger parameter space would require new simulations or data,
  validation cases held out by operating condition, and more comprehensive laws.
- No experimental validation or GPU speedup claims are made.

## Verified default neural-network results

Executed on CPU with Python 3.12, NVIDIA PhysicsNeMo 2.3.0 and PyTorch 2.13.0+cpu.
All four models were trained for 1500 Adam epochs in **each** project.
The five NumPy reference tests also passed. CPU time and small numeric variation
will depend on environment; no GPU benchmark or experimental validation was performed.

Physical held-out field RMSE (smaller is better, different units per row):

| Project (unit) | Data + BC | Physics + BC | Hybrid | Hybrid, wrong physics |
|---|---:|---:|---:|---:|
| 01 Heat Conduction (K) | 0.46203 | 0.072558 | 0.10999 | 3.3595 |
| 02 Laminar Pipe Flow (m/s) | 0.00089217 | 0.00082637 | 0.00080642 | 0.0059044 |
| 03 Heated Pipe (K) | 0.68582 | 0.0035261 | 0.13757 | 3.578 |

In this one fixed-seed run, hybrid reduces global RMSE compared with data + BC
in all three cases. Correct physics alone beats hybrid for the slab and heated
pipe. In the laminar pipe, hybrid only modestly improves global RMSE, and its
normalized error in the unsensed end regions (0.00783) is **worse** than
data + BC (0.00553). Wrong physics substantially increases error in all three
cases. These observations are not guaranteed to hold across seeds or settings.

Each project has a rendered comparison of the polynomial baseline and trained
network, JSON metrics, CSV predictions and the neural loss history.

## References

- [NVIDIA PhysicsNeMo overview](https://docs.nvidia.com/physicsnemo/latest/overview.html)
- [PhysicsNeMo PINN tutorials](https://docs.nvidia.com/physicsnemo/latest/user-guide/pinns-tutorials/index.html)
- [FullyConnected API](https://docs.nvidia.com/physicsnemo/latest/physicsnemo/api/models/fully_connected.html)
- [PhysicsNeMo GitHub](https://github.com/NVIDIA/physicsnemo)
- [PyTorch installation](https://pytorch.org/get-started/locally/)
- Raissi, Perdikaris and Karniadakis, *Physics-informed neural networks*,
  Journal of Computational Physics 378 (2019), 686–707.
  [DOI: 10.1016/j.jcp.2018.10.045](https://doi.org/10.1016/j.jcp.2018.10.045)
