# What the store law fixes that the field leaves free (2026-12-18, owner: "Back to core")

Written by Claude Opus 5.5. No calculation yet: physics in words first (author rule, 2026-11-30). Scan of the
store-law waves SW1-SW7, RC4 and T054.

## 1. What is already fixed and confirmed

SW1 step 4: with linear growth and an intake that does not depend on the resource level, the swing frequency
is omega0^2 = G(R0)/tau, the growth on the unconsumed resource times the refill rate, **free of the
consumer's self-limit**. T054 confirmed this for the SH annual BAM (L2). The field's oscillator (Moon et al.
2021; Pedlosky) has the same form, so the frequency alone is not a type-2 number.

## 2. Three candidates (AI choice; each said in words)

**(a) Phase lag between resource and consumer.** In the swing, the gradient peaks first and the storms peak
later. In the two-store law, how much later is fixed by three things: the swing frequency, the total damping,
and the refill time tau. Both the frequency and the damping are measured (Thompson and Barnes 2014); tau_b is
set by the radiative time, not fitted. So the law gives the lag from numbers the field has, plus one
external time. The field's one-variable BAM oscillator (Thompson and Barnes) has no lag at all, because it
has only the eddy variable; whether Moon's two-variable model fixes it the same way must be checked.
Extremes: no self-limit gives a quarter-cycle lag; strong self-limit gives a small lag.

**(b) Share of the damping that is the consumer's own.** The total damping of the swing is the refill rate
plus the consumer's self-limit. With tau_b known from outside, the self-limit is what is left. The law then
says the self-limit must be positive; if measured damping is below 1/(2 tau_b) the two-store reading fails
outright (the Mars check used this floor). This is a consistency bound, not a new number.

**(c) How the period moves when the forcing changes.** omega0^2 is proportional to the unconsumed growth, so
a trend in the eddy-free baroclinicity (from forcing alone) gives a trend in the period, with slope one in
log-log, whatever the consumer constants. Risk: the seasonal line showed that the storms partly make their
own gradient, so "forcing alone" may again not be clean.

## 3. AI recommendation

(a) is the strongest: it uses only quantities the field has measured plus the externally set tau_b, and the
field's standard one-variable oscillator says nothing about it. Before any derivation: check whether Thompson
and Barnes 2014 or Moon et al. 2021 already report the lag between baroclinicity and eddy energy, and
whether Moon's model fixes it.

## 4. Lag check (2026-12-18, owner: "Check the lag")

Read: Moon, Manucharyan and Dijkstra 2021 (arXiv 2102.04277, section III.2, eqs. 34-35) and Marcheggiani,
Ambaum and Messori 2022 (QJRMS, PMC9302984).
- **AI error in section 2(a):** the note said the Thompson-Barnes oscillator has only the eddy variable and
  so no lag. Wrong. Thompson and Barnes 2014 is already a two-variable model, as Moon et al. write it:
  d<vT>/dt = -alpha b + noise, db/dt = mu <vT> - b/r. A linear two-variable oscillator fixes the phase lag
  between b and <vT> from its own constants, so the field's model already gives a lag.
- Observed side: Novak et al. 2017 and Marcheggiani et al. 2022 show the predator-prey loop in data
  (baroclinicity builds past about 0.5 per day, heat flux shoots up and erodes it), with the nonlinear
  oscillator of Ambaum and Novak 2014. The lag is a known, observed feature.
- **Verdict on (a): B1 yes.** The lag alone is not a type-2 number.
- What is left (it is candidate (b)): Thompson-Barnes put all damping on the gradient (1/r, fitted) and
  none on the eddies. The store law puts 1/tau_b on the gradient, with tau_b fixed from outside, and the
  remainder on the eddies as their self-limit. For the same frequency and total damping, the two splits
  give different lags. So the testable question is one number: does the recovery time r that the field
  fits equal the external radiative restoring time? If yes, the store law and Thompson-Barnes agree. If r
  is shorter than the radiative time, the store law needs a positive eddy self-limit, and the lag tells
  how big it is. Not yet checked: the published r and the radiative time for the same layer.

