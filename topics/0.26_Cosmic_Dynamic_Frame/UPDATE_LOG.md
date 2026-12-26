# 0.26 update log

## 2026-12-12 Addendum 5: preheating searched; order of scales favours vacuum survival (no card)
- No lattice study with running, metastable lambda in Higgs-R2 found; 2007.10978 holds lambda = 0.01 and extrapolates to the Higgs-like side (needs 2PI); preheating there lasts 1-2 e-folds.
- AI estimate (their eqs. 15-16): the Higgs valley h_min ~ a^-3/4 starts at 0.7-2.2e16 GeV and needs 7-9 e-folds to reach m_sigma 3e13 GeV; preheating ends about 6 e-folds earlier, then the thermal bound passes.
- Junction 12 open, not pressing: no failure shown; deciding 2PI/lattice calculation not available. T054 unchanged.

## 2026-12-12 Addendum 4: junction 12 narrowed, thermal stage passes (no card)
- 2008.01096 §4: m_sigma >~ 3e13 GeV, lambda < 0 from 1e9-1e10 GeV below it, no tree-level threshold rescue; RG above m_sigma can make lambda > 0 for xi^2/alpha of order 1 (demonstration).
- 1507.06912 eq. 15 (reproduced 173.65 GeV): thermal bound M_t < 174.7-175.2 GeV over the seed's T_reh band; measured 172.57 [recall] passes by about 2 GeV (instant reheating; dynamics stricter, figure unread).
- Open: whether Higgs-like preheating drives the Higgs through the lambda < 0 window (lattice calculation not found). T054 unchanged. Doc/NOTE_T054_WHICH_ALPHA1_MODEL_2026-12-11.md.

## 2026-12-11 Addendum 3: vacuum stability in R2 and Higgs-R2 (no card)
- 2206.05926: lambda < 0 above 3.3e10 GeV (m_t 172.76); pure R2 survives preheating for xi <~ 1.6-1.7 [summary]. 2008.01096: scalaron lifts lambda at high energy only in a xi^2/alpha window; no T_reh bound given.
- R2-like corner is stable but too slow for the seed's T_reh; Higgs-like corner is fast enough, its stability uncomputed in the sources read.
- Junction 12 stays open; one field calculation decides it (Higgs-like Higgs-R2 at T_reh ~1e13 GeV).

## 2026-12-11 Addendum 2: mixed Higgs-R2 model (no card)
- 1904.04737: R2 cures Higgs inflation's strong coupling; n_s = 1 - 2/N, r = 12/N^2 kept. Reheating 1e9-1e15 GeV across the family (2207.04924 eq. 92; instant preheating Higgs-like).
- Seed band 53.68-54.83 maps to T_reh 7e12-2e14 GeV (AI arithmetic, BG2012 eq. 4), matching the seed's 1.9e13: a mid-family region, a parameter constraint, not a test.
- Vacuum stability at m_h = 125 GeV not answered in the papers read; ACT n_s tension unchanged.

## 2026-12-11 Addendum: R2 vs Higgs markers (no card)
- Higgs-mass stability bounds (Bezrukov & Gorbunov 2012) with recalled m_t 172.57, alpha_s 0.1180: R2 needs m_h > 115.8, Higgs inflation > 128.4 +- 2; measured 125.2 is 3.2 GeV below the Higgs-inflation bound.
- So the seed's N* favours Higgs inflation while the Higgs mass favours R2 (or a UV-completed Higgs inflation): opposite pressures, neither decisive.
- Future falsifier of seed + alpha = 1: R2 scalaron-clump gravitational waves (advanced DECIGO). Higgs-R2 mixed models not read.

## 2026-12-11 Note: the seed's N* fits Higgs inflation, not minimal R2 (no card)
- Bezrukov & Gorbunov 2012 (1111.4397): own reheating gives N = 54.37 (R2, T 3.1e9 GeV) and 57.66 (Higgs, T 6e13) at k = 0.002/Mpc.
- At k = 0.05/Mpc (minus ln 25, AI arithmetic): R2 51.15 (outside the seed band 53.68-54.83), Higgs 54.44 (inside); seed T_rh 1.9e13 matches Higgs's order.
- T054 unchanged (r band holds Higgs 0.00405). Not UET-distinct; ACT n_s tension shared by both. Doc/NOTE_T054_WHICH_ALPHA1_MODEL_2026-12-11.md.

