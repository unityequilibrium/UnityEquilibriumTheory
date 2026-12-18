# Topic 0.10 update log

## 2026-12-18 - Pedlosky check: the annulus vacillation scaling is already the field's

- De Ro, Demaeyer and Vannitsem 2026 (Chaos): Pedlosky's model couples wave amplitude to zonal-flow memory modes decaying with Ekman damping, the same structure as Moon et al. 2021. Claude Opus 5.5.
- B1 yes: sqrt(growth x damping) is the field's vacillation scaling; omega0^2 = sigma_E/tau_b reproduces it. No difference card. Only the O(1) prefactor far from onset could differ (weak gain).
- All three frequency candidates end at a form the field already has; a type-2 number needs a quantity the field's oscillator does not fix.

## 2026-12-18 - Candidates for the next blind target (annulus vacillation first)

- Owner chose "Look for a new blind target". Doc/CANDIDATES_NEXT_BLIND_TARGET_2026-12-18.md. Claude Opus 5.5.
- Lessons from Mars, seasonal BAM and L-H: resource set from outside, slow relaxation, field has no forcing-only period, data exist.
- Top candidate: rotating annulus amplitude vacillation (imposed dT and Omega; Ekman time from textbook constants). Rival: Pedlosky's two-layer model. Next: check whether Pedlosky already gives the period.

## 2026-12-18 - Blind seasonal BAM line stops at the mapping: summer supply is partly storm-made

- No eddy-free seasonal state with a mixed layer found. Hadas 2026 (arXiv 2607.02213): the insolation framework predicts a large summer drop, but SH storm activity falls only about 40 percent; storm-cloud-ocean feedback keeps the summer SST gradient (CESM2 aquaplanet, 30 m slab). Claude Opus 5.5.
- A forcing-only seasonal sigma_E would be the field's naive framework, which is already known to overstate seasonality. No card for target (a); cause = mapping. BAM frequency data stay unseen.
- Open core question: a consumer that raises its own supply (storms making their own gradient), in the store law.

## 2026-12-18 - Hill et al. Figure 3 read: solstice RCE is steep in winter, flat in summer

- Pixel read of the numerical RCE curve (sin-latitude axis, about 10 percent slope error): 40-50 S winter 118 K/rad, 40-50 N summer about 0 (LH88 fit: 48 and 8). Claude Opus 5.5.
- A flat summer would make summer sigma_E and the BAM frequency near zero, so solstice RCE without heat storage is the wrong seasonal reference for an ocean hemisphere.
- A forecast needs the surface heat capacity as an added input. Next: a field source for an eddy-free seasonal state with a mixed-layer ocean. No data opened.

## 2026-12-18 - climlab installed; realistic radiation does not run here

- climlab 0.9.2 and xarray installed in the local .venv (owner approved). Only grey-gas radiation runs: RRTMG and CAM3 need compiled Fortran, and there is no gfortran or prebuilt wheel. Claude Opus 5.5.
- A grey RCE would be an AI-chosen model, not Hill et al.'s benchmark, so it can only bracket. Options: a Fortran toolchain, conda climlab, or reading Hill et al.'s Figure 3 RCE curve.

## 2026-12-18 - Seasonal stability for the blind BAM test: no published value; field models fix the lapse rate

- No published eddy-free seasonal N found. The field's idealized models adjust convecting columns to 0.7 dry adiabatic in every season (Hill et al. 2020; Schneider 2004 model). Claude Opus 5.5.
- The LH88 fit gives a 45-degree slope of 48 K/rad in winter and 8 in summer (Held-Suarez annual 60), so a solstice ratio near 6 at equal N. That fit is too flat in the extratropics, so it is not a forecast.
- Next: rerun Hill et al.'s latitude-by-latitude RCE with climlab (install needs permission) to get the JJA/DJF slope and N.

## 2026-12-17 - Per-season fit error for the blind BAM test (synthetic only)

- Script `Code/bam_seasonal_fit_error.py`: 200 synthetic 45-year series of the field's damped oscillator, fit method fixed before any data. Claude Opus 5.5.
- Winter/summer ratio of alpha mu measurable to about 18 percent (sd of ln ratio 0.17-0.19); null 5-95 percent 0.76-1.44; true ratio 2 at about 4 sd, 1.5 at about 2 sd.
- Method biases (alpha mu about 20 percent low; ratio up to 20 percent high) are known from synthetic data and may be corrected only this way. Card should test the ratio.

