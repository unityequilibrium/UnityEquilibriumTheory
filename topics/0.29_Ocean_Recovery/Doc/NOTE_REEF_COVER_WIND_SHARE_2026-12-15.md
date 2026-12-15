# Wind under a raised screen and the evaporation it cuts (2026-12-15)

Question: with the wind under a raised shade screen taken from agricultural screenhouses, is the cover's direct cut of evaporation d below the tolerable share d* from the previous wave?

Script: `Code/03_Research/reef_cover_wind_share.py`. Sandbox, no claim. Not UET-distinct.

## Inputs (from search)
- Wind under a 50-mesh pepper screenhouse is about 25 % of ambient (upper region, sonic anemometer). A large banana screenhouse showed a reduction of about 35 % (lecture summary, lower weight).
- So u = 0.25-0.65 and d = 1 - u = 0.35-0.75 for a raised screen. A floating cover keeps the reservoir totals, d = 0.70-0.80.
- Named corrections, not sized: trapped humid air raises d; the free-convection floor at low wind lowers it.

## Results: steady cooling at 22 h and 2 m, from the low-d end to the high-d end
| Cloth, 80 % blocking | LE 80 | LE 120 | LE 150 |
|---|---|---|---|
| raised aluminised | 1.28 to 0.97 K | 1.14 to 0.68 K | 1.04 to 0.46 K |
| raised white mesh | 1.21 to 0.90 K | 1.07 to 0.61 K | 0.97 to 0.39 K |
| raised black | 1.01 to 0.70 K | 0.87 to 0.41 K | 0.77 to 0.19 K |
| floating aluminised | 1.01 to 0.93 K | 0.74 to 0.62 K | 0.53 to 0.39 K |
| floating white mesh | 0.63 to 0.55 K | 0.36 to 0.24 K | 0.16 to 0.01 K |
| floating black | warms 0.40-0.48 K | warms 0.67-0.79 K | warms 0.87-1.02 K |

## Reading
- The answer to topic 0.29's cooling question after five waves: a raised, reflective screen over a reef where the water stays about a day cools it by roughly 0.4-1.3 K. The 1 degC margin is reached only where the screen keeps most of the wind and evaporation is moderate.
- A floating cover is worse in every colour, and a floating black cover warms the reef.
- The AI guess written before the run (raised reflective just inside d* at the low end and outside at the high end; floating white fails) matched.

## Limits
- Screenhouse wind values are not reef data. A reef cover of hundreds of metres has more fetch, so the wind inside may fall further.
- The latent heat flux LE is [recall].
- Shading is one tool among several. These numbers say nothing about cost or ecology over months.

## Checks
- d = 0 returns the cloth-only drop exactly (1.5492 K).
- d = d* gives exactly 1.000000 K.
- u = 1 gives d = 0.
