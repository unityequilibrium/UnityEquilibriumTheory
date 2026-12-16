# Living columns die like trees: column count against mortality (2026-12-15)

Question: with measured urban tree mortality, what is the chance that a floor on living trunks loses more columns than it can spare before replacements grow, and how many columns make that chance small?

Script: `Code/03_Research/living_column_mortality.py`. Sandbox, no claim. Not UET-distinct: binomial reliability with field mortality.

## Inputs
- Street-tree mortality is 3.5-5.1 %/yr (Roman and Scatena 2011, cited by Hilbert et al. 2019). It includes young plantings, so it is pessimistic for established trees.
- Regrowth time is 8-21 years (earlier wave). The design factor is 3 and the minimum allowed is 1.5 (AI choice), so up to half the columns may be lost.
- Deaths are taken as independent, and the load is taken as spreading evenly.

## Results
- A single column survives 50 years with probability 0.168 (3.5 %/yr) or 0.073 (5.1 %/yr).
- Chance of losing more than half the columns inside one regrowth window:

| N | m 3.5 %, 8 y | m 3.5 %, 21 y | m 5.1 %, 8 y | m 5.1 %, 21 y |
|---|---|---|---|---|
| 4 | 0.050 | 0.354 | 0.119 | 0.593 |
| 8 | 0.026 | 0.423 | 0.097 | 0.742 |
| 16 | 0.007 | 0.488 | 0.059 | 0.874 |
| 24 | 0.002 | 0.525 | 0.035 | 0.933 |

## Reading
- The AI guess before the run was WRONG about the remedy. It expected that 8-12 columns would make failure rare.
- More columns help only while the chance p that one tree dies inside the window is below the spare fraction of one half. At 21 years p is 0.53-0.67, above one half, so adding columns makes failure more certain. At 8 years p is 0.25-0.34, so they help, but slowly.
- p reaches one half after 13.5-19.5 years, so a regrowth time shorter than about 13 years is the real requirement.
- The lever is the regrowth time, or a non-living backup that carries the floor while a replacement grows. The real Baubotanik projects found by search point the same way: the Plane Tree Cube (2012) used screwed inosculation joints, and a willow tower was designed to tolerate 30 % tree losses.

## Checks
- The binomial sums to 1.000000000000.
- Zero mortality gives zero failure.
- Four columns may lose two.

## Limits
- Correlated deaths (one storm, one disease) make it worse.
- A corner column carries more than an even share.
- Established-tree mortality is lower than the cohort figures used here.
