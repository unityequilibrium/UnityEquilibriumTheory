# Field map: how tropical cyclones lose strength (STANDARD §16.1)

> Claude, 2026-12-16, for the brief `PROPOSAL_TC_LANDFALL_DECAY_2026-12-16.md`. Built from one web search and one paper search, reading abstracts and the passages the search returned. No full text was read and no data was opened or downloaded.

| Model | Form | Parameters | Tested on | Source |
|---|---|---|---|---|
| Empirical land decay | dV/dt = −α (V − V_b), with an exponential approach to V_b | α ≈ 0.095 h⁻¹, V_b ≈ 26.7 kt, R = 0.9 (fitted) [recall] | Atlantic landfalls; the operational NHC inland wind model | Kaplan and DeMaria 1995, J. Appl. Meteor. 34 (abstract: "the wind speed decay rate after landfall is proportional to the wind speed") |
| Logistic energy model | energy gain from ocean enthalpy minus loss to surface friction | fitted per storm (r² 0.88) | global decay from lifetime maximum to landfall | Wang and Toumi 2022, Sci. Rep. 12, 3288 (abstract and passage) |
| Intensification theory run in reverse | the existing time-dependent intensity theory generalised to weakening, with frictional spin-down for the first ~10 min | surface roughness and drying | idealised CM1 landfalls; compared with the empirical model for real storms | Chen and Chavas 2021, arXiv 2102.04583 (abstract) |
| Trends in decay | decay is slower in a warmer climate; strong storms (≥ 29 m/s) now weaken 18.6 % faster, weak storms persist 14.5 % longer | — | 885 events, 1979–2024 | Li and Chakraborty 2020, Nature (abstract); Hu et al. 2026, Nat. Commun. (abstract) |
| Synthetic land decay | log of the decay coefficient regressed on the ocean fraction around landfall | fitted | 42 years, global | Sparks and Toumi 2024, Sci. Data (passage) |

**Open (from these abstracts):** which processes control the decay (roughness, drying, shear, soil moisture) and how the decay depends on intensity. **Data:** HURDAT2 / IBTrACS best tracks, 6-hourly, several hundred landfalls. Downloading them needs permission.

**What the map shows:** the field already models a storm as an energy store with an enthalpy supply and a frictional burn (Wang–Toumi; Chen–Chavas). That is the UET store law.
