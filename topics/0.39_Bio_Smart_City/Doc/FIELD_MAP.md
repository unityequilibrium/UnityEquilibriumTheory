# Field map: topic 0.39 Bio Smart City (2026-12-15)

This map collects the field's own models behind each research question of the README, where each model was used, and what the field has not settled. None of the waves uses a UET equation; all results are Not UET-distinct.
Sources were found through search results unless marked otherwise, and the papers were not read in full. Values marked [recall] are listed in each script.

| Question | Field model | Source named in the waves | Used in |
|---|---|---|---|
| 1 | Euler buckling and wood crushing strength | standard structural mechanics; wood properties [recall] | `living_column_sizing.py` |
| 1 | Urban tree mortality and binomial reliability | Roman and Scatena 2011; Nowak et al. 2004; Hilbert et al. 2019 | `living_column_mortality.py`, `living_column_mature_mortality.py` |
| 1 | Common-cause loss and species diversity | Santamour 1990 diversity rule; Plane Tree Cube (2012) as a built example | `living_column_common_cause.py` |
| 2 | Cooling per 10 % of canopy and the urban boundary-layer energy balance | WRI summary of a global meta-analysis; Ziter et al. 2019; Middel et al. 2015 (search results) | `urban_canopy_cooling.py` |
| 3 | Carnot ceiling with corrosion-limited steam; measured plant efficiencies | waste-to-energy reviews (KU Leuven; AIDIC CET; search results) | `waste_energy_ceiling.py` |

What the field has not settled: Measured wind and humidity effects on city-mean temperature; combined heat-and-power totals were not found.
