# Field map: topic 0.33 Battery Tech (2026-12-15)

This map collects the field's own models behind each research question of the README, where each model was used, and what the field has not settled. None of the waves uses a UET equation; all results are Not UET-distinct.
Sources were found through search results unless marked otherwise, and the papers were not read in full. Values marked [recall] are listed in each script.

| Question | Field model | Source named in the waves | Used in |
|---|---|---|---|
| 1 | Gibbs energy per mass of reactants | standard thermodynamics; LiF and BeO values checked by search | `chemical_energy_ceiling.py` |
| 2 | Mass break-even of a part that is both battery and structure | statics; Chalmers structural battery 2020, 2021 and 2024 (search results) | `structural_battery_breakeven.py`, `structural_battery_corrected.py` |
| 2 | Composite micromechanics and classical laminate theory | standard composite mechanics | `structural_battery_layup.py` |
| 2 | First-ply failure of a quasi-isotropic layup | standard composite mechanics | `structural_battery_strength.py` |

What the field has not settled: Measured strength of the structural electrolyte matrix in a real layup; the waves estimate it.
