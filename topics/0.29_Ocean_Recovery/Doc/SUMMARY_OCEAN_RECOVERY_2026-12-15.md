# Topic 0.29 summary: cooling, blue energy and microplastics against the physics (2026-12-15)

This closes the 0.29 series of 2026-12-13 to 2026-12-15. The legacy topic made three claims, all typed into code and all LEGACY_UNREVIEWED:
- passive radiative cooling lowers a sea zone by about 12 degC;
- graphene nanopores give 1000 W/m^2 of salinity-gradient power;
- a graphene aerogel catches 99 % of microplastics per pass.

None of the waves uses a UET equation. All of them are Not UET-distinct: they are energy, heat and mass budgets of the field's own models.

## The series
| Wave | Question | Result |
|---|---|---|
| radiative_cooling_budget (12-13) | can radiative cooling give 12 K | ceiling 148 W/m^2; 2.5-5.0 K in a closed steady state; the 12 K implies 11 cm of water |
| reef_cooling_residence | does tidal flushing carry the cooling away | 0.16-0.97 K at 2 m for real residence times; shading is worth twice radiative cooling |
| reef_shade_light_window | does shade starve the coral | no, at 2 m: light runs short only above 84 % shade, while 1 K needs 52 % |
| reef_shade_cloth_heat_path | where the blocked light goes | a floating black cloth removes 7 % of the heat; floating needs reflectance of at least 0.51, raised works in any colour |
| reef_cover_evaporation_penalty | evaporation the cover takes away | the best cloth tolerates a direct evaporation cut of 0.38-0.71; at reservoir values no cloth reaches 1 K |
| reef_cover_wind_share | wind under a raised screen | raised reflective screen 0.4-1.3 K; floating covers worse; floating black warms the reef |
| blue_energy_membrane_limit | power per m^2 of membrane | river-side resistance caps it at 1.2-8.7 W/m^2, matching the field's 1-2.5 with no fitting |
| blue_energy_net_power | after pumping | best gap 26-54 um, 7-11 W/m^2 net; below 20 um pumping exceeds output |
| microplastic_filter_energy | energy per kg filtered at sea | 2.9x the plastic's own energy (towed net) to 714x (membrane); one patch sweep 68 years |
| microplastic_upstream_mass | is upstream more concentrated | correction: 0.09-10x the patch by mass, not 3-714x |
| river_boom_interception | booms before fragmentation | about 30 % of world river plastic per boom line, capped by item type |

## Answers
1. **Cooling.** About 1 K, not 12. A raised, reflective screen over a reef where the water stays about a day gives 0.4-1.3 K, with the 1 degC margin only at the favourable end. Radiative coatings are the weaker lever, and shading is the stronger one. Floating covers are worse, and a floating black cover warms the water.
2. **Blue energy.** About 7-11 W/m^2 at the ideal ceiling, not 1000. The field reaches 1-2.5 W/m^2. The limit is the river water's resistance, which pore design does not change.
3. **Microplastics.** Filtering microplastic for its own sake costs 3-700 times the plastic's energy wherever it has been measured. Where it is removed today, it is removed as a by-product of water treatment that already pumps the water (93 % at the two plants found). The physical lever is upstream and passive: booms that catch macroplastic before it fragments. Their ceiling of about 30 % is set by which items they can hold.

## AI errors recorded in the series
- The reef first run gave 10.6 K at a 10-day residence until an air-exchange cap was added.
- The microplastic wave gave a wrong reason (upstream is more concentrated). The next wave corrected it from mass data, and its conclusion stands for another reason.
- The 0.29 log worried that shade would starve the coral. That turned out false at 2 m.

## Open
- Wind and humidity under a reef-scale mesh, measured on a reef rather than in a screenhouse.
- Multi-week shading effects and species differences.
- Item mass shares behind boom retention.
- Many values are [recall] and marked in each note: seawater properties, latent heat flux, heat-transfer coefficients, conductivities, pressure drops.
