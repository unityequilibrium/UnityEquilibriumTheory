# Whole-trip wear of the front at 0.01 c (2026-12-15)

Question: scaling the field's published erosion for a 0.2 c probe down to 0.01 c, how deep do interstellar dust and gas wear the front over the whole path to alpha Centauri, and what matters besides erosion?

Script: `Code/03_Research/trip_erosion_at_001c.py`. Sandbox, no claim. Not UET-distinct: Hoang, Lazarian, Burkhart and Loeb (2017, ApJ) scaled in speed.

## Inputs (search)
- At 0.2 c, dust erodes about 0.5 mm per hydrogen column of 3e17 cm^-2.
- The column to alpha Centauri is about 2e18 cm^-2.
- Gas damages quartz to about 0.1 mm, much less for graphite.

## Results
- Dust over the whole trip:
  - at 0.2 c: 3.33 mm;
  - at 0.01 c: 8.3 um if crater volume scales with energy (v^2), 167 um under the generous momentum scaling (v).
- Either way, the wear is far below the 5 cm to 1 m sheet spacings that the earlier wave found for single large grains. The rain of small grains is not the design driver at 0.01 c.
- Gas: a proton at 0.01 c carries 46.9 keV. It stops inside the surface and stays. The trip dose of 2e18 cm^-2 is 2-20 times the blistering range of 1e17-1e18 [recall, unverified]. That range is reached after 22-218 of the 437 years.
- So the front's likely failure over the trip is hydrogen blistering and flaking of the surface layer, not erosion. A thin sacrificial or porous layer that lets hydrogen escape is the field's usual answer [recall].
- The AI guess before the run (tens of um of dust wear; gas dose at or above blistering) matched.

## Checks
- The zero-power scaling returns the column-scaled 0.2 c value exactly.
- The non-relativistic proton energy at 0.2 c is 18.77 MeV against 19.35 MeV relativistic, a 3 % difference. At 0.01 c the difference is negligible.

## Limits
- The speed scaling of grain damage is unknown, so the range is bracketed, not fitted.
- The blistering threshold depends on material and temperature.