## 2026-12-11 Brief T054 approved by the author
- Author in chat: "Approve T054". Criteria of a2fa11539 unchanged; approval recorded in the brief header and the claim note. Claim stays L0 until a judged release exists.

## 2026-12-11 Brief T054: r from the 4pi seed, blind prediction for future data (C_SEED_TENSOR_RATIO, L0)
- Author: "Draft r card". Brief Doc/PROPOSAL_T054_SEED_TENSOR_RATIO_2026-12-11.md freezes the criteria; data do not exist yet.
- mu = 1 gives N_* = 53.68-54.83; with alpha = 1 (AI choice) r = 0.00399-0.00416, n_s = 0.96274-0.96353. Judged on the first release with sigma(r) <= 0.002.
- Against free-N_* Starobinsky the gap is below 2 sigma (PASS not UET-distinct); FAIL hits mu = 1 or alpha = 1. Card JSON waits for the data (manifest needs a file); author approval needed.

## 2026-12-11 Search: the 4 pi seed's n_s against SPT-3G and DESI DR2 (no card)
- Field (McDonough & Ferreira 2025; Ellis et al. 2025; Chudaykin et al. 2026): attractor n_s passes CMB-only (Planck+ACT+SPT) and is over 2 sigma low with DESI DR2; the shift tracks tau and the CMB-BAO tension.
- The seed's n_s = 0.963 is the attractor value, so it shares that verdict; the field's escape (w0wa, negative curvature) is closed by the author's constant Lambda and T052. No card (B1); recorded in LITERATURE_MAP_HORIZON_SLOTS.

## 2026-12-02 - Wave HC1: the horizon fixes the holographic constant c = 1 (L1)

- Topic 0.26, page R14; theory problem 4. Code: `core/03_lanes/observation/uet_horizon_capacity.py`, 9 physics tests, 8 mutations caught. Claim `C_HORIZON_CAPACITY_C`.
- Derived: no collapse in the horizon sphere gives c <= 1; dR_h/dt = c/sqrt(Omega_de) - 1, so the area never falls only for c >= 1 (same as w >= -1); hence c = 1, w0 = -0.891 at 0.70.
- Joins the author's choice (horizon of what can be seen) to the registered horizon ledger; the CMB-preferred 0.725 shrinks the horizon today.
- Field has the model (Li 2004 prefers c = 1); AI choice: the bound counts only vacuum energy; no card.

## 2026-12-02 - Wave MB1: when motion turns into burning (L1)

- Topic 0.26, page R12; theory problem 1. Code: `core/03_lanes/observation/uet_motion_store.py`, 10 physics tests, 10 mutations caught. Claim `C_MOTION_STORE`.
- Derived: W - dF = T D + T Sigma; Gamma * duration >> 1 spends ~1/duration (Sivak-Crooks), ~1 burns at once, << 1 keeps a store; freeze-out keeps neutrons.
- Joins 'nothing stands still' to 'must burn': motion faster than relaxation leaves the fuel (R11 loop).
- Field has it (Sivak and Crooks 2012; Grohs and Fuller 2023); model n/p 0.219 overshoots the source's 1/6 (smooth freeze, no decay); no card.

## 2026-12-02 - Wave HR1: knowledge two things share can run heat backwards, and how far (L1)

- Topic 0.26, page R11 section 12. Code: `core/03_lanes/observation/uet_heat_reversal.py`, 9 physics tests, 8 mutations caught. Claim `C_HEAT_REVERSAL`.
- Derived: beta_A Q_A + beta_B Q_B = dI + D_A + D_B; heat cold to hot only by using up I, at most -dI/(beta_cold - beta_hot); bound reachable; classical knowledge works too.
- Joins the author's conflicting frames to the direction of time: a local backward arrow is paid from the frame store of FR1.
- Field has it (Micadei 2019 eq. 5; Partovi 2008); Schulman dispute on large opposite-arrow regions untouched; no card.

## 2026-12-02 - Wave FR1: the store a frame can count, and the price of widening it (L1)

