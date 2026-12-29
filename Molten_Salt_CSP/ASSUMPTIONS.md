# Assumptions

All assumptions are proposed educational simplifications, not plant data or validated design criteria.

| ID | Assumption | Consequence |
|---|---|---|
| CSP-A01 | Direct two-tank solar-salt system, separate water circuit, isolated heat exchange | No mixing of salt and water; normal-operation liquid salt only. Generic interpretation, not facility identification. |
| CSP-A02 | 290/565 °C tank temperatures (DOE example), constant salt cp = 1500 J/(kg K) | Sensible energy only; no tank losses, heel, thermal stratification or freezing. Salt properties vary with T; usable inventory differs from total installed inventory. |
| CSP-A03 | 1 MW transferred thermal duty for 4 h | Chosen illustration; no real solar resource or dispatch data. |
| CSP-A04 | Cold line at 300 °C representative density 1899 kg/m³ and viscosity .00326 Pa s; D=.05 m, L=50 m, K=8, roughness=45 μm, equal reservoir levels and surface pressures | Example hydraulic duty for one liquid pipe path only; not total plant pumping. Haaland for turbulent flow, 64/Re laminar, transition rejected. |
| CSP-A05 | 2 MPa boiler, 10 kPa condenser (absolute), saturated liquid condenser outlet, saturated vapor boiler outlet, pump η=.75, turbine η=.8 | Simple Rankine; ignore real pressure losses in cycle balance, generator loss, superheat/reheat and cooling auxiliaries. Saturated inlet leads to wet exhaust, not an equipment recommendation. |
| CSP-A06 | Eight identical parallel water-side tubes, 25 mm ID, 20 m vertical upward length with uniform heating, equal distribution | Each receives one eighth total mass/duty; pressure loss of one branch, not eight in series. No manifolds, fouling, actual HX area/UA/CHF information. |
| CSP-A07 | 1-D steady constant-area flow, equilibrium boiling at representative 2 MPa, ignore heat kinetic/potential changes | h linear, x linear only in boiling zone. No subcooled boiling, pressure-coupled property variation, dryout or choke model. From Two_Phase_Flow AS-001,003,006,008–011. |
| CSP-A08 | Preheat liquid representative 920 kg/m³, Darcy f=.03; boiling f=.02, fixed representative value | Isolate effects of quality/weight; chosen not fitted to data. Inlet density approximated by condenser saturated liquid density. |
| CSP-A09 | HEM with S=1; slip S=2 variant for holdup and momentum sensitivity with unchanged HEM friction | Slip sensitivity is not a closed SFM prediction. Constant S is illustrative. Pure liquid/vapor limits are enforced. |
| CSP-A10 | Optional local LM/Chisholm exercise at x=.5, smooth pipe references, illustrative μf=1.3e-4 and μg=1.6e-5 Pa s, C=20 for turbulent/turbulent reference flows | Example of friction closure, not used in total; no empirical applicability or error data established. |
| CSP-A11 | Counterflow energy balance, constant cp on salt side, linear water temperature approximation only in preheat plot | Temperature profiles demonstrate positive thermal driving force; heat flux is imposed, not derived from UA or wall temperature. |
| CSP-A12 | No salt solidification, corrosion, receiver/tank stresses, high-pressure containment calculations | Real design requires materials, temperature margins, safety and transient analysis. |

See [references](REFERENCES.md) and the [source assumptions registry](https://github.com/jccuevasb/Two_Phase_Flow/blob/main/ASSUMPTIONS.md). No equation or assumption is promoted to physical validation.