## 5. Comparing r with the radiative time (2026-12-18, owner: "Compare r")

Numbers already in the repository (PROPOSAL_BAM_PERIOD_2026-12-16.md, T054):
- Thompson and Barnes 2014, as quoted by Moon et al. 2021: recovery time **r about 4 days**, alpha mu about
  0.05 per day squared. They put this damping on the gradient and call it "diabatic processes and vertical
  motions".
- Radiative restoring time used in T054: Held-Suarez **tau_a = 40 days**.
- So r is about ten times shorter than the radiative time. About 90 percent of the damping is not radiative.

What this means, in words:
- The total damping (about 0.25 per day) is measured. Both models agree on it and on the frequency.
- The question is **where the fast part sits**. Thompson and Barnes put it on the gradient (fast adjustment by
  vertical motion). The store law, with only radiation acting on the gradient (RC5 map: r = k/(gF),
  gamma = 1/tau_b), puts it on the storms as their self-limit.
- The two placements give the same frequency and decay but a different lag between gradient and heat flux.
  Rough guess only, not a result (linear free oscillation, period about 28 days): damping on the storms
  gives a lag near 5 days; damping on the gradient gives one near 9 days. The sign convention and the
  noise-driven lag-correlation shape are not checked.
- Extreme cases: if the radiative time were as short as r, both placements coincide; with no self-limit,
  the store law needs all damping from the gradient and fails the measured damping (0.25 per day versus
  0.025 per day from radiation alone).

This is a real discriminator between the field's placement and the store law's, using numbers the field has
published plus one measured lag. Next step (no download yet): find the observed lag between baroclinicity
and eddy heat flux in the BAM (Thompson and Barnes 2014 lag regressions; Thompson, Crow and Barnes 2017),
then write the physics brief before any calculation.

## 6. Search for the observed lag (2026-12-18, owner: "Find the lag")

Three paper searches, two papers read in passages (Moon et al. 2021; Marcheggiani et al. 2022). Result:
**no published lag value found in the texts the AI could read.**
- Thompson and Barnes 2014 (Science) is the natural source (lagged regressions of baroclinicity on the BAM
  index), but its full text is not licensed in the index; the AI did not read it and does not recall a
  number it can trust.
- Moon et al. 2021 reduce the pair to one second-order equation (eq. 51), which keeps frequency and decay
  but drops the lag, so they report none.
- Marcheggiani et al. 2022 and Novak et al. 2017 show the loop as a phase portrait for the North Atlantic
  storm track, not a hemispheric BAM lag in days.
- Side note: George, Manucharyan and Thompson 2021 find ocean-eddy kinetic energy lags heat flux by about
  10 days in a simulation; a different system, not usable here.

Ways forward:
1. Read Thompson and Barnes 2014 or Thompson and Woodworth 2014 (lag-regression figures); needs access the
   AI does not have here. The owner could open them.
2. Compute the lag from ERA5 daily fields (baroclinicity and 850 hPa eddy heat flux, 20-70 S); needs a
   download, so it needs the owner's permission (file, source and size stated first).
3. Before either: write the physics brief and turn the rough 5-day versus 9-day guess into a derived lag
   for the noise-driven pair (sign convention, lag-correlation peak), so the data cannot steer it.

## 7. Derived lags (SW8, 2026-12-18, owner: "Derive the lag")

uet_damping_split_lag.py, C_SW8_DAMPING_SPLIT_LAG (L1). Published frequency and decay; noise on the heat flux:
field placement 11.7 days (peak correlation 0.15), store-law placement 5.8 days (0.45). Over noise on the
gradient up to equal size, decay 0.15-0.35 per day and radiative time 20-80 days: 8.5-17.7 days versus
3.7-6.9 days; the ranges do not overlap. The rough guess in section 5 (9 versus 5 days) had the right order.
The measured lag decides; it is not read yet. Any card must fix the lag definition (sign, level, filtering)
before the data are opened.