- Topic 0.26, page R11 sections 10-11. Code: `core/03_lanes/observation/uet_frame_store.py`, 13 physics tests, 16 mutations caught. Claim `C_FRAME_STORE`.
- Derived: a frame counts T D of its cells; finer frames count more; Gibbs mixing gives Jaynes' T dS to one frame and 0 to the other; a reading adds T I; read-and-reset falls short by T H(M|X).
- Joins the author's frame (limits, bias, opportunity cost) to the store ledger with traces and burning.
- Field has it all (Jaynes 1992; Sagawa and Ueda 2008, 2009); no Test Card, no data.

## 2026-12-02 - Wave TR1: how much a trace of the past can hold (L1)

- Topic 0.26, page R11. Code: `core/03_lanes/observation/uet_trace_store.py`, 14 physics tests, 16 mutations caught. Claim `C_TRACE_STORE`.
- Derived: trace = store T D; ceiling = Carnot share / Tm = entropy the flow would produce (Rovelli 2022 eq. 6, identity); reached by a reversible engine; fades at 2g.
- Joins the direction of time (page R11), burning (store law) and seeing the past: one ledger.
- Field has the parts; no Test Card, no data.

## 2026-12-03 - Wave CE1: the author's horizon as a ceiling (L1)

- Topic 0.26, page R14. Code: `core/03_lanes/observation/uet_horizon_ceiling.py`, 48 physics tests. Claim `C_HORIZON_CEILING`.
- Derived: Friedmann kept, R_E only bounds; LambdaCDM passes (fill 0.907); constant w != -1 for ever fails both ways; temporary phantom allowed.
- The past verdict depends on the unseen future: a DESI-like past passes only if w returns to -1 soon (0.94 vs 1.05 by future choice).
- Not UET-distinct; no Test Card, no data opened.

## 2026-12-03 - Wave CF1: UET's own psi run into the future under the ceiling (L1)

- Topic 0.26, page R14. Code: `core/03_lanes/observation/uet_psi_future_ceiling.py`, 26 physics tests. Claim `C_PSI_FUTURE_CEILING`.
- Derived: psi rolls to the bottom of U and rho* remains, so the future is Lambda with no chosen rate; the area never falls on the 200 allowed T040-grid runs.
- psi not counted with the vacuum: all pass. psi counted: 93 pass; overdamped psi (m < 1.255 H0) or a large displacement overfills (T040 best 1.013 today).
- Also corrected CE1's today values (exact N = 0). Not UET-distinct; no data opened.

## 2026-12-04 Author answer: a rolling psi is stuff (kind 2)
- Author chose kind 2 in chat: the rolling psi of C1 is not counted in the horizon capacity; only the leftover Lambda (rho*) is.
- Recorded in core/AUTHOR_PROPOSITION.md section 4 and page R14.
- Consequence (from CF1, no new run): the ceiling passes all 200 T040-grid runs and cuts nothing in that family.
- Left open: what law fixes the leftover Lambda (Padmanabhan mode-count route).

## 2026-12-04 Author answer: the capacity of space is fixed before mass
- Author chose 'find the law for Lambda', then 'fixed before mass' (other option: set by the mass that comes in).
- Recorded in core/AUTHOR_PROPOSITION.md section 4 and page R14.
- Consequence: Lambda must come from empty space itself; routes that tie it to the amount of matter are dropped.
- Open: no law yet; Padmanabhan's pure-geometry N = 4 pi gives about 1e-103 at mu = 1 and its reason fails at the author's horizon (MC1).

## 2026-12-04 Reading: laws that give Lambda from empty space
- Author chose 'read field first'. Read 9 routes (Padmanabhan 2013/2016 and Addazi-Meluccio 2026 in passages; the rest abstracts); table in page R14.
- None meets all three author constraints (no matter, one universe, constant): each uses a put-in large number, the age or volume, matter, or selection.
- Closest: a pure count of space (Padmanabhan I_c = 4 pi; integer k ~ S_dS). Padmanabhan's full formula contains matter; read the other way it constrains the inflation scale (about 1e15 GeV, r about 1e-6 to 6e-4, AI recall).
- MC1 still holds: 4 pi needs counting at the Hubble radius, not at the author's horizon.

## 2026-12-04 Author answer: space starts as one Planck sphere
- Author chose 'one Planck sphere' (other option: full capacity from the start). Recorded in core/AUTHOR_PROPOSITION.md section 4 and page R14.
- Consequence: the seed count is Padmanabhan's I_c = 4 pi (mu = 1), not free; Lambda is then tied to the inflation scale (about 1.2e15 GeV).
- Open: 4 pi is counted at the Hubble radius, not at the author's horizon (MC1).

