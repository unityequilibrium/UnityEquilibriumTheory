# Topic 0.3 update log

## 2026-12-12 - Note: route B and the Hubble tension channels (no card)

- Field: varying m_e is the most effective of four models with DESI DR2 (2504.09136): m_e +1.01%, H0 68.11 -> 69.44 (4.82 -> 3.12 sigma from SH0ES); other Planck likelihoods give the opposite sign.
- Route B (ME1) caps Delta ln m_e at 1.5e-4, so H0 moves by at most 0.02 km/s/Mpc (AI linear reading, slope 132 km/s/Mpc); the field's quadratic route is not in route B.
- Only xi_c < 0 early gravity (QH3, h <= 0.707) has a percent effect; dark-matter psi leaves G_rec = G0. Doc/NOTE_ROUTE_B_HUBBLE_CHANNELS_2026-12-12.md.

## 2026-12-03 - Wave SY1: UET's potential as a symmetron

- Question: with mu2 < 0, can psi screen the Sun as a symmetron and still change cosmological G? Code `core/03_lanes/scalar_tensor/uet_symmetron_screening.py`, claim `C_SY1_SYMMETRON_SCREENING` (L1).
- A screened body bounds |ln(F_v/F_in)| <= 2 eps Phi_N (any potential): about 1e-7 for the Sun under Cassini.
- Screening the Sun needs |xi_c| >= 2.7e6; psi is then heavy before BBN, so early G equals laboratory G.
- With SC1: the parent action cannot screen psi and keep Ye's 5 percent. No T046 difference card.

## 2026-12-03 - Wave SC1: can the parent action screen psi in the Sun?

- Question: Ye's xi_c < 0 fit needs screening; can UET's own xi_c psi^2 R term provide it? Code `core/03_lanes/scalar_tensor/uet_curvature_screening.py`, claim `C_SC1_CURVATURE_SCREENING` (L1).
- In matter psi gets mass^2 = |xi_c| kappa rho / (F + 6 xi^2 psi^2); for any xi_c, x^2 <= sqrt(6/F) (GM/Rc^2)/(2 psi).
- At Ye's point the Sun's charge drops by 8.5e-9; gamma - 1 stays 14 times the Cassini bound. Screening needs psi today < 7.6e-8.
- Ye's region stays closed to UET without an added term (author's decision). No T046 difference card.

## 2026-12-03 - Wave QH3: negative xi_c, stronger early gravity

- Question: can psi with xi_c < 0 make early gravity stronger and fade by itself within Cassini, LLR and BBN? Code `core/03_lanes/scalar_tensor/uet_negative_xi_early_gravity.py`, claim `C_QH3_NEGATIVE_XI_EARLY_GRAVITY` (L1).
- G_BBN/G0 = 1/(1 + xi psi_i^2); 5 percent sits at the BBN 2-sigma edge. Holding theta* fixed needs a higher H0 (opposite to QH2).
- Slow decay keeps G strong to recombination (h up to 0.77) but breaks Cassini/LLR; fast decay passes them but psi is gone by recombination.
- Allowed today and BBN-safe: h at most 0.707 (reference 0.689). Background forecast, no data.

## 2026-12-03 - Wave QH2: the QH1 window against the CMB angle

- Question: can the one-psi window of QH1 keep the CMB angle? Code `core/03_lanes/scalar_tensor/uet_one_psi_cmb_forecast.py`, claim `C_QH2_ONE_PSI_CMB_ANGLE` (L1); hi_class patch for the cross-check.
- The quartic swing holds 30-39 percent of the energy at z = 5-7; theta* is 7-10 percent above LambdaCDM at fixed densities.
- h >= 0.45 restores theta* at only 2 of 7 points (h = 0.46-0.47), with BAO distances 12-29 percent off. The window needs lower H0, not higher.
- Background forecast, no data; author chose it over Test Card T045. The T045 pipeline (hi_class + cobaya, CMB + BAO) works but is not in the repo.

## 2026-12-03 - Wave QH1: one psi for early modified gravity and late dark energy

