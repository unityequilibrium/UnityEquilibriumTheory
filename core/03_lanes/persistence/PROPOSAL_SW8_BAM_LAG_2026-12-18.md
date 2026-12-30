# Question brief: the measured BAM lag between gradient and heat flux (SW8)

Written 2026-12-18 by Claude Opus 5.5, **committed before the owner reads Thompson and Barnes 2014**. The owner
chose "I'll open TB 2014". No card yet: a card follows only if the paper shows a usable lag (item B4).

**A1. Question.** Is the measured lag from the gradient peak to the eddy heat-flux peak in the Southern
Hemisphere BAM nearer the store law's placement (damping on the storms) or the field's (damping on the
gradient)? Claim C_SW8_DAMPING_SPLIT_LAG.

**A2. Field map.** Thompson and Barnes 2014 (Science 343, 641) stochastic oscillator; Moon, Manucharyan and
Dijkstra 2021 (eqs. 34-35, 51); Thompson and Woodworth 2014 (BAM definition); Novak et al. 2017 and
Marcheggiani et al. 2022 (predator-prey loop, North Atlantic).

**A3. Mapping and who chose it.** Gradient = lower-tropospheric meridional temperature gradient or Eady
baroclinicity averaged over the storm-track latitudes; storms = eddy heat flux (850 hPa or column).
AI_FROM_FIELD: it is Thompson and Barnes's own pair. The store-law addition is only the damping split
(radiation alone on the gradient, tau_b from Held-Suarez 40 d).

**B1. Has the field answered it?** Their model fits r and puts all damping on the gradient; the AI does not
know whether they report the lag or compare it with their model. If they report it and their model already
matches it, record "the field's placement is confirmed" (a FAIL for SW8), not a pass for UET.

**B2. Rival.** Same oscillator, damping on the gradient: lag 11.7 d (range 8.5-17.7 d over the AI's noise
and constants). Store law: 5.8 d (3.7-6.9 d). Both from SW8, constants fixed above.

**B3. Discrimination forecast.** The ranges are 1.6 d apart at their nearest edges. A lag read off a figure
with daily resolution has an error of about 1 day. Discrimination is possible only if the measured value
falls outside 6.9-8.5 d and is read to about 1 d.

**B4. Data shape (to be told by the owner; digits not yet seen).** Look for a lag-correlation or
lag-regression panel that pairs the BAM or eddy heat flux with the temperature gradient or baroclinicity,
with lag in days on the horizontal axis. Report only: which two quantities, the sign convention of the lag
axis, and whether the gradient peak and the flux peak can be read in days. If only eddy kinetic energy is
paired with the gradient (not heat flux), say so: kinetic energy lags heat flux by a further 1-3 days
[AI memory], which would blur the test.

**B5. Independence.** SW8 used frequency and decay from Thompson and Barnes and tau_b from Held-Suarez; the
lag itself was never used. The test is independent of the fit only if the lag was not part of their fit.

**C. Lag definition and criteria (fixed now).**
- Lag = time from the gradient's maximum to the heat flux's maximum, positive when the flux comes later.
  Equivalently the positive tau at which corr(gradient(t), flux(t + tau)) peaks.
- PASS (store-law placement favoured): measured lag in 3.7-6.9 d.
- FAIL (field placement favoured): measured lag in 8.5-17.7 d.
- INCONCLUSIVE: lag in 6.9-8.5 d, outside both ranges, not readable to about 1 d, or only kinetic energy
  instead of heat flux.
- What a FAIL would hit: the store-law split (radiation alone restores the gradient), not the frequency
  rule, which T054 already confronted. What a PASS would mean: the fast damping is the storms' own, as the
  store law says; still a constraint, not a blind prediction, because the paper exists.

Approval: the author approves any card built from this brief in chat, before its run.

## Addendum 2026-12-19: T056, the ERA5 route (written before any download)

The owner had not read the figure and chose "เตรียมแผนดาวน์โหลด ERA5", then "ร่างการ์ด T056 ไว้ก่อนเลย".
Same question, rival and criteria as above; the data source is ERA5 instead of the paper's figure.
- B4 data shape: about 16,400 daily values of two indices (45 years), from 45 local NetCDF files (one per year) of
  6-hourly fields (two variables each). Nothing has been downloaded or seen.
- B3 discrimination forecast, from 45 synthetic years of the SW8 pair: field placement recovered at
  11.3-12.6 d with uncertainty 0.8-0.9 d; store-law placement at 5.6-5.8 d with 0.2 d. Both resolvable.
- Method fixed in t056_era5_bam_lag.py (bands, level, anomalies, lag search, year bootstrap).
- Extra INCONCLUSIVE: peak correlation not positive.
- AI choices: bands, level, grid, harmonics, daily means of 6-hourly fields.

## Amendment 2026-12-20: T056 request packaging (before any value is read)

The CDS queue held each yearly request about 2 hours (1979-1982 arrived in 6.5 h; 41 years left would take 3-4 days).
The owner chose "ขอทีละ 5 ปี". Years 1983-2023 are requested in packages of up to 5 years. Dataset, variables, level,
times, area, grid and years are unchanged. The loader (`daily_by_year`) cuts each file into calendar years, so the
whole-year bootstrap, the method and every criterion stay as approved. Only the file structure of 1979 was opened
(variable names and sizes); no index or lag value has been computed. Recorded by Claude Opus 5.5.

Outcome the same day: CDS refused 5-, 3- and 2-year packages ("cost limits exceeded: your request is too large").
All years stay one request per year, as first fixed. The calendar-year loader is kept; for one-year files it gives the
same series as before.

## Outcome 2026-12-30: T056 INCONCLUSIVE

One run on ERA5 1979-2023. Lag 2.30 d (year-bootstrap half-width 0.07 d), peak correlation 0.13. The store law gave 3.7-6.9 d and
the field placement 8.5-17.7 d: **neither predicted the measured lag**. Not a PASS and not the card's FAIL. Cause not known; untested
possibilities are that the fixed band indices do not isolate the annular mode, or that the linear pair does not describe these
fields. Nothing is changed after seeing the number. A new attempt would need a new claim that says something else. Claude Sonnet 5.6.