## 2026-12-04 Author answer: seed at the Hubble radius, horizon as ceiling
- Author chose 'separate roles': the 4 pi seed is counted at the Hubble radius, and the author's horizon stays the capacity ceiling (as in CE1).
- Recorded in core/AUTHOR_PROPOSITION.md section 4 and page R14. The MC1 obstacle no longer blocks the 4 pi route.

## 2026-12-04 Wave SC1: the one-Planck-sphere seed sets the inflation scale
- Code: core/03_lanes/observation/uet_seed_count_inflation.py, 91 physics tests. Claim C_SEED_COUNT_INFLATION.
- Padmanabhan's count I_c = 4 pi at the Hubble radius with measured Lambda: V^1/4 = 1.15e15 GeV (1.46e15 with SM g), r = 1.6e-6 to 4.2e-6.
- Matter-like reheating raises V as x^(-1/12); r reaches the bound 0.036 only for x < 1.5e-12. UET's psi: r at most 7.3e-6 (T040 best +8%).
- Reproduces Padmanabhan (5% check, his rho_L formula in the limit). Not UET-distinct; no data opened.

## 2026-12-04 Lambda line closed by the author
- Author chose 'close Lambda, next topic' after the big-picture review. Open root left as a research question: why the seed is exactly 4 pi at the Hubble radius (Planck-scale physics).

## 2026-12-09 Wave SR1: which slot count on the Planck seed survives (C_SEED_RULE_BOUNDS, L1)
- Author asked 'why 4 pi' (after VD1, DC1 in topic 0.12). Seed size is the author's; open part is slots per Planck area mu.
- Code core/03_lanes/observation/uet_seed_rule_bounds.py, 48 physics tests. V^1/4 rises e^59.2 per unit mu.
- r < 0.036 and T_rh > 5 MeV allow mu = 0.326-1.038 (1.276 with kination). mu = 1 and bits (0.361) survive; A/4 and LQG punctures excluded.
- Not UET-distinct. Why one slot per Planck area is still open.

## 2026-12-09 Waves UM1, HE1, BT1, RH1: the Lambda line in one pass (4 claims, L1)
- Plan LAMBDA_LINE_PLAN_2026-12-09.md, approved in chat; summary LAMBDA_LINE_SUMMARY_2026-12-09.md. 239 physics tests.
- UM1: unimodular parent, Lambda = VD1's C by its own equation. HE1: gravity fixes mu eta = 1/2 (half k T per Planck area); mu = 1 = one classical dof.
- BT1: entropy bits need 2 k T ln 2 each. RH1: mu = 1 fixes N_* = 53.7 for any reheating, attractor n_s = 0.963; bit rules fail n_s.
- Risk: recalled ACT DR6 n_s = 0.9743 puts mu = 1 3.4 sigma low; next is a Test Card with the papers read. Not UET-distinct.

## 2026-12-09 Test Card T048: one-slot seed against n_s, PASS at the edge (C_SEED_SPECTRAL_INDEX stays L0)
- Approved by the author before the run. Predicted n_s 0.9627-0.9635 (mu = 1, attractor class).
- ACT DR6 P-ACT 0.9709 +- 0.0038: z = -1.94, PASS (limit 2). CMB-only sets all within 2 sigma.
- Reported: with BAO and lensing (P-ACT-LB) z = -3.17, last ACT column -3.89. The seed survives the CMB, not yet the BAO-led rise of n_s.
- Not UET-distinct. Author decides on L2.

## 2026-12-09 C_SEED_SPECTRAL_INDEX raised to L2 (author)
- Author in chat: 'ยกเป็น L2' after the T048 edge PASS (P-ACT z = -1.94) and the stated BAO tension (-3.2 to -3.9).
- Counts 178: L0 1, L1 142, L2 28.

## 2026-12-09 Wave HK1: the 1/2 k T per slot is the 4D Smarr factor (C_HALF_KT_IS_SMARR, L1)
- Code core/03_lanes/observation/uet_half_kt.py, 56 physics tests. Author asked why 1/2 k T.
- One slot per Planck area gives (D-2)/(4(D-3)) k T per slot: 1/2 only in D = 4 (M = 2TS), so geometry, not equipartition.
- Horizon-frequency oscillators (mu = 42.5) and phase-space states (mu = 0.006-0.011) are excluded by SR1.
- Open: why the cosmic count uses the horizon's Smarr degrees of freedom. Not UET-distinct.