## 2026-12-17 - Seasonal eddy-free profile found for the blind BAM test

- Hill, Bordoni and Mitchell 2020 (arXiv 2011.05966): latitude-by-latitude RCE at solstice, about 25 K equator to summer pole and 75 K equator to polar night (Held-Suarez annual: 60 K); Lindzen-Hou 1988 form fits at low latitudes. Claude Opus 5.5.
- Mapping can now be AI_FROM_FIELD. Still open: midlatitude slope (figure only), seasonal static stability, solstice vs season mean, per-season fit error. No data opened.

## 2026-12-17 - Brief for a blind seasonal BAM test (draft, no card)

- Owner chose target (a). Brief `Doc/PROPOSAL_BAM_SEASONAL_BLIND_2026-12-17.md`: does omega0^2 = sigma_E/tau_b predict the winter-summer change of the BAM frequency before the data are opened? Claude Opus 5.5.
- Three searches found no seasonal BAM frequency or alpha mu; the Thompson-Barnes 2014 full text is unread (possible seasonal numbers).
- Blocked on a field source for a seasonal radiative-equilibrium profile (Held-Suarez has no seasons) and on the per-season fit error. No data opened.

## 2026-12-16 - Mars values: forcing-only BAM period does not carry over (no card)

- Mars radiative time 2-0.05 sols (Mitchell et al. 2015 table); no published Eady rate on Mars radiative equilibrium found. Claude Opus 5.5.
- Decay floor 1/(2 tau_b) >= 0.25/sol versus a 20-sol swing at 0.31/sol: not weak damping, so the period needs the eddy constant k.
- Earth had a margin of about 20; Mars has about 1. No Mars Test Card; boundary recorded in the Mars map, section 6.

## 2026-12-16 - Field map: BAM on Mars (owner chose "Mars forecast")

- Map `Doc/LITERATURE_MAP_MARS_BAM_2026-12-16.md`. Mars BAM analogue found by Battalio and Lora 2021; about 20-sol pseudo-period in Battalio and Wang 2019. Claude Opus 5.5.
- Not blind (period in a read abstract). Observable is a damped pseudo-period, not omega0^2, so damping (eddy constant k) matters unless weak.
- AI guess "period much shorter than Earth" recorded as probably wrong: observed about 20 sols, close to Earth.
- Next: Mars tau_b profile and Eady rate on radiative equilibrium; check weak-damping regime before a brief.

## 2026-12-16 - T054 run once after approval: PASS, R = 0.866

- sigma_E = 1.731 per day on the Held-Suarez profile at 45 deg, 500 hPa; omega0^2 = sigma_E/40 d = 0.0433 per day^2 against Thompson-Barnes alpha mu = 0.05: R = 0.866, inside 1/1.5-1.5. Result `R_T054_BAM_FREQUENCY`. Claude Opus 5.5.
- Not blind (outcome known from the brief, disclosed). Author approved L2 on 2026-12-16; `C_T054_BAM_FREQUENCY_FROM_FORCING` is L2_CONFRONTED.

## 2026-12-16 - Test Card T054 drafted (CONSTRAINT, not approved): BAM natural frequency from forcing alone

- Card `docs/standard/tests/T054.json`, script `core/03_lanes/persistence/t054_bam_natural_frequency.py` (refuses before approval), data `BAM_OSCILLATOR_CONSTANTS`, claim `C_T054_BAM_FREQUENCY_FROM_FORCING` at L0. Claude Opus 5.5.
- R = (sigma_E/tau_b)/alpha_mu at 45 deg, 500 hPa; PASS within 1.5x, FAIL beyond 2x. Outcome effectively known (hand estimate R about 0.87), disclosed.
- Held-Suarez constants checked against Heng, Menou and Phillipps 2011 (arXiv 1010.1257, eqs. 14-16, Table 1): all match; tau = 40 d applies above sigma = 0.7, so it holds at 500 hPa. Script uses g = 9.80, R = 287.04. Not run; awaiting author approval.

## 2026-12-16 - sigma_E from the Held-Suarez equilibrium profile: forecast within 1.0-1.4x of Thompson-Barnes

