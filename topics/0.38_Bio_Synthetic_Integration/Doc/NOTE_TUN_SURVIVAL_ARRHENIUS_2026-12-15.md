# Measured tardigrade heat survival, extended to 1500 K (2026-12-15)

Question: from two measured survival points of dried tardigrades (tuns), what activation energy governs their heat death, and what survival time does it give at 151 degC, 103 degC and the legacy 1500 K?

Script: `Code/03_Research/tun_survival_arrhenius.py`. Sandbox, no claim. Not UET-distinct: Arrhenius kinetics through two measured points (AI derivation).

## Inputs (search)
- Half the tuns survive 82.7 degC for 1 h, and half survive 63.1 degC for 24 h (Scientific Reports 2020, PMC7518453).
- Field pyrolysis gives apparent activation energies of about 70-230 kJ/mol (0.73-2.4 eV) for protein-rich materials.

## Results
- Activation energy from the two points: 1.672 eV = 161 kJ/mol. It falls inside the earlier wave's assumed 1.6-2.6 eV and inside the pyrolysis range.
- The value is sensitive: doubling one measured time moves it by 0.365 eV.
- Half dead after:

| Temperature | Time |
|---|---|
| 103 degC | 190 s. Consistent with Hengherr et al. finding almost all specimens dead above 103 degC. |
| 151 degC | 0.55 s. The old reports of survival at 151 degC for minutes to 30 min (Doyere, Rahm) do not fit this line. Either the species and conditions differ, or one process does not hold that far. |
| 1500 K | 3e-15 s. This is shorter than a molecular vibration (about 1e-13 s), so the extrapolation has broken down. In plain terms the animal does not survive at all. |

- The legacy "99 % integrity at 1500 K" is contradicted by the organism's own measured kinetics, not only by assumed bond energies.
- The AI guess written before the run (Ea 1.5-2 eV; 1500 K far below a microsecond; old 151 degC reports may not fit) matched.

## Checks
- The fitted line returns exactly 1 h at 82.7 degC and 24 h at 63.1 degC.
- The Ea shift for a doubled time equals k ln2 / (1/T2 - 1/T1) exactly.

## Limits
- Two points from one study fix the line. Extrapolating above 83 degC assumes a single process, so the high-temperature times are upper bounds.
