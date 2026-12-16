# Blue energy: how much power one square metre of membrane can give (2026-12-15)

Question: is the legacy 1000 W/m^2 (10^15 pores x 1 pW, typed) reachable, given the energy that mixing river and sea water releases and the resistance of the dilute river side?

Script: `Code/03_Research/blue_energy_membrane_limit.py`. Sandbox, no claim. Not UET-distinct: reverse electrodialysis as the field models it (Veerman et al. 2009).

## Physics
- The voltage per ideal membrane depends on the concentration ratio alone: 105 mV for 0.6 M against 0.01 M. No pore design changes it.
- The current must pass through the river channel, and river water conducts about 50 times worse than sea water. The river channel therefore caps the power. A thinner channel helps; better pores do not.

## Results
- Mixing energy: 2.72 MJ = 0.756 kWh per m^3 of river water, against the field's 0.7-0.8 kWh/m^3 [recall].
- Ohmic limit with perfect membranes and a matched load, per m^2 of membrane:

| Channel gap | Cell-pair resistance | Power limit |
|---|---|---|
| 50 um | 6.34 ohm cm^2 | 8.73 W/m^2 |
| 100 um | 10.67 ohm cm^2 | 5.18 W/m^2 |
| 200 um | 19.35 ohm cm^2 | 2.86 W/m^2 |
| 500 um | 45.37 ohm cm^2 | 1.22 W/m^2 |

- This matches the field without any fitting. Large-area devices reach 1-2.5 W/m^2 (2.4 W/m^2 with pore-filling membranes, 1.01 W/m^2 for a large-area 2D membrane), against a commercial benchmark of 1-5 W/m^2.
- The sea-side polarisation bound (91-914 W/m^2 for boundary layers of 100-10 um) is looser. The river-side resistance binds first.
- The legacy 1000 W/m^2 is 193 times the 100 um limit. It would need a cell-pair resistance of 0.055 ohm cm^2, which is 36 times below the 2 ohm cm^2 of the two membranes alone.
- The legacy multiplication of 10^15 pores by a single-pore power fails for the reason the field reports: power density falls about three orders of magnitude when nanopore arrays are scaled up, because concentration polarisation and the solution resistance are shared by all pores.
- The AI guess written before the run (a few W/m^2, legacy two to three orders too high) matched.

## Legacy labels
The 1e15 pores, the 1 pW per pore and "Axiom 2 Geometric Coherence prevents ion jamming" are LEGACY_UNREVIEWED. No UET derivation stands behind the last one.

## Checks
- Equal concentrations give zero voltage and zero energy.
- A load scan returns the matched-load maximum exactly (5.183267 W/m^2).
- dG/dc_river equals -2RT ln(c_sea/c_river) (numeric -20299.408476 against analytic -20299.408468 J/mol).

## Values
Conductivities, membrane resistance and the diffusion coefficient are [recall]. Activity coefficients are set to 1 and selectivity is perfect, both upper bounds.
