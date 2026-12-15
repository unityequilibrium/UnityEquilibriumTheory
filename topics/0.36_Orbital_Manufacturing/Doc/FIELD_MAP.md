# Field map: topic 0.36 Orbital Manufacturing (2026-12-15)

This map collects the field's own models behind each research question of the README, where each model was used, and what the field has not settled. None of the waves uses a UET equation; all results are Not UET-distinct.
Sources were found through search results unless marked otherwise, and the papers were not read in full. Values marked [recall] are listed in each script.

| Question | Field model | Source named in the waves | Used in |
|---|---|---|---|
| 1 | Counting atoms, nozzles and sweep speed | arithmetic | `atomic_print_throughput.py` |
| 1 | First law, Carnot and real cryocooler efficiency; bond energies | NIST cryocooler review; ter Brake and Wiegerinck 2002; Bluefors data; Farid and Needs 1991 | `deposition_heat_cryo_power.py` |
| 2 | Stefan-Boltzmann radiation with the cosmic background floor | standard physics | `passive_radiator_floor.py` |
| 3 | Buoyant convection in low-Prandtl melts | standard scaling; 2024 meta-analysis of flight experiments; Shuttle USML-1/2 results | `microgravity_melt_convection.py` |
| 3 | Detached Bridgman growth and the meniscus pressure balance | Duffar et al.; Croll et al.; NASA detached-growth reports | `ground_detached_pressure.py` |

What the field has not settled: The width of the stable pressure window for detached growth; flight and ground defect figures use different measures.