## 2026-12-09 Field map of horizon slots and wave HK2 (correction to HK1)
- Doc/LITERATURE_MAP_HORIZON_SLOTS_2026-12-09.md; code core/03_lanes/observation/uet_half_kt_komar.py, 30 physics tests.
- Correction: with the Komar energy the field uses, K = 2TS in every D, so 1/2 k T per slot holds in any D; HK1's 'only in 4D, not equipartition' came from the ADM mass and is withdrawn.
- Field's reason for I_c = 4 pi: modes born at the Planck transition = surface slots of the Planck horizon (holographic equipartition, or 2D spacetime near L_P); a postulate, called 'the weakest part' by its author.
- C_HALF_KT_IS_SMARR statement corrected, stays L1. Next: check 1703.06144 (one nu for both Lambda and A_s), or stop the Lambda line.

## 2026-12-09 Wave CM1: the 2017 CosmIn model (C_COSMIN_2017_ONE_NU, L1)
- Code core/03_lanes/observation/uet_cosmin_2017.py, 33 physics tests; paper's nu = 6.2e3 reproduced, closed form checked against the full expansion history.
- One nu for Lambda and A_s holds only with c1 = 1.51 (c1 = 1: Lambda x11.9; c1 0.5-2 spans 3.6 dex).
- Its spectrum is scale invariant: n_s = 1 is 8.4 sigma (Planck 2018) and 7.7 sigma (ACT P-ACT) away; the no-inflation route is excluded as written.
- So the seed keeps an inflationary stage (the T048 picture). Not UET-distinct.

## 2026-12-09 Λ line paused (owner)
- State and resume points recorded in Doc/LAMBDA_LINE_SUMMARY_2026-12-09.md (section "Paused").

