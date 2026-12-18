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

**Seasonal profile found (2026-12-17, owner: "Find the profile").** Hill, Bordoni and Mitchell 2020
(arXiv 2011.05966; J. Atmos. Sci.) explicitly simulate the latitude-by-latitude radiative-convective
equilibrium (RCE) of Earth under solsticial insolation, the eddy-free state this test needs. Their text:
the surface-to-200 hPa mean temperature "varies meridionally by roughly 25 K from the equator to the summer
pole and 75 K from the equator to the region of polar night". The Lindzen and Hou 1988 analytical profile
(heating maximum moved off the equator) captures that RCE well at low latitudes, with less curvature than
the RCE in the extratropics. For comparison the annual Held-Suarez profile used in T054 has 60 K.
- What this settles: a field source for the seasonal eddy-free contrast exists, so the mapping can be
  AI_FROM_FIELD rather than AI_GUESS.
- What it does not settle: (i) the midlatitude slope, not the equator-pole difference, enters sigma_E, and
  only a figure gives its shape; (ii) the static stability of the seasonal RCE (sigma_E is inversely
  proportional to N), which the depth-averaged profile does not give; (iii) solstice values versus JJA/DJF
  averages. Each is a choice to fix before the forecast.
- Rough guess in words, not a result: by the contrast alone the solstice winter/summer ratio of sigma_E
  could be as large as about 3; with seasonal averaging and a more stable winter it should be smaller.
  Either way the forecast change is large against the null "same alpha mu", so the test can discriminate
  if the per-season fit error is below a few tens of percent.

**Per-season fit error, synthetic (2026-12-17, owner: "Estimate fit error").** Script
`topics/0.10_Fluid_Dynamics_Chaos/Code/bam_seasonal_fit_error.py` (seeded, 200 realizations, 45 years, no
real data). Truth: the field's damped oscillator with beta = 0.136/d and annual w0^2 = 0.05/d^2, stepped
between seasons. Fit method fixed in the script (pooled within-season lag autocorrelation, lags 0-30 d,
damped-cosine fit).

| true winter/summer ratio | median fitted ratio | 5-95 percent | sd of ln(ratio) |
|---|---|---|---|
| 1.0 | 1.03 | 0.76-1.44 | 0.19 |
| 1.5 | 1.66 | 1.26-2.20 | 0.17 |
| 2.0 | 2.40 | 1.78-3.15 | 0.17 |

- The ratio is measurable to about 18 percent (one sd in log). A true ratio of 2 sits about 4 sd from the null;
  1.5 only about 2 sd.
- The method has known biases from the 90-day segments: fitted alpha mu is about 20 percent low in each
  season, and the ratio is high by up to 20 percent at ratio 2. These come from the method alone, so a card
  may correct for them with this script, never with the real data.
- So the card should test the **ratio**, not absolute seasonal values, with the band set from this sd.
  The synthetic case is simplest (step changes, same damping in both seasons); real damping may change
  with season, which would widen the error.

**Seasonal stability (2026-12-18, owner: "Find stability").** Two searches (seasonal static stability;
seasonal Eady growth rate) found no published eddy-free seasonal N for the midlatitudes. What the field's
idealized models do (Hill, Bordoni and Mitchell 2020, appendix; Schneider 2004 model): any statically
unstable column is relaxed to a fixed lapse rate 0.7 times dry adiabatic, the same in every season. So the
field-standard choice gives the **same N in both seasons** wherever the equilibrium column convects; it is
silent for the winter high latitudes, where the radiative column is stable and does not convect.
- Slope check with the field's analytic fit (LH88 form, theta0 = 300 K, Delta_h = 1/15, heating maximum at
  the summer pole, as fitted by Hill et al.): at 45 degrees the meridional slope is 48 K/rad (winter) and
  8 K/rad (summer); Held-Suarez annual is 60 K/rad. With equal N this is a solstice ratio near 6.
- Not usable as the forecast: Hill et al. say this fit has **less curvature than the RCE in the
  extratropics**, exactly where the BAM lives, and the solstice ratio is not the JJA/DJF season mean. The
  ratio could plausibly lie anywhere from about 2 to 6 (AI range, not a result).
- Sharpest route that stays inside the field: rerun the same latitude-by-latitude RCE that Hill et al. ran
  (they used the climlab column model; it is not installed here), take the 40-50 degree slope and N from
  it, averaged over JJA and DJF insolation. That needs a package install (download permission).

