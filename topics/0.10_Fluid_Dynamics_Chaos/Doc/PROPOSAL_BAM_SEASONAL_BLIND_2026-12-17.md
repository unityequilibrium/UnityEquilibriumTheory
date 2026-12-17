# Question brief: does the BAM swing faster in winter, by the amount forcing alone says? (draft, 2026-12-17)

Owner chose target (a) and "ต่อเลย". Aim: a BLIND_PREDICTION card (STANDARD section 4, 16.2). Written by
Claude Opus 5.5. No data opened. No card yet: one input (A3/B3 below) is still open.

**A1 Question.** T054 (L2) gave the annual-mean BAM natural frequency from forcing alone,
omega0^2 = sigma_E/tau_b. Does the same relation predict, before the data are opened, how much omega0^2
changes between Southern Hemisphere winter (JJA) and summer (DJF)? Claim to be registered at L0:
C_BAM_SEASONAL_FREQUENCY.

**A2 Field map.** LITERATURE_MAP_ROUTE_PINNING_2026-12-16.md (sections 5-6), PROPOSAL_BAM_PERIOD_2026-12-16.md,
plus three searches on 2026-12-17 (seasonal BAM, intraseasonal eddy periodicity, NH and seasonal BAM).
Found: a 20-30 day or 25-30 day peak (Thompson and Barnes 2014; Herman 2015 abstract and passage: BAM
frequencies 0.03-0.04 per day in Southern Ocean heat fluxes). **Not found: any seasonal value of the BAM
frequency or of alpha mu.** Caveat: the Thompson and Barnes 2014 full text was not opened (paywall) and
may contain a seasonal breakdown; the AI has a vague memory that they call the periodicity robust across
seasons. That must be checked before the card, and if they give seasonal numbers the card is not blind.

**A3 Mapping, and who chose it.** The oscillator form is AI_FROM_FIELD (Moon et al. 2021 eq. 51, RC5).
omega0^2 = sigma_E/tau_b is the store-law reading, already confronted in T054. **Open:** the seasonal
sigma_E must come from a seasonal radiative-equilibrium profile (eddy-free), not from the observed state,
which the eddies have already adjusted. Held-Suarez has no seasons. A published seasonal equilibrium
profile, or a radiative-convective calculation with the seasonal insolation, is needed. Choosing one is an
AI choice unless it is a field benchmark; this is the step that blocks the card.

**B1 Already answered?** Not as far as found (see A2 caveat).

**B2 Rival.** The field's oscillator with constants fitted once (Thompson and Barnes) predicts no seasonal
change unless refitted per season; the field has no forcing-only rule for how alpha mu should move.
The null rival is therefore "the same alpha mu in both seasons".

**B3 Discrimination forecast (words, no number yet).** sigma_E scales with the equilibrium meridional
contrast over the static stability. In SH winter the equilibrium contrast is larger (polar night), so
omega0^2 should be larger in winter by roughly the ratio of equilibrium contrasts, if tau_b is the same
in both seasons. Whether this beats the null depends on how well alpha mu can be fitted from one season of
data per year (about 90 days against a 25-day period): the fit uncertainty must be estimated before the
card, from the method alone, without looking at the result.

**B4 Data shape.** ERA5 (or JRA-55) daily zonal-mean eddy kinetic energy or eddy heat flux, 20-70 S,
1979 onward: one time series per day, about 16,000 days, split into JJA and DJF. This needs a download
(size to be stated before asking). Method fixed before opening: TB's fit of the damped oscillator to the
lag autocorrelation of the BAM index, done per season over all years.

**B5 Independence.** No constant is fitted on the data used for the test; tau_b and the Eady coefficient
stay as in T054; the only seasonal input is the radiative-equilibrium profile.

**C Outcomes.** PASS (winter/summer ratio of fitted alpha mu within the band set from the forecast and the
method error): the forcing-only relation follows the seasons, a measured gain over a fit-per-season.
FAIL: the relation holds only for the annual mean; the cause would be the mapping (seasonal tau_b or
stability not captured), not the core store law (T054 stands). INCONCLUSIVE: the fit error per season is too
large to separate the forecast from the null.

**Next steps before any card:** (1) check the Thompson and Barnes 2014 text for seasonal numbers; (2) find a
field source for a seasonal radiative-equilibrium profile; (3) estimate the per-season fit error from the
method; (4) compute and commit the forecast; (5) card, author approval, download request.