- No published radiative-equilibrium Eady rate found in two searches. Computed from the Held-Suarez T_eq formula [memory]: sigma_E = 1.6-2.0 per day at 40-50 deg, 500-700 hPa (equilibrium N is about 5e-3, half the observed). Claude Opus 5.5.
- sigma_E/tau_b = 0.035-0.049 per day^2 against TB's fitted 0.05: within 1.0-1.4x. Forecast only (target known, mapping AI_GUESS); a CONSTRAINT card would need the source formula checked and author approval.

## 2026-12-16 - Gap check on RC5: the r gap was an AI error; natural frequency^2 = sigma_E/tau_b exactly

- The forecast r = 2.5-20 d mixed Thompson-Barnes's lambda (inferred with their own r) into a prediction of r. Recorded as an AI error.
- Exact for every k: (gamma + lambda)/r = sigma_E/tau_b, no eddy constant (142 physics tests in the RC4 file). Claude Opus 5.5.
- Forecast 0.020-0.044 per day^2 against TB's fitted 0.05: within a factor 1.1-2.5, inside the spread of sigma_E. Deciding it needs a published radiative-equilibrium Eady growth rate.

## 2026-12-16 - RC5: the RC4 pair is the field's BAM oscillator (L1)

- Read Moon et al. 2021 (arXiv 2102.04277): eq. 51 x'' + (1/r + gamma) x' + (gamma + lambda)/r x is exactly linearised RC4 with r = k/(gF), gamma = 1/tau_b, lambda = ck. Claim `C_RC5_BAM_OSCILLATOR_MAP`. Claude Opus 5.5.
- B1: the field has it; UET reproduces it. Added: r = (lambda tau_b + 1)/sigma_E ties the fitted memory time to forcing.
- Forecast r = 2.5-20 d against the 1-4 d the field uses; overlap only for short tau_b or large sigma_E, a warning on the mapping. Not a test; mapping AI_GUESS.
- Brief `Doc/PROPOSAL_BAM_PERIOD_2026-12-16.md` updated. Ledger entries still wait on the shared ledger.

## 2026-12-16 - Wave RC4: baroclinicity as a store makes eddies swing (L1)

- Code `core/03_lanes/persistence/uet_baroclinic_store.py`, 62 physics tests; claim `C_RC4_BAROCLINIC_STORE`. Claude Opus 5.5.
- Two stores, baroclinicity (refill tau_b, drain c F) and eddies (RC2 route): damped predator-prey; swings when T^2 < 4D, weak-damping period 2 pi/sqrt(c g F).
- Fast refill returns the RC3 closure (order 1). An AI-chosen illustration gives a 28.7-day period; that is not a comparison with the BAM. Not UET-distinct (Ambaum and Novak 2014).
- Next: estimate tau_b, c and g from published values, without refitting to the BAM, then a brief; ledger entries for RC2 map, RC3 and RC4 still wait on the shared ledger.

## 2026-12-16 - Wave RC3: an algebraic eddy-flux closure for simulation (L1)

