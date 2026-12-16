# Living columns with established-tree mortality (2026-12-15)

Question: if the column trees die at the rate of established, healthy trees rather than new plantings, does adding columns become the remedy again, and how many are needed?

Script: `Code/03_Research/living_column_mature_mortality.py`. Sandbox, no claim. Not UET-distinct.

## Field mortality (search; Hilbert et al. 2019 review)
| Population | Annual mortality |
|---|---|
| mature forest canopy | 1-3 % |
| stable, healthy urban trees (Syracuse; Nowak et al. 2004) | 1.4 % |
| street trees overall (Oakland, Philadelphia) | about 3.7 %, highest in small trees |
| trees above 77 cm diameter (Syracuse) | 5.4 % (a U-shaped curve) |

The columns sized in the earlier wave are 17-21 cm across, far from the 77 cm band.

## Results
- Regrowth time at which one tree's death chance p reaches one half: 69 y (1 %), 49 y (1.4 %), 22.8 y (3 %), 12.5 y (5.4 %).
- Failure chance per regrowth window (more than half the columns lost):

| m, tau | N 4 | N 8 | N 16 | N 24 |
|---|---|---|---|---|
| 1.0 %, 21 y | 2.4e-2 | 8.3e-3 | 1.0e-3 | 1.3e-4 |
| 1.4 %, 21 y | 5.4e-2 | 3.0e-2 | 8.9e-3 | 2.7e-3 |
| 1.4 %, 8 y | 4.5e-3 | 5.9e-4 | 1.0e-5 | 1.8e-7 |
| 3.0 %, 21 y | 0.27 | 0.30 | 0.32 | 0.32 |

## Reading
- With established-tree mortality (1-1.4 %), adding columns works again. About 16 columns bring the failure chance per 21-year window below 1 %. With an 8-year regrowth, 8 columns are enough.
- At 3 %, a 21-year window sits just under the half-chance line (p = 0.47), so columns barely help. The rule from the previous wave holds.
- So the design question becomes which mortality the columns will actually have. That depends on species, site and care, and these field numbers cannot settle it for a given house.
- The AI guess before the run (8-16 columns below 1 %) matched only at its upper end: 16 columns, not 8, at the 21-year window.

## Checks
- p equals 0.500000000000 at the half window for both ends of m.
- At p = 0.5 and N = 400 the failure chance is 0.48, just under one half, as symmetry requires.
