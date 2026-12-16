# Field map: topic 0.37 Quantum Photovoltaics (2026-12-15)

This map collects the field's own models behind each research question of the README, where each model was used, and what the field has not settled. None of the waves uses a UET equation; all results are Not UET-distinct.
Sources were found through search results unless marked otherwise, and the papers were not read in full. Values marked [recall] are listed in each script.

| Question | Field model | Source named in the waves | Used in |
|---|---|---|---|
| 1 | Detailed-balance limit for one and several junctions | Shockley and Queisser 1961; De Vos 1980 | `detailed_balance_limit.py`, `tandem_detailed_balance.py`, `tandem_three_and_concentration.py` |
| 2 | Temperature coefficient of the limit and the panel energy balance | standard device physics and heat transfer | `tandem_temperature.py`, `passive_cooling_balance.py` |
| 3 | Record efficiencies | NREL chart; Fraunhofer ISE and CalLab; LONGi 2025 (search results) | `limits_vs_records.py` |
| 3 | Field degradation rates | Jordan and Kurtz (compendium); NREL fleet study; later meta-analysis (search results) | `degradation_lifetime_energy.py` |

What the field has not settled: Outdoor degradation rates for perovskite and quantum-dot cells; none were found.