**climlab install (2026-12-18, owner: "Install climlab").** climlab 0.9.2 and its dependency xarray are
installed in the local .venv (not added to the pinned CI requirements). PyPI has only the pure-Python part
for Windows / Python 3.14: the RRTMG and CAM3 radiation codes need compiled Fortran (`_rrtmg_sw`, `_cam3`
missing; no gfortran here; no `climlab-rrtmg` wheel). Only the grey-gas radiation runs. On first use
climlab fetched a 93 MB ozone file without asking (apeozone_cam3_5_54.nc) from its maintainer's server into the pooch cache.
- A grey-gas RCE is not the RCE Hill et al. ran: no water-vapour or cloud effects, so its seasonal contrast
  would be an AI-chosen model, not a field benchmark. It may serve only as a labelled sensitivity bracket.
- To match Hill et al. the options are a Fortran toolchain or conda's prebuilt climlab (both larger
  installs, owner's call), or reading their Figure 3 RCE curve instead of the LH88 fit.

**Figure 3 read (2026-12-18, owner: "Read Figure 3").** Hill, Bordoni and Mitchell 2020 Fig. 3a (arXiv
html v2, climlab-vs-lh88_temp-u-m-eta.png, 480x1069 px), solid red "numerical" latitude-by-latitude RCE
curve, extracted by pixel colour. Calibration from the axis ticks: x = 269.5 + 180 sin(lat) px (sin-latitude
axis), 25 K = 39.7 px. Reading error about 1 px (0.6 K) per point; slope uncertainty about 10 percent.

| band | RCE slope (numerical curve) | LH88 fit used above |
|---|---|---|
| 40-50 S (winter, polar night side) | 118 K/rad | 48 K/rad |
| 40-50 N (summer) | about 0 K/rad (-0.7; 35-55 N: -0.1) | 8 K/rad |

- The real RCE is far steeper on the winter side and **flat on the summer side**: at solstice the eddy-free
  summer midlatitudes have almost no temperature gradient, because polar-day sunlight heats the summer
  pole about as much as the midlatitudes.
- Taken literally this would make the summer sigma_E, and so the summer BAM frequency, nearly zero. That
  cannot be the forecast: latitude-by-latitude RCE has no heat storage, while the Southern Hemisphere is
  mostly ocean, whose heat capacity damps and delays the seasonal swing. Solstice RCE is the wrong eddy-free
  reference for a season mean.
- **Consequence for the card:** a forcing-only seasonal forecast needs one more physical input, the surface
  heat capacity (mixed-layer depth), to turn seasonal insolation into the seasonal eddy-free state. That is
  an added assumption beyond T054 and must be named as such (STANDARD 16.2 item C). A field source for an
  eddy-free seasonal state with a mixed-layer ocean is the next thing to look for; choosing a depth myself
  would be AI_GUESS.

**Mixed-layer search (2026-12-18, owner: "Find mixed-layer state").** Two searches. No paper gives an
eddy-free seasonal midlatitude state with a mixed-layer ocean. The closest source changes the question:
Hadas 2026 (arXiv 2607.02213, "Midlatitude cloud radiative effects reinforce storm tracks on seasonal
timescales") states that the field's insolation-gradient framework predicts a large summer drop in storm
activity because the insolation gradient nearly vanishes in summer, yet Southern Hemisphere storm activity
falls only about 40 percent from its maximum. In CESM2 aquaplanets with a 30 m slab ocean, the summer
gradient is held up by a storm-cloud-ocean feedback: storm-track clouds reflect sunlight, cool the high
latitudes and keep the sea-surface temperature gradient that feeds the storms.
- **What this means for the card (AI interpretation):** in summer the resource level is not set by forcing
  alone; part of it is made by the storms themselves (through clouds and the ocean). The forcing-only
  premise of omega0^2 = sigma_E/tau_b, which worked for the annual mean (T054), has no clean seasonal
  version: a forcing-only seasonal sigma_E (even with heat storage) is the field's naive insolation
  framework, which the field already knows overstates the summer drop. A card built on it would test a
  known failure, not UET.
- Disclosure: the 40 percent figure is an observed storm-amplitude number (ERA5 SLP variance), not the BAM
  frequency, so the frequency data stay unseen.
- **Decision (AI, autonomous mode; owner may overrule):** no BLIND_PREDICTION card for target (a) as
  designed. The line stops at the mapping (STANDARD 16.3: cause = mapping). What survives: the fit-error
  script and the finding that the seasonal resource is partly storm-made, which is a store-law question for
  core (a consumer that raises its own supply), not a topic card.

**Next steps before any card:** (1) check the Thompson and Barnes 2014 text for seasonal numbers; (2) find a
field source for a seasonal radiative-equilibrium profile; (3) estimate the per-season fit error from the
method; (4) compute and commit the forecast; (5) card, author approval, download request.