- Code `core/03_lanes/persistence/uet_eddy_closure.py`, 42 physics tests; claim `C_RC3_EDDY_CLOSURE`. Claude Opus 5.5.
- Closure F = k (eta/S - s_c)^+ is exact at steady state; eddies relax at lambda = g F (1/k - s'(F)).
- Under forcing at frequency omega the closure lags with error about (peak-to-peak/2)(omega/lambda), first order: valid when forcing is slow against eddy adjustment. Not UET-distinct (flux-gradient closures).
- Ledger entries for the RC2 map addendum and RC3 wait: the shared daily ledger holds another agent's uncommitted lines.

## 2026-12-16 - Wave RC2: eddies on two resources pin supercriticality, not the contrast (L1)

- Code `core/03_lanes/persistence/uet_two_resource_routes.py`, 63 physics tests; claim `C_RC2_TWO_RESOURCE_ROUTES`. Claude Opus 5.5.
- Threshold eddies growing on eta/S sit on Tilman's zero-growth line: eta/S = s_c is pinned, while eta and S both rise with forcing, pass-through e = s_c gamma B_h/(B_v + s_c gamma B_h).
- Fits the seasonal finding (larger winter contrast) and keeps Schneider's fixed supercriticality; gamma -> 0 returns RC1 pinning. Mapping AI_GUESS; not UET-distinct.
- Next: a field map of measured winter-summer changes in static stability, to see whether dS/d eta* = e/s_c holds; downloads need permission.

## 2026-12-16 - Field map after RC1: does the temperature contrast stay pinned? (no card)

- Map `Doc/LITERATURE_MAP_ROUTE_PINNING_2026-12-16.md` (Claude Opus 5.5; abstracts, passages, memory). No data opened.
- B1 answered: the winter hemisphere has the larger equator-pole contrast on Earth and Mars and the larger transport (Mitchell 2014; Lembo 2019), so the pure-threshold limit of RC1 does not fit; the self-limited or mixed limit does.
- What the field still pins is supercriticality, which needs static stability as a second variable; the one-contrast two-box model cannot carry it. Cause (§16.3): question design, the model is too coarse.
- Next (author's choice): a two-resource store (contrast and stability), or stop this line.

## 2026-11-30 - Wave AG1: one exponent for burns without a scale (L1)

- Topic 0.10. Code: `core/03_lanes/persistence/uet_scale_free_burn.py`, 36 physics tests, 11 mutations caught. Claim `C_SCALE_FREE_BURN`.
- Derived: If the burn is a power of the store, P = k F^m, the store decays as t^(-n) with n = 1/(m-1) for m > 1, the life left F/P tends to t/n, and an ensemble with steady births has number per unit ln F ~ F^(1-m): decay in time and abundance share one exponent.
- Limits: Topics 0.10, 0.11, 0.24. See the claim note for the rest.
- Field results reproduced where they exist; no Test Card, no data.

## 2026-12-03 - Field map: the maximum entropy production dispute

- Question: where does MaxEP hold for fluids and climate, and who disputes it? Note: `Doc/LITERATURE_MAP_MAXEP_2026-12-03.md`.
- Finding: theory leans to no general extremum (Paquette 2010, Polettini 2013, Ray and Boyd 2026); climate leans to near-maximum work for a statistical reason (R. Lorenz 2025, read in passages: many transport modes, most steady states near the work peak). Which entropy is counted changes the answer (Gibbins and Haigh 2020).
- UET's ledger (flow through = kept + burned) is the field's work-dissipation balance. A UET-specific number could come only from reading transport modes as competitors (R*), which is the closed question Q1 and an AI-guessed mapping.
- Reading only; no claim, no card.

## 2026-12-03 - Wave WP1: the openness ceiling against the two-box work peak

- Question: does UET's openness ceiling give the two-box climate model's work peak, and how far is it from MaxEP? Code `core/03_lanes/persistence/uet_two_box_work_peak.py`, claim `C_L3_TWO_BOX_WORK_PEAK` (L1).
- The ceiling is exactly the work peak when the work leaves the system. The field's model dissipates the work into the cold box: its peak is lower by about d/4 (0.84 of the ceiling at T1*/T0* = 0.5) and sits right of the MaxEP point by about d/8, since W = T1 S.
- The MaxEP point gives up only 1 percent of the peak work at T1*/T0* = 0.5; sigma T^4 radiation changes the peak by under 2 percent against the linearised ceiling.
- Reproduces Gordon and Zarmi 1989 and Lorenz et al. 2001; not UET-distinct. No data used.

## 2026-12-10 - Research design on the current parent action

- Author asked to redesign 0.10 on the current equations. Note: `Doc/RESEARCH_DESIGN_2026-12-10.md`.
- Old Omega[C,I] engines dropped (u = -M grad C has no vortices; 930x, Re_c = 360 x 2 pi, 1750 bridge not derived); O(2) two-fluid notes kept as structure only (T015 tree level FAILED).
- Eight waves proposed (H1 NS from the action with the psi body force, H2 viscous burn, H3 Kubo viscosity, H4 Kolmogorov throughput, H5 chaos as changed state values, H6 superfluid from symmetry, H7 pipe transition, H8 Millennium out of scope), physics in words first.
- No calculation; waiting for the author.

## 2026-12-10 - Wave H1: Navier-Stokes from the parent action (C_FLUID_FROM_ACTION, L1)

- Code `core/03_lanes/open_system/uet_fluid_from_action.py`, 123 physics tests (db7bdeb78).
- Free O(2) gas gives the EOS; the exchange term becomes the body force -(dp/dm^2) g_c grad psi = -n grad m_eff (dilute).
- NS modes, Galilean shift, dissipation >= 0, rigid rotation burns nothing, hydrostatic n ~ exp(-m_eff/T) checked.
- Force at most 5.1e-12 of gravity (T016); eta, zeta still inputs. Not UET-distinct. Next: H2 (viscous burn ledger).

## 2026-12-10 - Wave H2: the pipe's energy ledger (C_PIPE_BURN_LEDGER, L1)

- Code `core/03_lanes/open_system/uet_pipe_burn.py`, 73 physics tests (4c7c679d1).
- Spin-up: dK/dt = Delta P Q - Phi at every instant; steady: all burned; store fills at rate j1^2 nu/R^2.
- At fixed flux laminar flow burns least (Helmholtz); at fixed Delta P the burn is Delta P Q: the extremum depends on what is held fixed.
- Water, R 5 mm, Re 1000: 2.5e-4 W per metre, 9e16 bit/s in k_B T ln 2 units. Not UET-distinct. Next: H4 (Kolmogorov throughput).

## 2026-12-10 - Wave H4: the cascade as energy flowing through (C_CASCADE_THROUGHPUT, L1)

- Code `core/03_lanes/open_system/uet_cascade_throughput.py` (Sabra shell model, AI choice), 72 physics tests (5cab24b72).
- nu down 100x: eps 0.092 -> 0.053 (laminar would be 100x less); burn peak moves 5 shells (K41: 5.0); flux = eps through shells 0-7.
- zeta2 = 0.79 (K41 2/3, Sabra about 0.72). Air: eta_K = 1.4 mm, about 4e14 degrees of freedom in 100 m.
- Not derived from H1; why eps stays finite as nu -> 0 stays open. Not UET-distinct. Next: H5 (chaos as changed state values).

## 2026-12-10 - Wave H5: chaos as new state values and their cost (C_CHAOS_INFORMATION_COST, L1)

- Code `core/03_lanes/open_system/uet_chaos_information.py`, 27 physics tests (c5c2a4039). Checked on logistic (ln 2) and Lorenz (sum exact).
- Cascade: lambda tau_K about 0.02. 3D (Ruelle): one nat per Kolmogorov cell per Kolmogorov time, 2.7e9 nats/s/kg in air.
- Burn / least wiping = smallest eddy energy / k_B T: about 1e8 (air 9e7, water 4e7). Laminar flow burns with no new information.
- AI reading of the author's picture; not UET-distinct. Next: H6 (superfluid from O(2) symmetry), or H3/H7 after the chi choice.

## 2026-12-10 - Wave H6: superfluid from the O(2) sector (C_SUPERFLUID_FROM_O2, L1)

- Code `core/03_lanes/open_system/uet_superfluid_o2.py`, 113 physics tests (9cdc19ce9); rewrites the legacy CORE_O2 notes.
- Goldstone ripple = sound by two routes; Landau critical speed = c_s (no rotons at tree level); second sound c/sqrt(3) at low T.
- psi pushes the superflow with the H1 force. No He-4 numbers: T015 stays FAILED and is not rescued.
- Not UET-distinct. Next: H3 and H7 need the author's choice of what chi is.

## 2026-12-10 - Author choice chi = gas atom; wave H3: gas viscosity from the contact term (C_GAS_VISCOSITY_CONTACT, L1)

- Author chose chi = gas atom (row in core/AUTHOR_PROPOSITION.md section 4). Code `uet_gas_viscosity.py`, 83 physics tests (5b2006557).
- eta = 5 sqrt(m k T)/(128 sqrt(pi) a^2) for k a << 1; unitary 15 (m k T)^(3/2)/(128 sqrt(pi) hbar^2) above; hard spheres reproduced.
- Helium: 1.4e-6 Pa s at 4.2 K; 8.6e-4 Pa s at 300 K, about 40x the measured 2e-5 [recall]: the action lacks the atoms' size.
- Cold s-wave gases only. Not UET-distinct. Next: H7 needs puff lifetime data (download asks first).

## 2026-12-10 - Wave H7: pipe transition as births and deaths of puff stores (C_PUFF_STORE_TRANSITION, L1)

- Code `uet_puff_ledger.py`, 74 physics tests (6ea048089); Avila 2011 PDF downloaded with permission, kept outside the repo.
- Published split and decay fits cross at Re 2036.7 (paper 2040 +- 10); contact-process threshold +8; one line dies with min(1, d/b).
- Laminar 64/Re from the H2 ledger; at the crossing a turbulent pipe burns about 1.5x for the same flux. Legacy Re_c numerology dropped.
- Rates are the field's, not derived. Not UET-distinct. Design waves H1-H7 done; H8 out of scope.
