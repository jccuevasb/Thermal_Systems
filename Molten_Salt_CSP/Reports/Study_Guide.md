# From single-phase pipe flow to a solar–steam power plant

**Study guide | Molten-salt concentrating solar power (CSP)**

The objective is to reduce the supplied system to a manageable set of control volumes, connect each equation to mass, energy or momentum conservation, and use the same notation as the [Two_Phase_Flow studies](https://github.com/jccuevasb/Two_Phase_Flow). All calculated quantities below are for a hypothetical teaching example, not actual plant data.

## 1. Identify the two circuits

![Power tower, storage and water cycle](../Figures/system_schematic.svg)

**Salt circuit:** During charging, cold liquid salt is pumped up to the tower receiver, heated by reflected sunlight, and sent to the hot tank. During discharge, hot liquid salt is pumped through the steam generator, gives up heat, and returns to the cold tank. The word _cold_ is relative: both tanks contain hot liquid.

**Water circuit:** The feed pump pressurizes liquid water. The steam generator raises its enthalpy: first preheating, then boiling. A turbine extracts shaft work, a condenser removes heat, and liquid water returns to the feed pump.

The steam generator is a wall-separated heat exchanger; salt and water do **not** mix. We replace numerous collectors, valves, manifolds, individual receiver tubes, reheaters, generator auxiliaries and cooling equipment with lumped control volumes.

| Component | Modeled phase | Primary concept |
|---|---|---|
| Solar receiver, salt piping and both tanks | Single-phase liquid salt | Energy, Darcy–Weisbach, pump head |
| Water feed pump, preheater | Single-phase liquid water | Incompressible pump, sensible heat, pipe momentum |
| Evaporating water in steam generator | Two-phase liquid–vapor | Equilibrium quality, void fraction, pressure drop, slip |
| Turbine inlet | Saturated vapor endpoint, x=1 | Enthalpy-to-work conversion |
| Turbine exhaust and condenser | Wet steam, then liquid | Expansion; latent heat rejection; liquid outlet |

Real systems can have superheated vapor at turbine inlet and reheat between turbine stages. They may also have multiple pumps and steam-generator sections; neither those nor heat-transfer sizing are needed to learn the initial physics.

## 2. Define the study inputs

| Input | Baseline | Origin |
|---|---:|---|
| HX thermal duty | 1 MW | chosen |
| Usable storage duration | 4 h | chosen |
| Salt cold/hot temperature | 290 / 565 °C | DOE tower example |
| Representative salt cp | 1500 J/(kg K) | rounded NREL example |
| Cold-side salt density/viscosity | 1899 kg/m³ / 0.00326 Pa s | NREL at 300 °C |
| Example horizontal salt pipe | 50 mm ID, 50 m, total fitting K=8, roughness 45 μm | chosen |
| Salt pump efficiency | 75% | chosen |
| Boiler/condenser absolute pressure | 2.0 MPa / 0.010 MPa | chosen |
| Feed-pump/turbine isentropic efficiencies | 75% / 80% | chosen |
| Identical parallel upward water tubes | 8 × 25 mm ID × 20 m | chosen |
| Preheat liquid density | 920 kg/m³ | representative mean |
| Preheat/boiling Darcy factors | 0.03 / 0.02 | illustrative fixed closures |

References and the distinction between source properties and chosen values are documented in [REFERENCES.md](../REFERENCES.md). SI units are used in the code; displayed enthalpy and entropy data use convenient kJ units.

## 3. Single-phase molten salt: energy and storage

For a control volume at steady state, taking shaft work out as positive:

$$
\dot Q-\dot W=\dot m\left[(h_o-h_i)+\frac{U_o^2-U_i^2}{2}+g(z_o-z_i)\right].
$$

Neglect shaft work and kinetic/potential energy changes in the receiver or heat exchanger. For a liquid whose pressure contribution to enthalpy is small and cp is approximately constant, dh ≈ cp dT. Thus,

$$
\boxed{\dot Q_s=\dot m_s c_p(T_h-T_c)}.
$$

This is sensible heating: temperature changes, but the salt does not evaporate or freeze in the assumed interval. Given cp = 1500 J/(kg K), ΔT = 275 K,

$$
\Delta h_s=1500(565-290)=412{,}500\;\mathrm{J/kg}.
$$

For 1 MW of heat transfer,

$$
\dot m_s=\frac{10^6}{412500}=2.424\;\mathrm{kg/s}.
$$

### Two-tank energy inventory

During discharge a mass M moves from the hot tank to the cold tank. The useful heat per kg is Δhs, so the available heat is

$$
E_{use}=M c_p(T_h-T_c).
$$

For four hours, E = 4 MWh thermal = 14.4 GJ. Therefore

$$
M=\frac{14.4\times10^9}{412500}=34{,}909\;\mathrm{kg}.
$$

A density fit from NREL Table 7 uses temperature in kelvin:

$$
\rho_s(T)=2263.72-0.64T_K\quad[\mathrm{kg/m^3}].
$$

Ideal transferred inventory occupies 18.34 m³ cold or 20.21 m³ hot. Each tank needs room for the full active inventory at its own operating temperature, plus reserve/heel, level control and freeboard, which are not modeled. Do not size two tanks by splitting this volume in half.

If charging and discharging occur at rates mdot_ch and mdot_dis, with each tank held at its corresponding temperature,

$$
\frac{d M_h}{dt}=\dot m_{ch}-\dot m_{dis},\qquad
\frac{d E_{use}}{dt}=(\dot m_{ch}-\dot m_{dis})c_p\Delta T-\dot Q_{loss}.
$$

This is a simplified energy/inventory balance, not a full transient temperature model. At 1 MW constant charge, with no simultaneous discharge and no losses, replenishing 4 MWh also takes four hours. Receiver thermal power can be estimated by $\dot Q_{receiver}=\eta_{opt/thermal} I_{DNI} A_{mirror}$; real solar data and field efficiencies are necessary to calculate the collector area.

## 4. Single-phase molten salt: pipe hydraulics

### Derive the velocity and friction term

Mass conservation through a constant-diameter circular pipe gives

$$
A=\frac{\pi D^2}{4},\quad \dot m=\rho UA,\quad U=\frac{\dot m}{\rho A},\quad Re=\frac{\rho UD}{\mu}.
$$

For the example cold-side line, A = 0.0019635 m², U = 0.6502 m/s and Re = 18,936. Assume a roughness of 45 μm, so ε/D = 0.0009. The turbulent Darcy factor is estimated with the Haaland equation:

$$
\frac{1}{\sqrt{f_D}}=-1.8\log_{10}\left[\left(\frac{\varepsilon/D}{3.7}\right)^{1.11}+\frac{6.9}{Re}\right],\qquad f_D=0.02774.
$$

Use 64/Re for fully developed laminar flow in a circular pipe; the implementation rejects transitional Re (2300 to 4000). Darcy f_D is four times the Fanning factor.

From the wall shear force on a fully developed segment, $\Delta p A=\tau_w\pi D L$. Defining $f_D=8\tau_w/(\rho U^2)$ yields

$$
\Delta p_{major}=\frac{4\tau_wL}{D}=f_D\frac{L}{D}\frac{\rho U^2}{2}.
$$

Each fitting has a loss coefficient referred to the same pipe velocity here:

$$
\Delta p_{minor}=\left(\sum K\right)\frac{\rho U^2}{2}.
$$

From the steady mechanical energy equation, for constant density and equal velocity heads, the needed pump pressure rise for fixed flow between endpoints with equal surface pressure is

$$
\Delta p_p=\Delta p_{major}+\Delta p_{minor}+\rho g\Delta z.
$$

| Contribution (example line) | Result |
|---|---:|
| Straight pipe | 11.134 kPa |
| Fittings | 3.211 kPa |
| Net elevation change | 0 kPa |
| Total | 14.345 kPa |
| Required shaft power at η=0.75 | 24.42 W |

Because $\dot V=\dot m/\rho$, shaft input is $\dot W_p=\Delta p_p\dot V/\eta_p$.

This is **one illustrative pipe only**. In an actual receiver loop, upward segments add hydrostatic pressure demand and downward segments can recover pressure (depending on tank levels, venting, filled returns and density). For example, a 100 m rise alone has a local hydrostatic term near 1.86 MPa at this representative density. Do not add the tower height as a permanent loss if a complete constant-density filled loop returns to the same elevation; nor assume it always cancels in an open/vented plant. Real pump duty also includes receiver, hot-side and heat-exchanger losses; the line result is not the plant pump rating. Check suction pressure/NPSH, operating temperature, start-up, heat tracing and pump data before engineering design.

## 5. Water/steam thermodynamics: obtain the mass flow

To close the simplest power cycle, use saturated liquid at condenser outlet (state 1), compressed liquid after feed pump (2), saturated vapor at steam-generator outlet (3), wet steam after turbine (4).

```mermaid
flowchart LR
    A["1 · Saturated liquid<br/>10 kPa"] -->|Feed pump| B["2 · Compressed liquid<br/>2 MPa"]
    B -->|Preheat + evaporation| C["3 · Saturated steam<br/>2 MPa"]
    C -->|Expansion / shaft work| D["4 · Wet steam<br/>10 kPa"]
    D -->|Condensation / heat rejected| A
```

The table values below are from NISTIR 5078, saturation by pressure. Enthalpy h is kJ/kg and entropy s is kJ/(kg K).

| p (MPa abs.) | Tsat (°C) | ρf (kg/m³) | ρg (kg/m³) | hf | hg | sf | sg |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 2.000 | 212.377 | 849.80 | 10.042 | 908.50 | 2798.30 | 2.4468 | 6.3390 |
| 0.010 | 45.806 | 989.83 | 0.068166 | 191.81 | 2583.90 | 0.64920 | 8.1488 |

For the feed pump the ideal specific work is approximately v₁Δp (incompressible liquid). With isentropic pump efficiency ηp,

$$
w_p=\frac{v_1(p_H-p_L)}{\eta_p}=2.681\;\mathrm{kJ/kg},\qquad h_2=h_1+w_p=194.491\;\mathrm{kJ/kg}.
$$

Steam-generator heat input per kg is

$$
q_{in}=h_3-h_2=2798.30-194.491=2603.809\;\mathrm{kJ/kg}.
$$

The heat transferred from salt equals the heat absorbed by water, if losses are neglected:

$$
\boxed{\dot m_s c_p(T_h-T_c)=\dot m_w(h_3-h_2)}.
$$

Then $\dot m_w=1000/2603.809=0.38405$ kg/s for 1 MW thermal.

## 6. Divide the steam generator into two regions

We now use the same methodology as the [heated-pipe boiler notes](https://github.com/jccuevasb/Two_Phase_Flow/blob/main/Reports/boiler_pressure_drop.tex#L54-L122) and the Thom example in [Appendix C](https://github.com/jccuevasb/Two_Phase_Flow/blob/main/Reports/Two_Phase_Pressure_Drop_Study_Guide.tex#L1236). Consider one of eight parallel tubes. Equal distribution is assumed.

```mermaid
flowchart BT
    A["Inlet: compressed liquid<br/>s = 0 m, h₂ = 194.49 kJ/kg"]
    B["Region I: single-phase preheat<br/>5.484 m · temperature rises"]
    C["Bulk saturation · x = 0<br/>T = 212.38 °C"]
    D["Region II: equilibrium boiling<br/>14.516 m · quality rises"]
    E["Outlet: saturated vapor<br/>s = 20 m · x = 1"]
    A --> B --> C --> D --> E
    F["Counterflow molten salt<br/>heat through tube wall"] -.-> B
    F -.-> D
```

Per tube:

$$
\dot m_t=\frac{0.38405}{8}=0.048007\;\mathrm{kg/s},\quad G=\frac{\dot m_t}{\pi D^2/4}=97.80\;\mathrm{kg/(m^2s)}.
$$

With 20 m of heated length and uniform heat per length,

$$
q'=\frac{10^6}{8(20)}=6250\;\mathrm{W/m},\quad
q''=\frac{q'}{\pi D}=79.58\;\mathrm{kW/m^2}.
$$

**Derive the temperature/enthalpy profile:** For a differential tube segment ds and no shaft work,

$$
q' ds=\dot m_t\left(dh+U\,dU+g\sin\theta\,ds\right).
$$

When kinetic and elevation energy changes are negligible compared with enthalpy, this reduces to

$$
\frac{dh}{ds}=\frac{q'}{\dot m_t},\qquad
h(s)=h_2+\frac{q'}{\dot m_t}s.
$$

### Region I — single-phase preheating

Boiling begins in the equilibrium model when h = hf at the representative pressure; before that, water is subcooled and vapor flow is absent. Saturated quality is not defined in the subcooled region.

$$
L_e=\frac{\dot m_t(h_f-h_2)}{q'}=
\frac{0.048007(908500-194491)}{6250}=5.484\;\mathrm m.
$$

### Region II — liquid–vapor boiling

At saturation, the enthalpy of a mixture is

$$
h_m=(1-x)h_f+xh_g=h_f+xh_{fg}.
$$

At 2 MPa, hfg = 1889.8 kJ/kg. Let $\ell=s-L_e$, where $0\le \ell\le L_b=L-L_e$. Then

$$
\boxed{x(\ell)=\frac{q'\ell}{\dot m_t h_{fg}}},\qquad L_b=14.516\;\mathrm m.
$$

The outlet quality is 1 by the chosen saturated-vapor energy balance. For a lower heat input at the same flow, the outlet may be a two-phase mixture; for a higher heat input, a separate superheater model is needed. Do not extrapolate x beyond 1 as a physical vapor fraction.

![Temperature, enthalpy, quality and pressure gradient profiles](../Figures/tube_profiles.svg)

As salt flows opposite to water, it cools from 565 °C at s=20 m to 290 °C at s=0. The imposed heat and constant cp give a linear energy-based salt temperature profile. The simplified water temperature rises to 212.377 °C, then stays there during equilibrium boiling. At the saturation onset the salt is approximately 365.4 °C, giving a positive temperature difference about 153 K. This only demonstrates consistency of the simplified counterflow temperature direction. To solve actual HX duty or area, apply local $d\dot Q=U_{HX}(T_s-T_w)dA$ using appropriate heat-transfer coefficients, wall conduction and fouling, or a suitable segmented effectiveness/NTU or LMTD calculation. Here uniform q' is imposed independently of such a design.

## 7. Quality versus void fraction

The difference is fundamental. Mass quality is $x=\dot m_g/\dot m$ but void fraction is $\alpha=A_g/A$. Starting from continuity for the gas and liquid with shared total area,

$$
\dot m_g=\rho_gU_g\alpha A,\quad
\dot m_f=\rho_fU_f(1-\alpha)A.
$$

Dividing by total area and density gives superficial velocities

$$
j_g=\frac{xG}{\rho_g}=\alpha U_g,\qquad
j_f=\frac{(1-x)G}{\rho_f}=(1-\alpha)U_f.
$$

The actual velocities are $U_g=j_g/\alpha$, $U_f=j_f/(1-\alpha)$. Setting slip ratio S=Ug/Uf gives

$$
S=\frac{x\rho_f(1-\alpha)}{(1-x)\rho_g\alpha}
\quad\Rightarrow\quad
\boxed{\alpha=\frac{1}{1+S(1-x)\rho_g/(x\rho_f)}}.
$$

For x = 0.10, using ρf = 849.80 and ρg = 10.042:

| Model | x (mass fraction) | α (area fraction) |
|---|---:|---:|
| Homogeneous (S=1) | 0.10 | 0.904 |
| Illustrative slip (S=2) | 0.10 | 0.825 |

A small vapor mass can occupy most of a pipe because vapor density is much smaller. If vapor moves faster, it takes less area to carry the same mass flow.

In HEM, the slip ratio is one and flow quality equals local mass fraction, so

$$
v_m=(1-x)v_f+xv_g,\qquad \rho_H=1/v_m.
$$

With slip, use the **volumetric** holdup density $\rho_{hold}=(1-\alpha)\rho_f+\alpha\rho_g$ for gravity. Do not take a harmonic average of densities weighted by void fraction; your [HEM notes](https://github.com/jccuevasb/Two_Phase_Flow/blob/main/Reports/Two_Phase_Flow_HEM_Study_Guide.tex#L103-L145) explicitly distinguish those two fractions.

## 8. Derive and evaluate the total static pressure drop

Take s positive downstream and θ positive uphill. Define Δp = p_in − p_out. Apply Newton's second law to a steady constant-area element: pressure forces minus wall force minus projected weight equal the momentum-flow change.

$$
pA-(p+dp)A-\tau_w\pi D\,ds-\rho_mgA\sin\theta\,ds=\dot m\,dU.
$$

Divide by A ds, use G = mdot/A and U = Gvm for HEM, and insert Darcy wall shear closure. The equation becomes

$$
\boxed{-\frac{dp}{ds}=\underbrace{\frac{f_DG^2v_m}{2D}}_{\mathcal F}
+\underbrace{G^2\frac{dv_m}{ds}}_{\mathcal A}
+\underbrace{\frac{g\sin\theta}{v_m}}_{\mathcal G}}.
$$

- Friction corresponds to dissipation at the wall.
- Acceleration changes momentum as vapor occupies more volume at fixed mass flux.
- Gravity accounts for weight along the flow. It can recover pressure downhill. Neither gravity nor acceleration should universally be called an irreversible loss.

### Region I — liquid preheating calculation

With representative liquid density 920 kg/m³ and f_D = 0.03,

$$
\Delta p_{fr,1}=f_D\frac{G^2L_e}{2D\rho_{avg}},
\quad\Delta p_{acc,1}=G^2\left(\frac1{\rho_f}-\frac1{\rho_{in}}\right),
\quad\Delta p_{gr,1}=\rho_{avg}gL_e\sin\theta.
$$

Use 989.83 kg/m³ for inlet liquid density (approximate compressed-liquid density), and 849.80 kg/m³ at saturation. Total is 49.533 kPa, dominated by weight in the vertical preheat tube.

### Region II — homogeneous equilibrium model

Here $v_m=v_f+(v_g-v_f)x=v_f+v_{fg}x$. Since x is linear in boiling length, $d\ell=L_b\,dx/x_e$. At constant properties and fixed Darcy f_D, integration yields

$$
\begin{aligned}
\Delta p_{fr,2}&=\frac{f_DG^2}{2D}L_b\left(v_f+\frac{x_e v_{fg}}2\right),\\
\Delta p_{acc,2}&=G^2x_ev_{fg},\\
\Delta p_{gr,2}&=\frac{gL_b\sin\theta}{x_ev_{fg}}\ln\left(1+\frac{x_e v_{fg}}{v_f}\right).
\end{aligned}
$$

The first is an axial average, the second an endpoint momentum change, and the third integration of the reciprocal specific volume — not simply the average of the inlet/outlet densities. The gravity expression tends to ρf g Lb sinθ as xₑ tends to zero. These are EQ-020 and related entries in your source registry.

Using f_D = 0.02 (assumed), xₑ = 1 and θ = 90°:

| Component | Preheat (kPa) | Boiling HEM (kPa) | Total (kPa) |
|---|---:|---:|---:|
| Friction | 0.0342 | 2.7978 | 2.8320 |
| Acceleration | 0.0016 | 0.9412 | 0.9428 |
| Gravity | 49.4973 | 6.4224 | 55.9197 |
| Static pressure change | 49.5331 | 10.1614 | **59.6945** |

![Stacked comparison of pressure-drop components](../Figures/pressure_components.svg)

The preheater is shorter but has considerably higher mixture density. Its static head exceeds that of the longer boiling region. The total is about 3% of 2 MPa, making this a useful initial fixed-property illustration, not proof that property variation is negligible. The pressure is diagnostic around the nominal 2 MPa saturation state; the idealized Rankine calculation below does not add this drop to the feed-pump rise. For a coupled solution, impose actual inlet/outlet pressures, iterate water properties with local p and h, then compute revised pump and turbine states.

Because the eight tubes are parallel, the branch pressure change is not multiplied by eight. Flow sharing and manifold losses are separate problems.

## 9. Beyond HEM: connect the separated-flow and correlation notes

HEM assumes equal phase velocities. For separated flow, add individual phase momentum fluxes and let interfacial forces cancel from the combined balance. Define the momentum specific-volume bracket

$$
B=\frac{x^2}{\alpha\rho_g}+\frac{(1-x)^2}{(1-\alpha)\rho_f}.
$$

The combined equation becomes

$$
-\frac{dp}{ds}=\mathcal F_{TP}+G^2\frac{dB}{ds}+[(1-\alpha)\rho_f+\alpha\rho_g]g\sin\theta.
$$

This is source EQ-013–015. For the sensitivity study choose S=2, use continuity to determine α and integrate the gravity term numerically. Keep the HEM friction term **unchanged** to isolate the influence of holdup; a true SFM needs its own wall-friction closure.

| Variant | Mean boiling-region density (kg/m³) | Boiling gravity (kPa) | Total tube static change (kPa) |
|---|---:|---:|---:|
| HEM (S=1) | 45.10 | 6.42 | 59.69 |
| Illustrative constant S=2 | 67.68 | 9.64 | 62.91 |

For pure liquid and pure vapor endpoints B reduces to vf and vg, respectively, in both calculations. Hence the integrated acceleration change is the same despite different local momentum distributions. Slip is not inferred from x alone; S=2 is a chosen sensitivity value.

### Local Lockhart–Martinelli friction exercise

At x=0.5 in the boiling zone, define the **phase-only full-area** reference gradients:

$$
F_f=\frac{f_{D,f}[(1-x)G]^2}{2D\rho_f},\qquad
F_g=\frac{f_{D,g}(xG)^2}{2D\rho_g}.
$$

For illustrative viscosities μf=0.00013 Pa s, μg=0.000016 Pa s and smooth-pipe Haaland reference factors, the phase-only Reynolds numbers are 9404 and 76405. Both turbulent reference flows motivate the classical C=20 demonstration:

$$
X=\sqrt{F_f/F_g}=0.1403,\quad
\phi_f^2=1+C/X+1/X^2=194.43,\quad
F_{TP}=F_f+C\sqrt{F_fF_g}+F_g=343.72\;\mathrm{Pa/m}.
$$

Here Ff = 1.768 Pa/m and Fg = 89.864 Pa/m. Notice the large multiplier is referenced to the **liquid-only** mass flux (1−x)G, not the all-liquid mass flux G; that latter definition requires a different reference factor. The HEM local friction at the same quality is about 193 Pa/m with its assumed f_D. The two models need not agree because their closures differ. The LM calculation is demonstrative at one interior point, not integrated over this tube and not validated for this boiling regime; near single-phase endpoints the phase reference regimes change.

### Which correlation should be used next?

| Model from your notes | Role | Next step |
|---|---|---|
| HEM | Baseline equilibrium boiling, no slip | Already implemented |
| Separated flow | Momentum with distinct phase velocities | Replace assumed slip and friction with justified closures |
| Drift flux | $\alpha=j_g/(C_0(j_f+j_g)+U_{gj})$ | Choose pressure/flow/geometry-specific C₀ and drift velocity; does not supply wall friction |
| Lockhart–Martinelli/Chisholm | Local friction multiplier | Check regimes and reference convention before integration |
| Martinelli–Nelson | Steam–water boiling local pressure/quality friction multiplier | Use verified table at applicable pressure and integrate over varying quality |
| Thom | Integrated boiling pressure factors for friction, acceleration and gravity | Check published range, pressure and heating assumptions; compare to HEM |
| Baroczy, Chisholm and Friedel | More advanced empirical local closures | Obtain properties and verify applicability; compare without double-counting static terms |

These are alternative closure/model choices, not independent losses to be summed indiscriminately. See [source equation registry EQ-024–033](https://github.com/jccuevasb/Two_Phase_Flow/blob/main/EQUATIONS.md) and [Drift Flux and Void Fraction](https://github.com/jccuevasb/Two_Phase_Flow/blob/main/Reports/Drift_Flux_and_Void_Fraction_Study_Guide.tex).

## 10. Complete the simplest Rankine cycle

The power block converts the water vapor enthalpy into shaft work. For an ideal isentropic expansion from state 3 to condenser pressure, entropy is unchanged. At 10 kPa,

$$
x_{4s}=\frac{s_3-s_{f,L}}{s_{g,L}-s_{f,L}}=0.75868,
\quad h_{4s}=h_{f,L}+x_{4s}(h_{g,L}-h_{f,L})=2006.64\;\mathrm{kJ/kg}.
$$

With turbine isentropic efficiency ηt = 0.80,

$$
w_t=\eta_t(h_3-h_{4s})=633.33\;\mathrm{kJ/kg},
\quad h_4=h_3-w_t=2164.97\;\mathrm{kJ/kg}.
$$

At the exit pressure the equilibrium quality is $x_4=(h_4-h_{f,L})/(h_{g,L}-h_{f,L})=0.82487$. Thus the pedagogical exhaust has about 17.5% liquid by mass. This is not a turbine design operating point; actual moisture limits and superheat/reheat must be considered.

The condenser removes heat by condensing the wet exhaust to saturated liquid:

$$
q_{out}=h_4-h_1=1973.16\;\mathrm{kJ/kg}.
$$

With mdot = 0.38405 kg/s,

| First-law quantity | Power |
|---|---:|
| Heat absorbed | 1000.000 kW |
| Turbine shaft output | 243.231 kW |
| Feed-pump shaft input | 1.029 kW |
| Net cycle shaft output | **242.201 kW** |
| Condenser heat rejection | 757.799 kW |

$$
\eta_{Rankine}=\frac{w_t-w_p}{q_{in}}=24.22\%,\qquad
\dot Q_{in}=\dot W_{net}+\dot Q_{out}.
$$

Four hours at constant modeled duty and efficiency would yield 0.969 MWh net **water-cycle shaft energy**. This excludes generator conversion, salt plant pumping, receivers, heat loss, fans, cooling-water pumping, startup and parasitics; it is not net electric generation. For a real plant these quantities must be evaluated independently.

## 11. Engineering interpretation and next steps

1. **Single-phase hydraulics:** salt makes it possible to charge/transport heat; storage depends on mass, heat capacity and temperature difference. Pipe diameter affects velocity and pressure loss strongly.
2. **Two-phase hydraulics:** boiling creates large amounts of volumetric flow even at small mass quality. Gravity decreases as mixture density drops, while acceleration and friction can grow. Which dominates depends on mass flux, inclination, properties and geometry.
3. **Thermodynamic coupling:** at a given HX duty, salt ΔT sets salt mass flow while water enthalpy change sets steam mass flow. Pressure drop changes saturation state, and heat-transfer coefficients depend on local phase regime.
4. **Model hierarchy:** first solve energy and HEM, then improve void fraction/slip and friction using the user's notes; only after those checks move to coupled heat-transfer and pressure-property integration. Real dryout, critical heat flux, flow instabilities, high-temperature corrosion, salt solidification and pressure containment require additional information and specialized analysis.

### Try it yourself

- Increase the storage duration from 4 to 8 hours at fixed heat duty; why does salt inventory double but mass flow stay fixed?
- Change salt pipe ID from 50 to 75 mm with all else fixed; compare U, Re and pumping demand.
- Set tube angle to 0°; gravity contributions vanish but friction and acceleration remain.
- Compare α at x=0.05 for S=1 and S=2; explain why mass quality stays fixed.
- In a real steam-generation system investigate how separation/superheat or a different boiler pressure changes the cycle, then rerun the hydraulic and energy balances with new properties.

Use the [model](../Python/csp_model.py), [baseline outputs](baseline_results.json) and [test suite](../Tests/test_model.py). The project's [assumptions](../ASSUMPTIONS.md) and [source notes](../REFERENCES.md) distinguish derivations and representative input values from physical validation.
