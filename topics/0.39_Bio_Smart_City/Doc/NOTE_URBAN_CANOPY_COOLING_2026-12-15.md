# How much canopy the legacy 2.8 degC city cooling would need (2026-12-15)

Question: using the field's measured cooling per 10 % of canopy, and separately the energy that trees can evaporate into a ventilated city boundary layer, how much canopy does the legacy profile's 2.8 degC require?

Script: `Code/03_Research/urban_canopy_cooling.py`. Sandbox, no claim. Not UET-distinct: urban canopy energy balance and published scalings. Flux, wind and mixing depth are [recall]; city length 10 km is an AI choice. The 2.8 degC and 68 % waste-conversion figures are LEGACY_UNREVIEWED.

## Results
| Scaling (search results) | Per +10 % canopy | Canopy increase needed for 2.8 degC |
|---|---|---|
| Global meta-analysis (WRI summary) | 0.3 degC | +93 points |
| Athens model | 0.5 degC | +56 points |
| Phoenix model (arid) | 1.4 degC | +20 points |

- City-mean air cooling from evaporation into the mixed layer: 0.03-0.33 degC at 20 % canopy, 0.06-0.67 degC at 40 %.
- 2.8 degC city-mean would need a canopy fraction of 1.68 even with the most favourable values, which is impossible.

## Reading
- 2.8 degC is a street-level value. Under shade, in an arid city, with high canopy gains, it is plausible. As a city-wide air temperature it is not: the evaporated energy is spread through a deep, ventilated layer of air.
- Ziter et al. find the cooling is nonlinear and strongest above about 40 % canopy. Local blocks can therefore beat the averages above.
- The AI guess before the run was partly WRONG. It expected +60 to +90 points for every scaling, but the arid Phoenix scaling needs only +20. The energy route matched.

## Checks
- Cooling is linear in canopy.
- The inverse canopy fraction returns 2.8 degC.

## Limits
- The mixed-layer route ignores shade on surfaces and night-time effects.
- The published per-10 % values mix air and pedestrian-level measures.
