# The legacy 0.35 %/yr degradation against field rates (2026-12-15)

Question: over 25 and 30 years, how much lifetime energy and end-of-life power does a 0.35 %/yr loss keep, compared with the field's measured medians, and what does that imply for a cell type with no outdoor record?

Script: `Code/degradation_lifetime_energy.py`. Sandbox, no claim. Not UET-distinct: constant-rate degradation (Jordan and Kurtz). The 0.35 %/yr and 29.8 % figures are LEGACY_UNREVIEWED.

## Results (25 years)
| Rate | Source | Lifetime energy | End power |
|---|---|---|---|
| 0.35 %/yr | legacy "UV" | 95.9 % | 91.6 % |
| 0.48 %/yr | NREL, cool climates | 94.4 % | 88.7 % |
| 0.50 %/yr | c-Si median, Jordan and Kurtz | 94.2 % | 88.2 % |
| 0.88 %/yr | NREL, hot climates | 90.1 % | 80.2 % |
| 0.94 %/yr | later meta-analysis, median | 89.5 % | 79.0 % |
| 1.10 %/yr | later meta-analysis, mean | 87.8 % | 75.8 % |

- The legacy rate gives 1.6-9.2 % more 25-year energy than these field values.
- Over 30 years the end power is 90.0 % for the legacy rate against 71.8-86.6 % for the field values.

## Reading
- 0.35 %/yr is better than every field median. It fits only the best crystalline silicon in cool climates.
- The legacy label "UV degradation" compares a single cause with total measured loss.
- No outdoor rate was found for perovskite or quantum-dot cells. For the "quantum" cells of this topic, the figure has no measured basis at all.
- The AI guess before the run (about 96 / 94 / 89 % energy; end power 92 against 79 %) matched.

## Checks
- Zero degradation keeps all energy.
- The year-by-year sum equals the geometric closed form to 12 digits.

## Limits
- Real degradation is often faster in the first years and not constant.
