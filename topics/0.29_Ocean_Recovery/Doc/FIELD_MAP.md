# Field map: topic 0.29 Ocean Recovery (2026-12-15)

This map collects the field's own models behind each of the topic's three questions. It records where each model was used and what the field has measured. Every wave in this topic uses these models; none of them uses a UET equation. All results are Not UET-distinct.

Sources were found through search results unless marked otherwise. The papers were not read in full. Values marked [recall] are listed in each wave's script.

## 1. Reef cooling
| Field model | Source named in the waves | Used in |
|---|---|---|
| Radiative sky cooling in the 8-13 um window | standard radiative-transfer budget (no single paper) | `radiative_cooling_budget.py` |
| Box model of a flushed water body: steady state with tidal residence time | measured residence times at Dongsha and Lizard Island (2016 bleaching) | `reef_cooling_residence.py` |
| Lambert-Beer light under water, and shade tolerance of corals | Magno-Canto et al. 2019; Tagliafico et al. 2022 review; Brown et al. 2000; Ellis et al. 2024 | `reef_shade_light_window.py` |
| Surface energy balance of a thin sheet (floating or raised) | linearised balance, values [recall] | `reef_shade_cloth_heat_path.py` |
| Bulk aerodynamic evaporation, and covers on reservoirs | Martinez-Alvarez et al. (reservoir covers) | `reef_cover_evaporation_penalty.py` |
| Wind and evaporation under screens | screenhouse sonic anemometry; Moller et al. 2004 | `reef_cover_wind_share.py` |

What the field has not settled: wind and humidity under a reef-scale mesh measured on a reef, multi-week shading, and differences between species.

## 2. Blue energy (salinity gradient)
| Field model | Source named in the waves | Used in |
|---|---|---|
| Reverse electrodialysis: Nernst potential and ohmic cell pair | Veerman et al. 2009 | `blue_energy_membrane_limit.py` |
| Laminar slit flow and the pumping trade-off | Hagen-Poiseuille; Veerman et al. 2009 | `blue_energy_net_power.py` |
| Single-nanopore against scaled-up arrays | search results (arXiv 2606.17012): arrays lose about three orders of magnitude | `blue_energy_membrane_limit.py` |

What the field reports: 1-2.5 W/m^2 in stacks. The waves' ceiling is 7-11 W/m^2 after pumping.

## 3. Microplastic removal
| Field model | Source named in the waves | Used in |
|---|---|---|
| Filtration energy (pressure drop times volume) and towed-net drag | Lebreton et al. 2018 (Sci. Rep. 8, 4666) for the patch load | `microplastic_filter_energy.py` |
| Mass concentrations upstream, in rivers and treatment plants | search results (ug/L measurements) | `microplastic_upstream_mass.py` |
| River emission model and interception by booms | Meijer et al. 2021; Blettler et al. 2023; Helinski et al. 2021 review | `river_boom_interception.py` |

What the field has not settled: the mass shares of items that booms can hold.

## Legacy code
`Research_Blue_Energy_Potential.py`, `Research_Microplastic_Cleanup.py` and `Research_Radiative_Cooling_Sim.py` carry typed values (1000 W/m^2, 99 %, about 12 degC). They are LEGACY_UNREVIEWED and are not field models.
