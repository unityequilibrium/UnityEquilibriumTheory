# The evaporation a cover takes away (2026-12-15)

Question: once a cover's suppression of evaporation is counted, does any shade cloth still hold reef water 1 degC cooler at a 22 h residence?

Script: `Code/03_Research/reef_cover_evaporation_penalty.py`. Sandbox, no claim. Not UET-distinct: the bulk evaporation formula and the reservoir-cover literature.

## Physics
A cover cuts evaporation for two reasons:
- The water under it is cooler. That is already inside the earlier air-exchange cap.
- The cover itself slows the wind and traps humid air. Only this direct share d is a new heat source, of size d x LE.

Reservoir studies measure the total cut:
- about 85 % (Spain) and 90 % (Australia) under suspended shade cloth;
- about 70-80 % under floating disks (ETH field study).

These totals are an upper bound on d. Splitting them needs the wind under the cover, which is not known, so d is not guessed. The script reports d*, the direct share at which the cooling just falls to 1 K.

## Results (22 h, 2 m; 1 K needs 103.3 W/m^2 net)
Tolerable direct share d* at a latent heat flux (LE) of 80 / 120 / 150 W/m^2 [recall]:

| Cloth, 80 % blocking | floating | raised |
|---|---|---|
| black | never | 0.36 / 0.24 / 0.19 |
| white mesh | 0.22 / 0.15 / 0.12 | 0.62 / 0.41 / 0.33 |
| aluminised | 0.71 / 0.47 / 0.38 | 0.71 / 0.47 / 0.38 |

If d equalled the measured totals (LE 120):
- No cloth reaches 1 K. The best are aluminised (-0.68 K floating, -0.53 K raised).
- A floating black cloth warms the water by +0.73 K.

## Reading
- The AI guess before the run (a penalty of order 100 W/m^2 near the reservoir totals) matched.
- The cooling answer of the last two waves holds only if the cover's direct cut of evaporation is small: below about 0.4-0.5 for the best cloth, and below about 0.15 for a floating white mesh.
- The deciding unknown is now the wind and humidity under an open, porous reef mesh. Reservoir covers are dense and sit over calm fresh water, so their totals are an upper bound and not the reef value.

## Checks
- The bisection gives 103.28 W/m^2 against the previous wave's 103.
- d* is exactly 0 where the cloth alone just meets the need.
- Halving LE doubles d* exactly.