## 2026-12-09 Author: a "คิวบิต" pays two kills
- Owner chose two kills (clearing a slot for the copy, then the bit's death): 2 k T ln 2 per bit lifecycle, recorded in core/AUTHOR_PROPOSITION.md §4.
- This closes BT1's energy factor 2 for bits counted from the entropy; that count (mu = 0.361) still fails n_s (RH1), so the data-favoured seed stays mu ≈ 1 with 1/2 k T per slot.
- No new calculation (the words settle it). C_SLOT_BITS note updated, level unchanged.

## 2026-12-09 Wave TH1: two horizons, two jobs (C_TWO_HORIZONS, L1)
- Code core/03_lanes/observation/uet_two_horizons.py, 36 physics tests. Author: the two horizons are not the same; research it.
- Apparent (Hubble) horizon: T dS = -dE exactly at every epoch, the edge where behaviour's heat is booked.
- Event horizon (author's 'what can be seen'): records 0.21 of the heat today and tends to exactly 1/4 for ever, though 16.7 vs 14.5 Gly converge.
- Seed count belongs to the apparent horizon, capacity to the event horizon; same only in pure de Sitter. Not UET-distinct.

## 2026-12-09 Wave HJ1: how the two horizons join (C_HORIZON_JOIN, L1)
- Code core/03_lanes/observation/uet_horizon_join.py, 50 physics tests. Author: 'Research the join'.
- With no phantom future: booked (R_A) <= reachable (R_E) <= final capacity (c/H_L), all meet at the end.
- Booked share of the final capacity = Omega_Lambda(a) exactly (0.685 today); reachable share 0.905.
- A phantom future (w < -1) puts the ledger outside the reach: the chain is the null energy condition. Not UET-distinct.

## 2026-12-09 Wave PH1: phantom dark energy is not phantom behaviour (C_PHANTOM_NOT_BEHAVIOUR, L1)
- Code core/03_lanes/observation/uet_phantom_total.py, 34 physics tests. Author: 'Research phantom next'.
- The horizon chain needs total w >= -1; total w = Omega_DE w_DE, so dark energy may dip below -1.
- DESI-like CPL: w_DE to -1.48, total w never below -0.535. UET psi: 40/200 runs apparent phantom (to -1.061), 0/200 total.
- Breaks only for w_DE < -1/Omega_DE (-1.43 today) or a phantom future. Not UET-distinct.

## 2026-12-09 Wave WC1: why the capacity never shrinks (C_CAPACITY_NEVER_SHRINKS, L1)
- Code core/03_lanes/observation/uet_wald_capacity.py, 53 physics tests. Author: 'ต่อเลย' after PH1.
- Wald entropy of the event horizon = Einstein-frame area; there dH_E/dt_E <= 0 if F > 0 and kinetic energy > 0.
- Observer's H can rise (89 of 2000 random states) but the capacity's entropy cannot fall; 200/200 grid runs confirm.
- The ledger (apparent horizon) is frame-dependent (4e-4 today); the capacity is not. Not UET-distinct.

## 2026-12-09 Wave LF1: the ledger balances in the Einstein frame (C_LEDGER_EINSTEIN_FRAME, L1)
- Code core/03_lanes/observation/uet_ledger_frame.py, 53 physics tests. Author: 'Research the frame'.
- Observer's frame + Wald entropy: heat/flux = 1 + Fddot/(rho_m + pi^2); 0.93 to 1.08 on 155 grid runs.
- Fddot < 0 in every run for part of the time, so the mismatch is not entropy production.
- Einstein frame balances exactly (1e-15). Capacity is frame-free, ledger picks the Einstein frame. Not UET-distinct.

## 2026-12-09 Author decision: behaviour is booked where gravity is fixed
- Author chose 'Gravity fixed' (Einstein frame) after LF1; recorded in core/AUTHOR_PROPOSITION.md section 4.
- There the ledger balances exactly; masses vary as F^-1/2 instead. Predictions unchanged (booking choice only).
- Horizon line now: capacity frame-free and never shrinking (WC1); ledger exact in the chosen frame (LF1).

## 2026-12-09 Wave MR1: mass ratios move only through the portal (C_MASS_RATIOS_PORTAL_ONLY, L1)
- Code core/03_lanes/observation/uet_mass_ratio_drift.py, 44 physics tests. Author: 'Masses scale together'.
- Gravity's coupling scales all SM masses alike; only the nucleon portal moves mu = m_p/m_e.
- One psi + g_c at the MICROSCOPE bound: |Delta mu/mu| at z = 0.89 = 1e-9 to 1.2e-6; today up to 1.5e-16 per yr.
- That is the size quasar and clock data reach: a Test Card candidate (not run). Mechanism not UET-distinct.

## 2026-12-09 Brief T050: m_p/m_e with one psi as dark energy and portal (no card yet)
- Doc/PROPOSAL_T050_MU_DRIFT_2026-12-09.md: CONSTRAINT card on g_c (consistency check), methanol z = 0.886 + clocks.
- Forecast disclosed: best point -3.3e-7 vs about 1e-7 (methanol, ~3.3 sigma) and 4.8e-17 vs 36e-18 per yr (clocks).
- Warning: tests g_c at its bound, against the author's 'not a fifth force' (g_c = 0); cannot separate UET from the field.
- Awaiting author: approve the brief and two downloads (0.20 MB, 0.47 MB).

## 2026-12-09 Card T050 drafted (C_MU_DRIFT_ONE_PSI, L0; DRAFT, not run)
- Author approved brief + downloads ('Approve both'); excerpts of Kanekar 2015 and Lange 2021 registered (d397df475).
- Kanekar 2015 has three values; the brief did not fix one. Primary proposed after reading: the 3-line fit (authors' "most reliable").
- Disclosed pulls: methanol +0.1 / -0.4 / -5.2 sigma (12 GHz line, flagged by the authors); clocks +1.6 sigma.
- Script t050_mu_drift.py refuses to run before approval and checks sha256. Awaiting author approval of the card.

## 2026-12-09 T050 PASS (C_MU_DRIFT_ONE_PSI stays L0)
- Author approved 'Approve, 3-line fit'; one run (23c18ab45): methanol 3-line pull +0.13 sigma, clocks +1.56 sigma.
- Reported: 60/48 GHz -0.37 sigma; with the 12 GHz line -5.19 sigma (source flags that line for systematics).
- g_c at the MICROSCOPE bound survives mu data in the one-psi lane; clocks ~1.3x better would test it.
- Not UET-distinct: g_c = 0 (author) and the field also pass. Next: author decides on L2.

## 2026-12-10 C_MU_DRIFT_ONE_PSI raised to L2 (author: 'ยก L สองเลย')
- Evidence R_T050_MU_DRIFT (PASS: methanol 3-line +0.13 sigma, clocks +1.56 sigma).
- Limits kept on the record: primary value chosen after reading; 12 GHz value -5.2 sigma; clock close to 2 sigma.
- Not UET-distinct: g_c = 0 (author's reading) and the field also pass. Counts 187 (L0 1, L1 150, L2 29).

## 2026-12-24 R22: the place we cannot return to (sandbox, L0, no claim)
- Author: energy does not vanish into information; what goes is the real position in the universe, to which the Earth would have to come back too. Recorded in core/AUTHOR_PROPOSITION.md section 4.
- Leaving is free, returning is not: a system cannot shift itself from within. That is the law from which Einstein got E = mc^2 in 1906; the author reads its other side.
- Energy to stop: F = (g - 1) M + sqrt(mu^2 + (g v M)^2) - mu, with a partner mu that carries the motion on. Chemical stores hold 1/1500 or less of the need at 370 km/s.
- Those inside cannot tell that the whole has moved; only a message from outside (the CMB dipole) tells.
- Limits: no absolute place; curved space (Wisdom 2003) is debated; expansion and horizons not yet put in. All equations known.

## 2026-12-24 R24: still returnable? energy left, place and picture from one law (sandbox, L0, no claim)
- One law, D p/d tau = -k: what is sent out carries mass away, pushes, and is what others see. Turning still possible <= ln(M/M0).
- Constant expansion: farthest place still reachable is q c/H alone, sqrt(q) c/H pushing on something huge, q = F/(F + 2 M0); light reaches c/H, the horizon. Home, seen at redshift z, is still within reach only if z < q (or sqrt q).
- Burning alone does not make a place unreachable for good: that needs expansion, a needed burning p (then F^2/(2 M0 c p) at most) or too great a speed. Waiting loses the place too.
- Limits: given spacetime only, not what bends it; near black holes not done; pieces known, the short forms not found in the papers read.

## 2026-12-24 R25: the place a body holds (sandbox, L0, no claim)
- The law of R24 is not a separate law: Einstein's equation, worked out from scratch for a radiating, accelerating body with Lambda (Podolsky 0806.2966), demands light that carries away exactly -dm/du of energy and alpha m of momentum.
- A lone body holds the volume V = M/(2 rho_Lambda); energy F sent away loses F/(2 rho_Lambda c^2), 0.95 cubic km per joule, when the light passes the edge.
- Summed: a''/a = H_Lambda^2 (1 - phi), phi the share of space held (0.23 today; 1 at z = 0.63). Burning turns a lasting hold into one that fades as 1/a. Light past the cosmic horizon adds area worth F/T.
- Limits: needs a constant Lambda; lone bodies; sizes far too small to measure; all pieces known. The second law, the need to burn and the limits of ways are not given by the space equation.

## 2026-12-24 R26: why usable energy falls (sandbox, L0, no claim)
- F = T D(state in the region still within reach || thermal there); the region only shrinks, D cannot grow, so F only falls while energy stays the same. No separate second law is put in.
- It is lost for good under the same three conditions that make a place unreachable in R24: expansion, a need to burn and so an end, or running away. Expansion for ever and an end of life give the same shape of region.
- Chain of 240 springs: full reach keeps 100 %; short reach loses all and gets all back after the echo; an end of life or running away never gets it back; 494 random looks, no rise.
- Not explained: the direction of time (put in), the high usable energy at the start, entropy proportional to area (Jacobson's input). All pieces known.

## 2026-12-24 One page for the author: what goes is the place we cannot return to
- R22, R24, R25 and R26 told as one story, with the equations, what would change in the six premises of paper 1, what is not firm and how to check it by hand. L0; the author decides what, if anything, enters the core. Doc/PHYSICS_BASE_ONE_PAGE_TH_2026-12-24.md.

## 2026-12-24 The author read the one page: not right yet
- Energy only changes; when a mass has decayed away its energy is still in the universe, and what comes later can still use it. Going up against gravity can draw on energy from elsewhere. The page speaks for one body only.
- Words recorded in core/AUTHOR_PROPOSITION.md section 4; the page carries a notice; R24-R26 hold for one body with nothing coming in. To be rewritten with many bodies, earlier and later, once the author confirms the reading.

## 2026-12-24 The one page, draft 2: energy is passed on (sandbox, L0, no claim)
- The author confirmed the reading ("ใช่ เขียนใหม่"). Usable is said of energy and of who would use it: light the Earth sends out is 0 % usable on the Earth and 98.6 % usable in cold space (Petela's share).
- Used by all in turn + T_c x disorder = usable at the start; the place a body holds passes on with the energy; rising against gravity draws on energy from elsewhere, and the height serves those who come later.
- R24-R26 carry a note that they speak for one body. All pieces known; sandbox/return_to_place/passed_on.py.

## 2026-12-24 The one page, draft 3, and three L1 claims
- The author accepted draft 2 ("ตรงแล้ว ทำต่อ"). Its relations are in core code with physics tests: C_ENERGY_PASSED_ON, C_PLACE_PASSES_WITH_ENERGY, C_STILL_RETURNABLE.
- One statement of draft 2 was wrong (AI): together all get no more than was usable at the start. Users that burn what they gain hand it on as heat, so the same energy is used again: 1.95 J for a joule of sunlight used on the Earth and then in cold space.
- Draft 20 of the theory text proposed, not applied: Doc/PROPOSAL_THEORY_DRAFT20_2026-12-24.md.

## 2026-12-24 R27: used again, field and data (no card, no data opened)
- Hewitt, McKenzie and Weiss 1975 had the limit and the logarithm; credit corrected.
- Hurricane dispute (Bister and Emanuel against Makarieva and others): a gas cycle summed leg by leg gives used/sea = (Ts-To)/To; the critics' own equations give the same ratio. They differ in what is held fixed, which the law does not say.
- Published spread of exchange coefficients makes the two bounds 0.7 sigma apart: below the minimum for a card.

## 2026-12-24 R28: how much the later one catches (C_CATCH_BY_MATCHING, L1)
- The gap named in R27: for things without life the opening k and the burning g fix the share caught, 4kg/(k+o+g)^2 in step; the best burning is as fast as the opening, faster for rougher arrivals.
- An empty thing cannot take what comes in step but takes heat best. A line for the theory text is proposed on the page, not applied.

## 2026-12-24 R29: the catching law and real data (no card, no data opened)
- Gulfs fail the screen: opening and friction of Hudson Strait come from size and a numerical model, the arriving energy is not separable, and near the match the share hardly depends on the inputs (30 % in the ratio, about 3 % in the share).
- The field has tested the share in light (26 dB at the match, Cai and others 2000) and sound (Romero-Garcia and others 2016). Credit to the formula, not to UET; level unchanged.
- Open and ours: do things without life sit near the match? The theory does not say yet.

## 2026-12-26 R30: sinking through layers, the author's picture against physics (reading only, L0)
- The author asked for one page after rejecting two drawings. The picture was found in their own chats of May and October 2025, never read before by the AI. Claude Opus 5.6.
- Read "down" as "forward in time" [AI, not confirmed] and most of it is general relativity. "Opening the map" = each unit of time is paid for: clocks do cost usable energy; that a black hole dies each second does not fit.
- Six points that do not fit what is measured are listed. The AI's earlier word on Hawking radiation for one who falls in is corrected.
- Next question: the least usable energy to open one layer, and who pays.

## 2026-12-26 R30, second part: what one layer costs and who pays (L1, core wave LC1)
- The author confirmed the key: sinking is going forward in time. The page now answers the question it ended with.
- Sinking is free; telling before from after is paid once, at least 4.5 k T0; what falls into black holes pays most. The hole receives and grows, it is not what is used up.
- The author confirmed "opening the map" = making before and after separable. Corrected: the floor needs a steady state; a viewer who knows the start needs nothing burnt in the film.

## 2026-12-26 R30, third part: knowing how the story began (L1, core wave KS1)
- Such knowledge is a trace, and a trace needs an empty place: at least 0.64 kT of usable energy stands behind it for 1 percent error. It must be there, it need not be used up.
- Three ways side by side: a candle 4.50, a drop that forgets 3.61, a swing 0.64 kT. With the one who wipes and writes in the film, 4.50 again.
- The author's first kill (clearing a slot) matches the emptied page [AI].
