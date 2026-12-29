# Equation registry

SI units in the Python implementation. Status: proposed model application; arithmetic/limiting checks are documented separately. The detailed derivations and symbol definitions are in the [study guide](Reports/Study_Guide.md).

| ID | Equation | Provenance/type |
|---|---|---|
| CSP-E01 | $\dot m=\rho U A$, $A=\pi D^2/4$, $Re=\rho UD/\mu$ | Mass conservation; Two_Phase_Flow EQ-001–004 |
| CSP-E02 | $\dot Q_{salt}=\dot m_s c_p(T_h-T_c)$; $E=M c_p(T_h-T_c)$ | First law, constant cp, sensible storage |
| CSP-E03 | $\Delta p=(f_D L/D+\sum K)\rho U^2/2+\rho g\Delta z$ | Mechanical energy balance, equal endpoint velocities and constant density; source EQ-009; local fitting reference velocity specified |
| CSP-E04 | $\dot W_{shaft}=\Delta p\dot m/(\rho\eta_p)$ | Pump shaft input from hydraulic power, positive required pressure rise |
| CSP-E05 | $\dot Q=\dot m(h_3-h_2)$ | Steady first law; equal HX duties under negligible loss |
| CSP-E06 | $h(s)=h_2+q's/\dot m_t$; $L_e=\dot m_t(h_f-h_2)/q'$; $x=q'(s-L_e)/(\dot m_th_{fg})$ | Source EQ-016–018; fixed-pressure equilibrium preheat and boiling |
| CSP-E07 | $v_m=(1-x)/\rho_f+x/\rho_g$, $\rho_H=1/v_m$; $\alpha=1/[1+S(1-x)\rho_g/(x\rho_f)]$ | Source EQ-005–007; HEM density uses S=1; slip relation from mass balance |
| CSP-E08 | $-dp/ds=f_DG^2v_m/(2D)+G^2dv_m/ds+\rho_Hg\sin\theta$ | Source EQ-010, HEM momentum with empirical friction closure |
| CSP-E09 | $\Delta p_{acc}=G^2(v_b-v_a)$; $\Delta p_{fr}=f_DG^2L_b(v_f+x_ev_{fg}/2)/(2D)$; $\Delta p_{grav}=gL_b\sin\theta\ln(1+x_ev_{fg}/v_f)/(x_ev_{fg})$ | Source EQ-011, EQ-020; integrated uniform-heating HEM; take continuous limit at x=0 |
| CSP-E10 | $B=x^2/(\alpha\rho_g)+(1-x)^2/[(1-\alpha)\rho_f]$; $\rho_{hold}=(1-\alpha)\rho_f+\alpha\rho_g$ | Source EQ-006, EQ-013–015; SFM momentum bracket and gravity closure |
| CSP-E11 | $F_{TP}=F_f+C\sqrt{F_fF_g}+F_g$; $X=\sqrt{F_f/F_g}$; $\phi_f^2=1+C/X+1/X^2$ | Source EQ-024–026, local empirical Lockhart–Martinelli/Chisholm |
| CSP-E12 | $\alpha=j_g/(C_0j+U_{gj})$ | [Drift flux guide](https://github.com/jccuevasb/Two_Phase_Flow/blob/main/Reports/Drift_Flux_and_Void_Fraction_Study_Guide.tex); independent void-fraction closure, not friction |
| CSP-E13 | $w_p=v_1(p_H-p_L)/\eta_p$; $h_2=h_1+w_p$; $w_t=\eta_t(h_3-h_{4s})$; $q_{out}=h_4-h_1$ | Simplified Rankine, incompressible pump, turbine isentropic efficiency |
| CSP-E14 | $\eta_{th}=(w_t-w_p)/(h_3-h_2)$ | Cycle first-law efficiency; net water-cycle shaft work, not full plant net electric |

Source IDs refer to the [Two_Phase_Flow equation registry](https://github.com/jccuevasb/Two_Phase_Flow/blob/main/EQUATIONS.md) reviewed 2026-12-29. No legacy equation is changed.
