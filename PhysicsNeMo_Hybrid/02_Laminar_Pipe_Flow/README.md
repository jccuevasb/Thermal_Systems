# 02 — Fully developed laminar pipe flow

## Engineering setup

Assume steady, axisymmetric, incompressible, Newtonian, fully developed flow
in a straight circular pipe with no slip. The pipe has radius $R=5$ mm,
length $L=1$ m, pressure drop $\Delta P=20$ Pa and viscosity
$\mu=10^{-3}$ Pa·s. With density $\rho=1000$ kg/m³,
the mean speed is 0.0625 m/s and $Re=625$ (laminar).
Assume the flow is developed in the test section; entrance effects are excluded.

```mermaid
flowchart LR
 A["Upstream pressure P1"] --> B["Fully developed test section: radius R"]
 B --> C["Downstream pressure P2"]
 B --> D["Radial velocity u(r): center maximum, wall zero"]
```

### Step 1 — Axial momentum balance

The radial velocity is zero, and the axial velocity $u$ is a function of radius only.
For a constant axial pressure gradient, Navier–Stokes reduces to

$$
\mu\left(\frac{d^2u}{dr^2}+\frac1r\frac{du}{dr}\right)
= -\frac{\Delta P}{L}.
$$

The wall and center conditions are $u(R)=0$ and $du/dr|_{0}=0$.
Integrating with these conditions gives the Hagen–Poiseuille solution

$$
u(r)=\frac{\Delta P}{4\mu L}(R^2-r^2),\quad
U_*=\frac{\Delta P R^2}{4\mu L}=0.125\ \mathrm{m/s}.
$$

### Step 2 — Normalize and remove division by zero

Let $s=r/R$ and $v=u/U_*$. Then $v=1-s^2$. Multiply the equation by
$s$ to eliminate explicit division by zero and normalize the residual:

$$
R_m=\frac{s\hat v''+\hat v'}4+s=0,
\quad\hat v'(0)=0,\quad\hat v(1)=0.
$$

The centerline equation is degenerate at $s=0$; enforce the separate
symmetry constraint. Multiplying by $s$ weakens the residual near the
axis; near-axis accuracy still needs independent checking.
The biased model uses 65% of the actual pressure gradient, holding the
reference velocity scale fixed.

### Step 3 — Run

```bash
python experiment.py --problem pipe --backend numpy
python experiment.py --problem pipe --backend physicsnemo
```

The default synthetic velocity sensors have noise standard deviation 0.005 m/s.
All models share the correct wall and symmetry conditions, even the data-only one.

### Step 4 — Inspect the baseline

![Velocity and normalized momentum residual](baseline/comparison.svg)

See [metrics](baseline/metrics.json), [observations](baseline/observations.csv),
and [predictions](baseline/predictions.csv). This plot is the NumPy baseline.

### Step 5 — Compare with the trained PhysicsNeMo network

![PhysicsNeMo model comparison](physicsnemo_results/comparison.svg)

[Neural metrics](physicsnemo_results/metrics.json) · [Training history](physicsnemo_results/training_history.csv) · [Predictions](physicsnemo_results/predictions.csv)

These results were produced with PhysicsNeMo 2.3.0, PyTorch 2.13.0 CPU,
seed 7, 1500 Adam epochs per model. They are actual model outputs.

### Study questions

1. Compare the near-wall and centerline errors. Does the hybrid recover
   the parabola without measurements exactly at the wall or center?
2. Calculate volumetric flow rate from predicted profiles using
   $Q=2\pi R^2 U_*\int_0^1 s\hat v(s)\,ds$. The exact value
   is $4.9087\times 10^{-6}$ m³/s (0.2945 L/min).
3. Change the pressure-gradient bias and examine both correct and assumed
   residuals. Why can the assumed residual become small but the flow prediction bad?
4. Why can't this PINN legitimately represent turbulent flow using the
   laminar momentum equation?

Extension: use a family of pressure gradients and viscosities, then hold
out complete operating conditions to test generalization.
