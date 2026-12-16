# Living columns against a pest that takes a whole species (2026-12-15)

Question: if a pest or disease can kill every tree of one species at once, how many species must the columns be spread over so that such an event leaves the floor standing?

Script: `Code/03_Research/living_column_common_cause.py`. Sandbox, no claim. Not UET-distinct: binomial reliability with a common-cause term.

## Physics
A common-cause event (Dutch elm disease, emerald ash borer) breaks the independence of the last two waves. With s species sharing N columns, a wipeout removes N/s columns at once, and background deaths then take their share of the rest.

## Results (N = 16, background 1.4 %/yr, 21-year window, p = 0.256; failure from independent deaths alone 8.9e-3)
Failure chance given one species is wiped out inside the window:

| Species | Share of one species | Failure given wipeout |
|---|---|---|
| 1 | 100 % | 1.000 |
| 2 | 50 % | 0.906 |
| 4 | 25 % | 0.171 |
| 8 | 12.5 % | 0.043 |
| 16 | 6.2 % | 0.020 |

- Event rates are not known, so lambda is not guessed. At illustrative (not field) rates of 1e-3 and 1e-2 per year, a one-species house fails in 3-20 % of windows. Eight species keep it near the independent-only 1 %.
- About eight species (a share of 12.5 % each) are needed. This is close to the field's guideline of no more than 10 % of one species (Santamour 1990) [recall, unverified].
- The AI guess before the run ("about four species bring it below 10 %") was too optimistic: four species give 17 %.

## Checks
- With one column per species, the function equals a direct binomial sum to 12 digits.
- With no background deaths, failure is exactly 1 for one species and exactly 0 for two or four.

## Limits
- One wipeout per window, and species are taken as independent. Pests that attack a whole genus or family make the needed diversity larger.
