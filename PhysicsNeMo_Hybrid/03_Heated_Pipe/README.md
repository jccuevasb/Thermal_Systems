# 03 — Single-phase heated pipe bulk temperature

## Engineering setup

Water flows at fixed mass flow rate through a 2 m long round pipe of diameter
$D=10$ mm. The wall is held at $T_w=340$ K, inlet bulk temperature
$T_{in}=300$ K, $\dot m=0.01$ kg/s, and constant
$c_p=4180$ J/(kg K). Prescribe a constant convection coefficient
$h=1.5\dot m c_p/(\pi D L)\approx 997.9$ W/(m² K).
This is a chosen educational coefficient, not a validated correlation.

Assume steady single-phase flow, uniform wall temperature, constant
properties and heat transfer coefficient, no external losses (other than
the prescribed wall-to-fluid exchange), negligible axial conduction and no
phase change. Temperature is the cross-sectional bulk temperature, not the
radial temperature field or wall temperature.

```mermaid
flowchart LR
 A["Inlet: 300 K"] --> B["Pipe: wall at 340 K, h prescribed"]
 B --> C["Outlet: bulk temperature approaches wall"]
 W["Heat supplied by wall"] --> B
```

### Step 1 — Differential energy balance

For a slice of length $dz$, the heat supplied through area $\pi D dz$
raises the fluid enthalpy:

$$
\dot m c_p\frac{dT_b}{dz}=h\pi D(T_w-T_b).
$$

Integrate the first-order ODE from $T_b(0)=T_{in}$:

$$
T_b(z)=T_w-(T_w-T_{in})\exp\left(-\frac{h\pi Dz}{\dot m c_p}\right).
$$

Define $s=z/L$, $\theta=(T_b-T_{in})/(T_w-T_{in})$ and
$\beta=h\pi DL/(\dot m c_p)=1.5$.
Thus $\theta=1-e^{-\beta s}$ and the outlet temperature is 331.075 K.
The reference heat duty is $\dot m c_p[T_b(L)-T_{in}]\approx1299$ W.

### Step 2 — Normalize and impose physics

$$
R_E=\frac{\hat\theta'}{\beta}+\hat\theta-1=0,
\qquad \hat\theta(0)=0.
$$

No outlet temperature is imposed. Only the inlet is known.
The hybrid wrong-physics case uses a heat transfer coefficient 65% of
the reference, without changing sensors or normalization.

### Step 3 — Run

```bash
python experiment.py --problem heated --backend numpy
python experiment.py --problem heated --backend physicsnemo
```

Default synthetic temperature noise: 1.6 K standard deviation.

### Step 4 — Inspect the baseline

![Bulk temperature predictions and energy residual](baseline/comparison.svg)

See [metrics](baseline/metrics.json), [observations](baseline/observations.csv),
and [predictions](baseline/predictions.csv). This is the NumPy baseline.

### Step 5 — Compare with the trained PhysicsNeMo network

![PhysicsNeMo model comparison](physicsnemo_results/comparison.svg)

[Neural metrics](physicsnemo_results/metrics.json) · [Training history](physicsnemo_results/training_history.csv) · [Predictions](physicsnemo_results/predictions.csv)

These results were produced with PhysicsNeMo 2.3.0, PyTorch 2.13.0 CPU,
seed 7, 1500 Adam epochs per model. They are actual model outputs.

### Study questions

1. Compare each model's inferred outlet temperature and heat duty.
2. Reduce sensor count to 3. Does physics help estimate the outlet
   when there are no nearby observations?
3. Vary the PDE weight with biased $h$. Is stronger physics always better?
4. Which measured quantities are needed to calibrate an unknown $h$?
5. Could a constant-$h$ model remain valid through a boiling transition?

Extension: infer $h$ as a trainable positive parameter using temperatures and
known flow rate, and compare with a validated heat-transfer correlation.
Eventually connect the energy equation to pressure drop and phase change;
latent heat, void fraction and closure laws would be new requirements.
