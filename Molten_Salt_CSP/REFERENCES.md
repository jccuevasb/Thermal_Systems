# References and traceability

Reviewed 2026-12-29. Numerical plant assumptions are separate from source data.

## User study notes (GitHub)

- [Project context](https://github.com/jccuevasb/Two_Phase_Flow/blob/main/PROJECT_CONTEXT.md), [equations](https://github.com/jccuevasb/Two_Phase_Flow/blob/main/EQUATIONS.md), [assumptions](https://github.com/jccuevasb/Two_Phase_Flow/blob/main/ASSUMPTIONS.md), [progress](https://github.com/jccuevasb/Two_Phase_Flow/blob/main/PROGRESS.md).
- [HEM study guide](https://github.com/jccuevasb/Two_Phase_Flow/blob/main/Reports/Two_Phase_Flow_HEM_Study_Guide.tex#L103-L145): density and mass/volume fractions.
- [Boiler pressure drop](https://github.com/jccuevasb/Two_Phase_Flow/blob/main/Reports/boiler_pressure_drop.tex#L54-L122): steady first law, preheat length, equilibrium quality and pressure gradient.
- [Separated flow guide](https://github.com/jccuevasb/Two_Phase_Flow/blob/main/Reports/Separated_Flow_Model_Study_Guide.tex#L71-L102): continuity, slip and superficial vs actual velocities.
- [Pressure-drop guide](https://github.com/jccuevasb/Two_Phase_Flow/blob/main/Reports/Two_Phase_Pressure_Drop_Study_Guide.tex#L1236): Appendix C, vertical heated pipe, Thom factors; methodological comparison.
- [Drift flux guide](https://github.com/jccuevasb/Two_Phase_Flow/blob/main/Reports/Drift_Flux_and_Void_Fraction_Study_Guide.tex): Zuber–Findlay closure and slip sensitivity.
- [Advanced empirical correlations](https://github.com/jccuevasb/Two_Phase_Flow/blob/main/Reports/Baroczy_Chisholm_Friedel_Study_Guide.tex) and [correlation provenance](https://github.com/jccuevasb/Two_Phase_Flow/blob/main/REFERENCES.md). Original repo records physical validation of these proposed equations as pending.

## Independent technology and fluid properties

- US DOE/Sandia, [CSP Overview Presentation](https://www.energy.gov/documents/sandiaconcentratedsolarpowerpdf#page=8), slide 8 — two-tank direct molten-salt tower, cold 290 °C, hot 565 °C, steam generator and Rankine conceptual topology. The supplied screenshot motivates the project; the schematic here is original.
- NREL, [Overview on use of a molten salt](https://www.nrel.gov/docs/fy03osti/40028.pdf#page=8), slide 8 — Solar Salt composition 60% sodium nitrate, 40% potassium nitrate; representative values at 300 °C: cp 1495 J/(kg K), density 1899 kg/m³, dynamic viscosity 3.26 mPa s. Baseline rounds cp to 1500 J/(kg K) and uses cold-side properties only for the example line.
- NREL, [Failure Analysis for Molten Salt Thermal Energy Storage Tanks](https://www.nrel.gov/docs/fy24osti/89036.pdf#page=39), Table 7 — density fit 2263.72 − 0.64 T with T in K, used for illustrative active storage volumes. Use the original report and appropriate property range for detailed design.
- NREL, [Re-designing the CSP thermal energy storage system](https://www.nrel.gov/docs/fy23osti/84409.pdf#page=33), p. 23 — example of nitrate salt thermal phase-change behavior and approximate cp of 1500 J/(kg K). The melting/solidification range depends on composition and state; no safe operating margin is asserted.
- Allan H. Harvey, [NISTIR 5078](https://www.nist.gov/srd/nistir-5078), [Table 2 saturation by pressure](https://www.nist.gov/system/files/documents/srd/NISTIR5078-Tab2.pdf#page=1) for 0.010 MPa; [Table 3](https://www.nist.gov/system/files/documents/srd/NISTIR5078-Tab3.pdf#page=29) for 2.0 MPa. Rounded enthalpies, entropies, and phase densities transcribed in the guide and script. No vapor or liquid viscosity values are sourced from these tables: the LM exercise explicitly uses approximate illustrative values.

The educational numerical example's geometry, duty, efficiencies, heat flux, representative preheat density and fixed steam-side friction factors are chosen assumptions only. No measured dataset or design validation has been supplied.
