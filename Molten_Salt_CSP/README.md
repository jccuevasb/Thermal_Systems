# Molten-salt concentrating solar power (CSP)

**Goal:** Apply single-phase pipe hydraulics and two-phase water/steam concepts to a simplified solar tower with two-tank sensible thermal storage and a Rankine power block.

![Original two-circuit schematic](Figures/system_schematic.svg)

The salt absorbs solar heat and stores sensible energy. It remains liquid throughout normal modeled operation. It later transfers heat across a steam-generator wall to a separate water/steam circuit. This second circuit is liquid in the feed pump/preheater, liquid–vapor while boiling and condensing, and vapor at the simplified turbine inlet.

The process is a **generic educational interpretation** of the supplied illustration and the DOE power-tower example, not a reproduction of an identified facility.

## Study materials

- [Step-by-step engineering study guide](Reports/Study_Guide.md) — mass, energy and momentum conservation; worked example; phase kinematics; HEM, slip, Lockhart–Martinelli and model-selection discussion.
- [Model assumptions](ASSUMPTIONS.md) · [Equation registry](EQUATIONS.md) · [Source notes](REFERENCES.md) · [Progress and testing](PROGRESS.md).
- [Python model](Python/csp_model.py) · [Baseline numerical output](Reports/baseline_results.json) · [Tests](Tests/test_model.py) · [Figure generator](Python/make_figures.py).

## Baseline example: 1 MW thermal, 4 h storage

| Quantity | Result |
|---|---:|
| Salt charge/discharge flow (at 1 MW) | 2.424 kg/s |
| Usable transferred salt inventory | 34.91 t |
| Sensible heat storage | 4 MWh thermal |
| Example cold-salt line pressure loss | 14.34 kPa |
| Steam mass flow (total) | 0.3841 kg/s |
| Preheating and boiling lengths per tube | 5.484 m; 14.516 m |
| Tube static pressure drop (HEM) | 59.69 kPa |
| Simple Rankine net shaft power | 242.2 kW |
| Rankine thermal efficiency | 24.22% |

![Calculated temperature, enthalpy, quality and gradients](Figures/tube_profiles.svg)

**Run from the repository root** (Python 3; core model is standard-library only):
```sh
python Molten_Salt_CSP/Python/csp_model.py
python -m unittest discover -s Molten_Salt_CSP/Tests -v
# Optional plots: install numpy and matplotlib, then:
python Molten_Salt_CSP/Python/make_figures.py
```

The model intentionally omits tower detailed hydraulics, salt freezing/transients, HX sizing, flow instability/dryout, superheating/reheating and site-specific losses. The turbine-inlet saturated-steam case is pedagogical; its wet exhaust illustrates why real plants commonly use superheat/reheat. Pressure losses are diagnostic, not coupled into the Rankine state calculation. Nothing here constitutes a safe design or equipment specification.