- Question (author chose Q-H1): can one psi be both EMG and late thawing dark energy? Code `core/03_lanes/scalar_tensor/uet_one_psi_two_roles.py`, claim `C_QH1_ONE_PSI_TWO_ROLES` (L1).
- No quartic: psi breaks Cassini. Large quartic: psi drained, w0 = -1. A narrow band (lambda about 1e3, xi 0.02-0.05) gives both: change of F at recombination 3.6-4.1 percent, w0 -0.89 to -0.97, within Cassini.
- In that band wa >= -0.003 (w falls toward today), not the thawing shape of T040/T041; clearly negative wa breaks Cassini. The words-only estimate (no window) was wrong for small lambda.
- Background only; the CMB and structure growth need a Boltzmann code and a card.

## 2026-12-03 - Field map: the Hubble tension

- Question: where does the field stand on the Hubble tension, and where does UET sit in it? Note: `Doc/LITERATURE_MAP_HUBBLE_TENSION_2026-12-03.md`.
- Field: local H0 = 73.50 +- 0.81 (H0DN 2026), 7.1 sigma from CMB + LCDM and 5.0 sigma from BBN + DESI BAO; ACT DR6 finds no extended model that lifts H0 above about 71; late-time dark energy cannot close the gap; nonminimal coupling (Ye 2026, ln B = +12.1) and EDE still narrow it.
- UET: the parent action contains Early Modified Gravity (2026-11-17); T040/T041 used a late thawing psi that does not touch H0. Open: can one psi do both (Q-H1), and does UET's allowed xi_c fix how much stronger early gravity was (Q-H2)?
- Reading only; no claim, no card.

## 2026-12-02 - Test Card T044: holographic dark energy with c = 1 is FAILED

- Brief `Doc/PROPOSAL_T044_HDE_C1_2026-12-02.md`; card approved 3ec71784f; run `Result/T044_run_2026-12-02.json`.
- dchi2 = +112 against LambdaCDM with the CMB (limit 9); CMB part 53 vs 0.6. Free c = 0.69 still 35 worse.
- BAO + SN alone: c = 1 better than LambdaCDM by 3.4, free c = 0.99.
- Cause: model form of the holographic family; result `R_T044_HDE_C1`.

## 2026-11-30 - Wave NM1: traces of energy use are not the missing gravity (L1)

- Topic 0.1. Code: `core/03_lanes/persistence/uet_burn_gravity.py`, 65 physics tests, 10 mutations caught. Claim `C_BURN_GRAVITY`.
- Derived: In general relativity with conserved energy-momentum, energy use moves gravity and adds none: trapped light and its walls have no net stress, escaping light lowers the mass.
- Limits: Closes one route with its conditions; not a failure of any registered claim. See the claim note for the rest.
- Field results reproduced where they exist; no Test Card, no data.

## 2026-11-29 - Card v2: dark-energy slope and fixed-mass charge are one number (wave V2-SC, L1)

- Question: how exact is the screen's finding that v2 dark energy needs every mass to come from the fields? Code: `core/03_lanes/scalar_tensor/uet_card_v2_slope_charge.py`.
- Derived (83 physics tests): lam^2 = 8 alpha_DEF^2 at every field point, because both are the rate of change of ln F along the dilaton orbit; a fixed mass fraction f gives alpha_DEF = -(lam / 2 sqrt 2) f.
- Numbers: Cassini allows lam <= 0.0096 for f = 1 (3.41 sigma below the published 0.698) and f <= 1.4 % at lam = 0.698. Claim `C_V2_DE_SLOPE_CHARGE` at L1, the first Card v2 claim. Not UET-distinct.

## 2026-11-29 - Card v2 dark energy screened against DESI DR2 (no card)

- Question: does the Card v2 unimodular w(a) need its own Test Card? Note: `Doc/PROPOSAL_V2_DARK_ENERGY_SCREEN_2026-11-29.md`.
- Finding: with U0 = 0 v2 is exactly exponential quintessence, already fitted to DESI DR2 by Akrami et al. 2025 (lambda = 0.698 +0.173/-0.202); the v2 bound lambda < 1.633 is about 5 sigma away, so section 16 B1/B3 rule out a difference card.
- Inference from published lambda: xi_phi = 0.037 (0.017 to 0.066); with any fixed mass Cassini forces lambda <= 0.0096, about 3.4 sigma below the data, so v2 dark energy needs every mass, including QCD, to come from the field.
- Next: L1 wave for the reduction and the mass-condition fork; author to decide whether Card v2 states the QCD mass condition explicitly.

