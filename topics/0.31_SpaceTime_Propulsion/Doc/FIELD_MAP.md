# Field map: topic 0.31 SpaceTime Propulsion (2026-12-15)

This map collects the field's own models behind each research question of the README, where each model was used, and what the field has not settled. None of the waves uses a UET equation; all results are Not UET-distinct.
Sources were found through search results unless marked otherwise, and the papers were not read in full. Values marked [recall] are listed in each script.

| Question | Field model | Source named in the waves | Used in |
|---|---|---|---|
| 1 | Newtonian energy conservation and the patched-conic flyby | standard orbital mechanics | `geodesic_energy_budget.py` |
| 2 | Radiative equilibrium of a sun-facing plate, calibrated on Parker Solar Probe | Parker Solar Probe shield data (NASA, search results) | `perihelion_heat_limit.py` |
| 2 | Two-body Kepler orbits and the Oberth effect | standard orbital mechanics | `solar_dive_budget.py` |
| 3 | Patched conics with a powered flyby | Voyager and Ulysses mission practice | `jupiter_flyby_vs_dive.py` |

What the field has not settled: Nothing physical is open here; the questions are answered within Newtonian mechanics. The routes depend on launch energy, which the waves fixed at minimum-energy transfers.
