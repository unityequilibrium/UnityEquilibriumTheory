# Field map: topic 0.35 ICN Digital Automation (2026-12-15)

This map collects the field's own models behind each research question of the README, where each model was used, and what the field has not settled. None of the waves uses a UET equation; all results are Not UET-distinct.
Sources were found through search results unless marked otherwise, and the papers were not read in full. Values marked [recall] are listed in each script.

| Question | Field model | Source named in the waves | Used in |
|---|---|---|---|
| 1 | Light travel time and special relativity | standard physics | `light_time_control.py` |
| 2 | Interplanetary dust flux model | Gruen et al. 1985 | `dust_hits_and_stopping.py`, `shield_erosion_per_au.py` |
| 2 | Whipple shield: momentum and energy of the debris cloud | standard hypervelocity-impact physics | `whipple_spacing_at_001c.py` |
| 3 | Dust and gas erosion of a relativistic craft | Hoang, Lazarian, Burkhart and Loeb 2017, ApJ | `trip_erosion_at_001c.py` |
| 3 | Hydrogen blistering thresholds and radiative equilibrium | tungsten implantation data (PNNL; SARAF group; search results) | `front_blister_temperature.py` |

What the field has not settled: How grain damage scales with speed between 0.01 c and 0.2 c; blistering thresholds for graphite, beryllium and SiC.
