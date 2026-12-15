# Ground detached growth as the rival to orbit (2026-12-15)

Question: during terrestrial detached Bridgman growth, how much of the capillary pressure scale that holds the gap does the shrinking hydrostatic head use up, and does the field's ground result match the flight result?

Script: `Code/03_Research/ground_detached_pressure.py` (imports the previous wave's constants). Sandbox, no claim. Not UET-distinct: Young-Laplace meniscus balance, after Duffar et al. Material values are [recall]; the 5 cm melt is an AI choice.

## Results
- Head drift over a 5 cm melt at 1 g is 2747 Pa. Against the capillary scale sigma/e:
  - 0.046 of the scale for a 10 um gap (60 kPa);
  - 0.137 for a 30 um gap (20 kPa);
  - 0.229 for a 50 um gap (12 kPa).
- In orbit the same ratios are 5e-8 to 2e-7.
- The drift equals the capillary scale of a 50 um gap only for a melt 22 cm tall.
- Field defect reductions (search results):
  - ground detached Ge and Ge-Si: about 100x lower etch-pit density than wall-contact growth (NASA);
  - flight detached Ge: about 10x fewer dislocations (Croll et al.).

## Reading
- On the ground, the gas pressure has to track a drift of a few to twenty-odd percent of the capillary scale. The field does this with a regulated gas supply or an adjustable closed ampoule, and reports terrestrial detachment as frequently successful.
- The ground-detached defect reduction is at least as large as the flight one.
- So for this route, orbit buys convenience (no pressure tracking), not a crystal that the ground cannot make. The legacy claim of an orbital defect advantage is not supported as stated.
- The AI guess before the run (5-25 % of the scale; orbit's edge is that control is not needed) matched.

## Limits
- sigma/e is the scale, not the stable window. The field says the window is narrow and set by wetting angles, and its actual width was not found in the search.
- The two defect figures use different measures (etch pits against synchrotron topography) and materials, so "at least as large" is a rough comparison.

## Checks
- Drift is linear in melt height, exactly.
- The capillary scale times the gap returns sigma.