## 2026-11-17 - Late-time G variation in the EMG branch

- Question: does the Lambda term that separates UET from EMG give a measurable G change today?
- Correction: the extra term is a positive mass +2 xi_c Lambda (about 0.83 H0^2), not tachyonic; UET drives psi less than EMG at late times.
- Estimate (xi = 0.2, psi_i = 0.4 M_pl, lambda ~ eV^4/M_pl^4): psi oscillates with period ~2.9 Gyr, delta G/G ~2.5e-9, Gdot/G ~5e-18 per yr, about 1,800 times below the LLR uncertainty. No UET-only signal here.

## 2026-11-17 - Parent action contains Early Modified Gravity

- Question: can the parent action change gravity before recombination enough to matter for the Hubble tension? Note: `Doc/ANALYSIS_PARENT_ACTION_EMG_2026-11-17.md`.
- Finding (sympy check in scratch: the Lagrangians differ only by -xi Lambda sigma^2, a stabilising mass +2 xi_c Lambda; first draft had the sign wrong): with m_psi ~ 0 and g_c ~ 0 the canonical action is the published EMG model (F = M_pl^2 + xi sigma^2, V = lambda sigma^4/4) with xi = xi_c.
- Numbers from Franco Abellan et al. 2023: xi sigma_i^2 = 0.033 +- 0.014, H0 = 68.9 (71.55 with SH0ES), tension 6 sigma to about 3 sigma; implied xi ~0.1-0.25, outside the T001-excluded 2.0-2.4.
- Not a UET prediction (fit values) and not UET-distinct. Next: sympy check of the mapping; constraint card for compatibility with T001 and Cassini.

## 2026-11-17 - Starlight trace versus expansion (H0)

- Question: can the trace written into existing light and heat (author items 7-8) change H0 or explain the Hubble tension? Note: `Doc/ANALYSIS_TRACE_AND_EXPANSION_2026-11-17.md`.
- New numbers: all starlight ever (COB 24.45 nW/m2/sr, Tompkins et al. 2025, plus CIB ~27 assumed) is 5.2 percent of CMB energy, Omega 2.8e-6, and 0.26 percent of CMB entropy; its effect on H0 is ~1.4e-6 against a tension of 8.4 percent.
- Result: the radiation trace cannot explain the Hubble tension (about 6e4 times too small). Not a UET failure; removes one candidate route.
- Next: bound how much the parent action (psi, xi_c) can change G at recombination.

## 2026-10-19 - W8 published-product scope adoption

- Changed: existing coverage contract now describes offline scalar-product analysis,
  identifies unchanged source-lock/Planck/SH0ES/CODATA input records, and pins the
  scientific code evidence to f7ba82307 rather than unrelated dirty producer work.
- Result: no raw HST reduction or spacecraft correction is claimed. Embedded scalar
  parity, covariance/likelihood adequacy and the physical beta-law justification
  remain open; existing internal benchmark thresholds/results are not changed.
- Verification: 58 contract/observer tests and workflow-YAML parse PASS; read-only
  contract/identity and changed-path checks. No source download, numeric run or fit.
- Next: review the source/uncertainty/model prerequisites before stronger cosmology
  claims; apply standards 30/32, not another blanket raw-instrument simulation.

## 2026-10-17 - Calculation/observation coverage review

- Changed: added the published-H0 calculation contract under calculation_contracts.
- Verified: shared schema/identity/component audit and synthetic observer controls.
- Result: INCOMPLETE; published Planck/SH0ES scalars remain summary inputs, not raw HST exposures. Upstream frame/time/correction lineage needs review.
- Claim boundary: no raw-data replication, new spacecraft correction or physical status promotion; no scientific result regenerated.
- Next: inspect source-product processing and error budget before stronger physical claims. Shared standard: ../For Work/30_Calculation_and_Observation_Completeness_Standard.md.
