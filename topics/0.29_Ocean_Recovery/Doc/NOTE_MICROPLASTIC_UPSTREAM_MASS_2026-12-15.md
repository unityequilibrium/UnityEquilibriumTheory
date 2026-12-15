# Correction: upstream microplastic is not much more concentrated by mass (2026-12-15)

Question: using mass-based measurements (pyrolysis GC-MS), how far above the garbage patch's 5 mg/m^3 do upstream sources sit, and does that make filtering pay?

Script: `Code/03_Research/microplastic_upstream_mass.py`. Sandbox, no claim. Not UET-distinct.

## Correction to the previous wave
`NOTE_MICROPLASTIC_FILTER_ENERGY_2026-12-15.md` concluded that "the lever is upstream" because sources there would be 3-714 times more concentrated. That was an AI inference, made without checking the data. Mass data show it was wrong in its reason. The conclusion survives only for a different reason: sewage and drinking water are pumped and filtered anyway, so catching their plastic costs almost no extra energy.

## Mass data (from search; 1 ug/L = 1 mg/m^3)
| Source | mg/m^3 | x patch |
|---|---|---|
| Ob River (>100 um) | 0.47-2.96 | 0.09-0.59 |
| treatment plant inflow (two plants) | 11.28-26.23 | 2.3-5.2 |
| treatment plant outflow | 0.71-1.75 | 0.14-0.35 |
| effluent, TED-GC/MS (another method) | 6.5-51.8 | 1.3-10.4 |
| raw drinking water | 9.63-50.6 | 1.9-10.1 |

## Results
- Break-even with the plastic's own energy, if the water had to be moved for this purpose alone:
  - towed coarse net: needs 14.4 mg/m^3, reached only at the high end of sewage inflow, TED effluent and raw drinking water;
  - pumped fine mesh: needs 357 mg/m^3, reached by no source;
  - membrane: needs 3571 mg/m^3, reached by no source.
- A pumped fine mesh at each source's high end costs 7-204 times the plastic's own energy.
- Microplastic is too dilute to filter for its own sake anywhere measured. Where it is caught, it is caught as a by-product of treatment that already happens. The two plants here remove 93 % (0.933 and 0.937 from the figures).
- Catching plastic before it breaks into microplastic (river macroplastic, at much higher mass per piece) is the field's other route. This wave does not size it.

## Caveat
Size cutoffs differ: the patch figure counts pieces of 0.05-0.5 cm, the Ob figure pieces above 100 um, and the plant figures much smaller particles. The ratios are order-of-magnitude only.

## Checks
- The unit identity holds.
- The plants' quoted 93 % is reproduced from inflow and outflow.
- Energy per kg scales exactly as 1/c.
