# Core update log (Research Standard v2)

Format: docs/STANDARD.md section 9. Earlier Core history stays in `08_history/update_logs/`.

## 2026-12-19 T056 drafted: the ERA5 route for the BAM lag
- Owner chose the ERA5 plan and "ร่างการ์ด T056 ไว้ก่อนเลย". t056_era5_bam_lag.py fixes bands, level, anomalies, lag search and year bootstrap before any download. Claude Opus 5.5.
- Same criteria as T055. On 45 synthetic years the method recovers 11.3-12.6 d (field) and 5.6-5.8 d (store law); both resolvable.
- Contracts for T055 and T056 added (the T055 script had none). Waiting: approval, CDS account, download permission.

## 2026-12-18 T055 drafted: measured BAM lag against the two damping placements
- Owner opened Thompson-Barnes 2014 and reported a heat-flux-versus-gradient lag panel (values unseen). Brief committed first (bed429cb8). Claude Opus 5.5.
- T055 (CONSTRAINT, DRAFT): PASS if the lag is 3.7-6.9 d (store law), FAIL if 8.5-17.7 d (field placement), reading uncertainty at most 1 d. Data stub BAM_TB2014_LAG is PENDING until approval.
- Waiting for the author's approval; then the owner reads the lag and the script runs once.

## 2026-12-18 SW8: the gradient-to-storm lag tells where the damping sits (L1)
- Owner chose "Derive the lag". uet_damping_split_lag.py; noise-driven linear pair, Lyapunov covariance and expm lags. Claude Opus 5.5.
- Same BAM frequency (0.05 per day^2) and decay (0.25 per day): damping on the gradient (Thompson-Barnes) gives a lag of 11.7 d, damping on the storms with tau_b 40 d (store law) gives 5.8 d; ranges 8.5-17.7 versus 3.7-6.9 d over the AI's noise and constants.
- 82 physics tests; C_SW8_DAMPING_SPLIT_LAG at L1. Not yet confronted: the measured BAM lag is still to be read.

## 2026-12-18 Observed BAM lag: not found in readable texts
- Owner chose "Find the lag". Three searches; Moon 2021 drops the lag (one second-order equation); Marcheggiani 2022 and Novak 2017 give a phase portrait, not days. Thompson-Barnes 2014 full text not readable here. Claude Opus 5.5.
- Next options: the owner opens Thompson-Barnes 2014 lag figures, or ERA5 download (permission needed); derive the noise-driven lag first so data cannot steer it.

## 2026-12-18 r versus the radiative time: where the fast damping sits
- Owner chose "Compare r". Thompson-Barnes r about 4 d; Held-Suarez radiative time 40 d; about 90 percent of the BAM damping is not radiative. Claude Opus 5.5.
- The field puts it on the gradient (vertical motion); the store law puts it on the storms (self-limit). Same frequency and decay, different lag (rough guess 5 d versus 9 d, not a result).
- Next: find the observed gradient-to-heat-flux lag in the BAM, then a physics brief before any calculation.

## 2026-12-18 Lag check: the field's two-variable oscillator already fixes the lag
- Owner chose "Check the lag". Moon et al. 2021 eqs. 34-35 write Thompson-Barnes 2014 as two variables (heat flux, gradient), so the lag is fixed by the field's model; Novak 2017 and Marcheggiani 2022 observe the loop. Claude Opus 5.5.
- AI error recorded: the note had called Thompson-Barnes one-variable. Verdict on (a): B1 yes, no card.
- What remains is (b): the field fits recovery time r with no eddy self-damping; the store law fixes tau_b from outside. Question: does fitted r equal the radiative time?

## 2026-12-18 Note: what the store law fixes that the field leaves free (no calculation)
- Owner chose "Back to core" after the annulus check (Pedlosky's scaling is the field's). NOTE_CORE_FIXED_NUMBERS_2026-12-18.md. Claude Opus 5.5.
- Candidates in words: (a) phase lag between gradient and storms from frequency, damping and the external refill time; (b) self-limit share of the damping (a consistency bound); (c) period trend with forcing (risk: storms make part of their gradient).
- AI pick (a); first check whether Thompson-Barnes or Moon already report or fix the lag.

## 2026-12-18 Field map: L-H hysteresis versus dithering (no card)
- Owner chose "Map hysteresis data". LITERATURE_MAP_LH_HYSTERESIS_DITHERING_2026-12-18.md. Claude Opus 5.5.
- The field already has SW7's result: Ball, Dewar and Sugama 2002 find oscillatory (dithering) transitions non-hysteretic, hysteretic ones damping-controlled. SW7 reproduces it (L1).
- No paired data (dithering or not, with hysteresis width) found; ST40 plans a hysteresis campaign. No card.

## 2026-12-18 SW7: zonal flow keeps hysteresis only with steady turbulence (C_SW7_ZONAL_HYSTERESIS, L1)
- Owner chose "Zonal-flow check". The flow caps the turbulence at E*, so the drain is fixed at c tau E*; band iff c tau E* > P_plus - P_hi, stricter than SW6 (concavity).
- Existence is not enough: in SW4's example the band 7.17-7.30 exists but the state dithers (margin -1.1e-3) and both starts end quiet. 5 of 5 AI grid sets with steady turbulence show hysteresis.
- So dithering erases the memory; hysteresis needs a steady turbulent state near the transition. This explains SW4's "none found".
- 43 physics tests; contract zonal_hysteresis_formal. Not UET-distinct.

## 2026-12-18 SW6: L-H hysteresis from the drain alone (C_SW6_LH_HYSTERESIS, L1)
- Owner chose "Test L-H hysteresis". SW4 without zonal flow: turbulence drains the gradient below the shear-kill level and survives above the exit root P_plus.
- Hysteresis iff c tau |G'(P_plus)| > inv_k; band [P_plus, P_up], P_up closed form. det = -(E/tau) H'(E), same rule as SW5: no added supply term needed.
- AI first guess (iff P_up > P_plus) was wrong; P_up >= P_plus always; a test caught it. Example width 0 to 112 percent with inv_k, so ST40's 10 percent is in range but untested.
- 66 physics tests; contract lh_hysteresis_formal. Not UET-distinct.

## 2026-12-18 SW5: a consumer that raises its own supply (C_SW5_SELF_SUPPLY, L1)
- Owner chose "Derive in core" after the blind seasonal BAM line stopped (summer storms partly make their own gradient; Hadas 2026). Supply term (P0 + a s(E) - P)/tau with capped s(E).
- det = -g E H'(E), trace < 0: no cycles. More storms at the same forcing; AI example keeps 0.25, 0.29, 0.40 of the storms when forcing excess drops fourfold (help 0, 0.5, 0.9 of A_c).
- Slower swing at a given storm level. For a > A_c = inv_k/g + c tau: subcritical onset, hysteresis, storms kept below threshold (fold 0.13 vs Pc 1).
- 130 physics tests; contract self_supply_formal. Not UET-distinct; no data comparison.

## 2026-12-17 SW4: the exit term is a growth that peaks in the resource (C_SW4_EXIT_TERM, L1)
- Owner chose "Test the exit term". G(P) = g (P - P_c) - h P^2 (Kim-Diamond mean-shear form; substrate inhibition). SW1 already allowed any G.
- Quiet state E = V = 0 has eigenvalues -1/tau, G(P0), -gamma: H-mode is stable exactly when G(P0) < 0. Window = [Hopf entry, G(P0) = 0 exit]; AI example 1.65 to 7.17.
- Full ODE in 5 of 5 draws: steady below entry, cycle mid-window, quiet above exit (the L, dithering, H order, qualitative). No hysteresis found; ST40 reports up to 10 percent (two plasmas).
- 45 physics tests; contract exit_term_formal. Not UET-distinct.

## 2026-12-17 Field map: L-H dithering against SW3 (no card)
- Owner chose "Map L-H data". Map core/03_lanes/persistence/LITERATURE_MAP_LH_DITHERING_2026-12-17.md (ST40, EAST, AUG, DIII-D, HL-2A). Claude Opus 5.5.
- SW3 matches the onset (cycles start as heating passes a threshold, predator-prey phase) but not the window: experiments exit to steady H-mode at higher power; SW3's cycle never ends.
- Frequency needs a, b, K (not measured), so any comparison would be a fit; mapping is AI_GUESS. No card.
- Next: is the field's exit term (suppression by the steepening gradient) itself a store-law term?

## 2026-12-17 SW3: the cycle term is a finite transfer capacity (C_SW3_CYCLE_TERM, L1)
- Owner chose "Find the cycle term". Saturating transfer T(E) = E/(1 + E/K) from turbulence to zonal flow (same T on both sides, energy kept).
- Escape feedback D = a V (E/K)/(1 + E/K)^2 - inv_k E; Hurwitz margin can vanish only if D > 0; supply raises D, so heating crosses a Hopf point (paradox of enrichment). Hopf found in 20 of 20 draws.
- Nonlinear check: settles at 0.97 of the Hopf supply, sustained swing (0.41 relative) at 1.03 in the AI example.
- 65 physics tests; contract cycle_term_formal. Store-law reading: no new kind of term (SW1 already had saturating intake). Not UET-distinct.

## 2026-12-17 SW2: gradient, turbulence, zonal flow (C_SW2_THREE_STORE_SWING, L1)
- Owner chose "Three-store wave". Turbulence level is fixed by the zonal-flow balance, E* = gamma/b, not by the gradient.
- A2 = gamma G0 + (gamma/b)(1/tau - gamma)(c g tau + inv_k): SW1's constant-free G0/tau exactly when flow damping = refill rate.
- A1 A2 - A3 > 0 always: the store law with three stores gives only damped swings. L-H dithering cycles need an added term (Kim-Diamond mean-shear suppression); that term is outside the store law as written.
- 80 physics tests; contract three_store_swing_formal. Forms are AI choices. Not UET-distinct.

## 2026-12-17 Field map for SW1 swing data (no card)
- Owner chose "Map swing data". Map core/03_lanes/persistence/LITERATURE_MAP_STORE_SWING_DATA_2026-12-17.md. Claude Opus 5.5.
- Finding in words: eat-to-grow consumers (G = e u - m) cannot have u' = 0 with G' != 0, so every biological swing is the field's own chemostat Jacobian (B1). The constant-free swing belongs to gradient-driven instabilities (BAM).
- Plasma L-H dithering (400-800 Hz on ST40) is gradient-driven but has a third store (zonal flow). AI hope that chemostat data would help was misplaced.
- Next: three-store wave (gradient, turbulence, zonal flow), or search ocean eddy saturation and annulus vacillation.

## 2026-12-17 SW1: swing of any store on a refilled resource (C_SW1_STORE_RESOURCE_SWING, L1)
- Owner chose "Run the wave". dR/dt = (R0-R)/tau - F u(R), dF/dt = F (G(R) - inv_k F): exact det = G/tau + G F u' + (R0-R) G'/tau.
- Linear growth and resource-free intake: det = G(R0)/tau for any self-limit, so RC4's sigma_E/tau_b is one case of the layer-3 store law; the Monod chemostat gives the field's D (S0-S*) mu'(S*).
- Saturating intake brings the self-limit back, but only 0.1-14 percent over a hundredfold inv_k in the AI example. Damping floor 1/(2 tau) sets where a swing exists (Mars).
- 120 physics tests; contract store_resource_swing_formal. Forms of G, u are AI choices. Not UET-distinct.

## 2026-12-16 RC1: heat-transport routes on one Carnot contrast (Q1 reopened, topic 0.10)
- Author reopened Q1 ("Reopen Q1"). Route equation dF_i/dt = g_i F_i (eta - theta_i - F_i/k_i) on the two-box climate (AI_GUESS mapping, so a wave, not a card).
- Threshold routes follow Tilman: lowest theta pins eta, d eta/d forcing = 0 (the field's baroclinic adjustment). Self-limited routes coexist and eta rises with forcing (0.51 in the AI example; flux-gradient end, Gallet-Ferrari).
- Work = friction at steady state; pinned system is right of the work peak iff theta_min < eta_W. 102 physics tests; C_RC1_TRANSPORT_ROUTES_COMPETE at L1. Not UET-distinct.
- Next: the discriminating observable is the contrast's response to forcing (seasonal or paleo gradients); needs a field map of supercriticality data before any brief.

## 2026-12-16 Parameter-count test settled in words: a tie by construction (no calculation)
- Owner chose "Parameter-count test". The seven store-law cards T002, T007, T008, T009, T017, T021, T043 all have free_parameters = [] and use exactly the field's formula (R-method, Tilman R*, Mestel cooling, secular equilibrium, Hartwell-Unger division, lighting succession), so per dataset the UET and field fits have the same parameters and AIC; a statistical count can only tie.
- What differs is the number of separate laws: one store/abundance law (N = b tau, tau = integral dF/P) covers six field results that are usually taught separately. That is the common-language gain, stated, not measured.
- A measured gain would need a transfer test: the same law, with no new fitted value, applied to a system where the field has no ready formula.

## 2026-12-16 Two-field test search: hurricane landfall decay brief stops at B1 (no card)
- Owner asked for a test that joins two fields. Screened PF1/LA1 (climate x plants), openness (engines x climate), shared store (information x thermo), hurricane decay (meteorology x store law): the field already joins each.
- Brief core/03_lanes/persistence/PROPOSAL_TC_LANDFALL_DECAY_2026-12-16.md with field map LITERATURE_MAP_TC_DECAY_2026-12-16.md: Wang & Toumi 2022 and Chen & Chavas 2021 already model a storm as enthalpy supply minus frictional burn, which is C_L3_ONE_STORE term by term. B1: UET reproduces the field; no card.
- Reading: UET's measurable gain must be fewer fitted parameters or one language over several field models, not a new effect. No data opened.

## 2026-12-16 BR1: layer-2 burn law for any matter in any thermal bath (C_BR1_BURN_LAW_ANY_BATH, L1)
- The link from layer 1 to layer 2 under v3. The psi-free links that already existed (C_HORIZON_LEDGER, C_LEDGER_ANY_MATTER, C_B7) covered horizons and a linear oscillator; BR1 covers ordinary baths (stars, cells). Correction: on 2026-12-16 I told the owner the 1 -> 2 link was broken; that overstated it.
- Davies generator with detailed balance, any spectrum: F - F_eq = T S(rho || rho_eq), sigma >= 0 (Spohn), dF/dt = -T sigma (second route converges at second order), relaxation to Gibbs, oscillator limit d<n>/dt = -gamma (<n> - N).
- Six v1-route claims (C_L2_FROM_ACTION, C_L2_SECOND_LAW, C_L3_FROM_ACTION, C_L3_SUPPLY, C_B6, C_B8) are labelled as not derived from v3; their levels are unchanged.
- Rates are not fixed. Weak coupling and thermal baths only. Code uet_burn_law_any_bath.py, 6 physics tests, contract burn_law_any_bath_formal. Not UET-distinct.

## 2026-12-16 Theory Card v3 approved in place of v1
- Owner: "Approve v3" in chat. core/theory_card_v3_draft.json now has status APPROVED and an approval block (author, chat). Its equations are L1 on the C_FR1 derivation; nothing has been confronted with data yet.
- core/theory_card.json (v1) still has version 1, with one sentence added to its note saying it is superseded. The checker reads only that path, and 50+ frozen Test Cards reference v1, so v1 stays there as their reference.
- Open: teaching the checker to read v3 as the card in force needs a separate approval (gate change). The sign of mu2 and the effect on parallel card v2 also stay open.

## 2026-12-16 Theory Card v3 drafted (DRAFT, not approved)
- Owner said "Draft the card". core/theory_card_v3_draft.json and THEORY_CARD_V3_DRAFT.md: v1 restricted by the four author decisions (g_c = 0, xi_c < 0, psi not new, k = 0); no new term.
- Gravity: f(R) = (R - 2 Lambda_eff)/(2 kappa) + a (R - R_c)^2 theta(sign(xi)(R - R_c)), a = 1/(12 kappa M0^2); checked against C_FR1's f_of_R at 200 points (9e-16).
- Matter: Standard Model as given with s(psi) = 1; chi without portal. Parameters left: kappa, Lambda_eff, R_c, M0, sign(xi).
- No difference from the known class; k > 0 lanes keep v1 and their levels. v1 stays in force until the author approves.

## 2026-12-16 Author decision: psi has no motion of its own, k = 0 (no card, no calculation)
- Owner chose "No motion (k = 0)" over keeping k > 0. Recorded in AUTHOR_PROPOSITION.md section 4.
- By C_FR1 (L1): the card is metric f(R); with g_c = 0 and xi_c < 0 it is exactly GR + Lambda if mu2 >= 0, with an R^2 branch only below R_c if mu2 < 0. m_psi as a propagating mass no longer exists; open: sign of mu2 and lam/(eps xi^2).
- Earlier k > 0 work (thawing dark energy, T040, T041, BG1-BG3) is a lane the author did not choose; levels kept, nothing removed.
- Theory Card not edited: a card version with k = 0 needs the author's separate approval.

## 2026-12-16 FR1: psi as curvature: with no psi kinetic term the card is f(R) (C_FR1_PSI_AS_CURVATURE, L1)
- Brans-Dicke form: omega = kappa k F/(4 eps xi^2 delta^2), so f(R) (omega = 0) is k = 0; epsilon -> 0 removes psi. The AI guess (epsilon = 0 is f(R), meV lab bound on m_psi) was wrong.
- k = 0: f = (R - 2 Lambda)/(2 kappa) - eps rho_star + eps X^2/(4 lam) theta(X); GR on one side of R_c = 2 Lambda + kappa mu2/xi, R^2 (Starobinsky form) on the other, scalaron m^2 = (lam kappa/(eps xi^2) - R_c)/3.
- With xi_c < 0 and mu2 >= 0: R_c <= 2 Lambda < R everywhere, so psi = 0 and the theory is exactly GR + Lambda; no propagating scalar, no psi mass to bound.
- k = 0 is an AI restriction for the author's "not a new field"; not on the Theory Card (author's decision). Code uet_psi_as_curvature.py, 7 physics tests, contract psi_as_curvature_formal. Not UET-distinct.

## 2026-12-16 Author answer: psi writes something that already exists (no card, no calculation)
- Owner chose "Something that exists" over "A new field" in chat. Recorded in AUTHOR_PROPOSITION.md section 4. Consistent with 2026-11-17 and "nothing new in the universe".
- AI reading, unchecked: the Theory Card's degenerate point epsilon = 0 (no psi kinetic term) is the form nearest to metric f(R), which the field shows equals Brans-Dicke omega = 0 [recall, Sotiriou-Faraoni 2010]; then psi would be curvature written as a field.
- Which existing thing psi writes is not chosen yet. Theory Card unchanged.

## 2026-12-16 Author answer: psi is neither dark energy nor dark matter (no card, no calculation)
- Asked which role fixes m_psi (dark energy ~1e-33 eV / fuzzy dark matter 1e-22..1e-19 eV / neither); owner answered "neither" and that UET adds nothing new to the universe. Quoted in AUTHOR_PROPOSITION.md section 4.
- Found first from the records: with g_c = 0 (beta_s = 0) and only vacuum differences gravitating, m_psi has no forced floor (route-B loop gone; xi loop ~1e-33 eV sqrt|xi_c|).
- Consequence: psi-as-dark-energy (C1-C3, T040, T041) and psi-as-dark-matter (route A, BG1-BG3) are AI mappings, not the author's meaning; their levels stand, nothing removed. m_psi is not fixed by a cosmological role.
- Open (author's): is psi in the equation a new field, or a way of writing something that already exists (2026-11-17)?

## 2026-12-16 Author decision: xi_c < 0 (dense matter calms psi; no card, no calculation)
- Owner chose "Calms it (xi_c < 0)" in chat among three AI-offered readings (calms / wakes / undecided). Recorded in AUTHOR_PROPOSITION.md section 4.
- From recorded physics (Addendum 3, C_QH3, C_SC1): m_eff^2 = m^2 - xi_c kappa (rho - 3p) grows in matter, so psi relaxes to zero there.
- Consequences: no neutron-star scalarization and no e+e- growth of frozen psi; early gravity stronger by 1/(1 + xi_c psi_i^2), fading in the matter era; a fixed CMB angle needs a higher H0.
- Allowed range now about -2.5 <~ xi_c < 0 (BBN side). Stable branch of the field's DEF class; not UET-distinct. Theory Card unchanged.
- Layer-1 free values left: |xi_c| and m_psi (g_c = 0 and the sign of xi_c are the author's).

## 2026-12-15 Author decision: g_c = 0 exactly (no card, no calculation)
- Owner chose "Exactly 0" in chat among three AI-offered readings (exactly 0 / small but nonzero / only through gravity). Recorded in AUTHOR_PROPOSITION.md section 4.
- Consistent with 2026-11-17 (space structure is not a fifth force) and with route B (2026-12-10/11): route B gives where psi enters each mass; g_c = 0 gives s(psi) = 1, so no mass moves.
- Consequence: every fifth-force and drifting-clock search reads zero at any precision (MICROSCOPE, Yb+, methanol). A fixed prediction, but the same as GR plus dark energy; not UET-distinct.
- What can still separate UET from the field in layer 1: the sign of xi_c and m_psi. Theory Card unchanged (g_c stays a listed parameter; its value is the author's).

## 2026-12-13 Dark-matter line: updated summary and a correction (no card)
- Correction: "T046 (CMB + BAO)" in the 2026-12-12/13 ledger was a brief only (topic 0.3, never drafted; T046 is the 0.2 spin-pair card), for massless psi; dark-matter psi has G_rec = G0, so CMB + BAO cannot test its xi_c sign.
- Halos: xi_c kappa rho / m^2 <= 3e-19 for |xi_c| <~ 3 at 2e-20..1e-19 eV; blind to the sign.
- All-DM window: -2.3..-2.9 (BBN) to +2.0 (neutron stars) below 2e-19 eV; no handle within reach decides the sign. Note addendum 14. Not UET-distinct.

## 2026-12-13 BG3: field-allowed masses, mass term and e+e- kick together (no card)
- One solve from 150 MeV with (m/H)^2 and 3 xi_c Sigma, hand-over to BG1 at 2 keV; 10 physics tests (H two routes, BG1 and BG2 limits, hand-over, grid).
- Negative BBN edge: -2.26 (1e-20 eV), -2.34 (2e-20), -2.58 (1e-19), -2.85 (2e-19); jumps past -12 at 3e-19 (about -14) and 1e-18 (about -31) as the mass term damps the psi node.
- Same three regimes as 2006.04820's text (sizes unchecked). All-DM window 2e-20..2e-19 eV: about -2.5 to +2.0; sign undecided. Note addendum 13. Not UET-distinct.

## 2026-12-13 BG2 rate term: 2006.04820 eq. 54 included (no card)
- The field feeds BBN 6 M^2 H^2 alpha (1 + d ln alpha/d ln a); BG2 now carries the psi-motion term c (1 + 2 psi_N/psi); 13 physics tests pass.
- 0.67 MeV edge: -1.56 -> -1.59 (1e-22 eV), -1.92 -> -1.96 (1e-21 eV); 0.07 MeV edge -2.31, -2.44. BG2's window holds (about -2.0..+2.0 for all-DM psi).
- Field text: induced mass strengthens its bound at m <~ 1e-22 eV (same direction); its numbers are in figures, not read. Note addendum 12b. Not UET-distinct.

## 2026-12-13 BG2: e+e- kick after BBN corrects BG1's window (no card)
- BG1 took psi at BBN = psi_i; e+e- annihilation after BBN kicks psi through xi_c R psi (2006.04820 includes this, BG1 did not). c = (psi_BBN/psi_i)^2 = 33.0 at xi_c = -2, 3.58 at -1, 0.39 at +1 (0.67 MeV).
- Negative BBN edge: -15.5 -> -1.56 (1e-22 eV), -49.1 -> -1.92 (1e-21 eV); nearly mass-independent (psi node near -2.3). Positive side widens past +80; neutron stars (+2.0) stay tighter.
- Combined window for all-DM psi: about -1.9 to +2.0; sign of xi_c undecided. Dark-matter note addendum 12. Not UET-distinct.

## 2026-12-13 Pulsar timing read: EPTA quadratic-coupling bounds against BBN (no card)
- EPTA DR2 (2405.01633) bounds the DEF quadratic conformal coupling of ultralight dark matter: -2 <~ beta <~ 20 (|beta| <~ 2.2 at 1e-24..1e-23.5 eV) for rho = rho_DM; prior-dominated at higher masses. With beta0 = -2 xi_c: xi_c in -10..+1.0.
- BG1 at the same masses: -1.57..2.10 (1e-24 eV), -2.78..3.72 (1e-23.5 eV); pulsar timing is tighter on the positive side, BBN on the negative side.
- For psi as all dark matter the handle does not apply: those masses are already excluded by the pure-gravity PTA signal, and at m >~ 1e-21 eV the bound is prior-dominated. Addendum 10's window stands. Dark-matter note addendum 11. Not UET-distinct.

## 2026-12-12 Neutron-star side read: combined xi_c window for dark-matter psi (no card)
- ZFKSW22 (2201.03771, T001's source) rule out scalarization "by extension in the whole parameter space of DEF gravity" for massless scalars; T001 registered only xi_c in [2.0, 2.4] (unchanged).
- Read with BG1: for psi as all dark matter and m <= 2.5e-18 eV, xi_c sits between the BBN edge (-49 at 1e-21 eV, -155 at 1e-20) and about +2.0 (pulsars); one-sided window.
- Sign of xi_c undecided; a positive xi_c must sit below scalarization onset. Deciding negative xi_c needs G_BBN to ~0.2% (today +-5%). Dark-matter note addendum 10.

## 2026-12-12 BG1: BBN shift of G for dark-matter psi, psi_i computed (no card)
- psi_i from oscillation onset (radiation + matter, checked against the exact Bessel solution and its closed form): 1.35e17 GeV (m/1e-22 eV)^(-1/4), 35% above the recalled value.
- G_BBN/G_0 = 1/(1 + xi_c psi_i^2) in the 2-sigma band [0.94, 1.05] (Alvey et al. 2020) allows xi_c in -15.5..20.8 at 1e-22 eV, -155..208 at 1e-20 eV; matches 2006.04820's ~12 in order.
- BBN does not decide the sign of xi_c at allowed masses (window wider than |xi_c| <~ 2); neutron stars stay the tighter handle. Not UET-distinct. Dark-matter note addendum 9.

## 2026-12-12 BV1: route B cannot give the BBN vev uplift used for the lithium problem (no card)
- Field: a full BBN network with v free (fixed strong scale and G) finds 0.2% uplift partly eases Li, 1.58% joins 4He, D and Li (2609.18168); axi-Higgs uses ~1% (2102.11257).
- Route B: the field's "v at fixed strong scale" is Delta ln(v/Lambda_QCD) = (7/9) beta_s Delta psi/M (Lambda_QCD ~ s^(2/9), NP3); 19.5 e-folds since T = 0.07 MeV cap it at 3.3e-4 (beta_s <= 8.8e-6, Omega <= 1), 6 times below 0.2%.
- Route B leaves the lithium problem to the field's other answers (stellar depletion). Not UET-distinct. core/03_lanes/scalar_tensor/uet_bbn_vev.py, 5 physics tests.

## 2026-12-12 ME1: route B cannot give the percent-level electron-mass shift at recombination (no card)
- Field: CMB+BAO fits prefer m_e(rec)/m_e(0) = 1.0101 +- 0.0046 (DESI DR2, 2504.09136); the field's working models need quadratic couplings d^(2) ~ 1.45 with a near-Planckian field (2405.10358).
- Route B: one linear coupling beta_s <= 8.8e-6 (T051); with V >= 0 the field moves at most sqrt(6 Omega) M per e-fold, so |Delta psi| <= 17.1 M since z = 1090 and |Delta ln m_e| <= 1.5e-4, 67 times below the hint (m_e/m_p: 1.0e-4).
- So a confirmed ~1% shift would FAIL route B as the source (the xi_c coupling is universal and changes G, not m_e/m_p). Not UET-distinct as a mechanism. core/03_lanes/scalar_tensor/uet_me_recombination.py, 7 physics tests.

## 2026-12-12 Dark-matter line closed with a summary (no claim)
- Settled: no separate DM field in the action; xi_c sign branches; threshold growth; neutron-star onset near xi_c 1.8; m_psi free at tree level; natural floor 4.8e-6 eV x beta_s only (xi part removed by the author's vacuum principle, matter-metric volume).
- Reading: a natural fuzzy psi is invisible to clocks but may show on the gravity side (BBN G, scalarized neutron stars, pulsar timing). Route (A) stays an AI choice. Not UET-distinct.
- Reopens on: published xi_c bounds for light DM scalars (ask before download), a law for m_psi, or an author decision on route (A).

## 2026-12-12 Addendum 8: the author's vacuum principle fixes the unimodular volume to the matter metric's (no claim)
- A constant rho_v multiplies sqrt(-g_J); fixing sqrt(-g_E) = F^2 sqrt(-g_J) would turn it into rho_v/F^2 and let it push on psi, against "the constant part is not real".
- sympy on the UM1 Lagrangian: d m_eff^2/d c0 = 0 (matter-metric volume) and -4 xi (Einstein volume, exactly the GR trace formula). Addendum 7's frame caveat closed: the xi floor of m_psi is gone.
- Code uet_unimodular_frame.py, 4 physics tests, contract unimodular_frame_formal. Needs one matter metric (route B has one). Not UET-distinct.

## 2026-12-12 Addendum 7: only differences of vacuum energy remove the xi floor of m_psi, keep the route-B floor (no claim)
- Through the UM1 Lagrangian: in GR a vacuum constant c0 shifts m_eff^2 by -4 xi c0; in unimodular UM1 it is absorbed by Lambda_HT and m_eff^2 does not move.
- xi floor 4.1e-6 eV sqrt|xi_c| (GR) -> 4.1e-33 eV sqrt|xi_c| (UM1); route-B floor 4.8e-6 eV x beta_s unchanged. A natural fuzzy psi needs only beta_s <~ 2e-15; xi_c ~ 1 is natural, reviving the gravity-side handles.
- Frame caveat: UM1 fixes the matter metric's determinant (Einstein-frame choice would restore the floor). Code uet_psi_loop_vacuum.py, 8 physics tests. Not UET-distinct.

## 2026-12-12 Addendum 6: the action leaves m_psi free; route B and xi_c give it a natural floor (no claim)
- Tree level: m_psi2 = mu2/k is independent on the Theory Card. One top-quark loop: |dm| = 4.8e-6 eV x beta_s (4.2e-11 eV at T051) and 3.4e-6 eV x sqrt|xi_c|.
- Fuzzy-DM psi at 1e-20 eV is natural only for beta_s <~ 2e-15 and |xi_c| <~ 1e-29; then no clock, BBN or pulsar handle is in reach. Route (A) splits: tuned and visible, or natural and invisible.
- Code core/03_lanes/scalar_tensor/uet_psi_loop_mass.py, 5 physics tests, contract psi_loop_mass_formal. Field's known naturalness problem; not UET-distinct.

## 2026-12-12 Addendum 5: matter makes psi unstable only in neutron stars at xi_c of order 1 (no claim)
- Square-well onset sqrt(xi_c kappa rho) R > pi/2: xi_c needed is 1.8 (neutron star; DEF scalarization gives 2.17), 2.7e3 (white dwarf), 1.9e5 (Sun), 5.9e8 (Earth), 3e6 (halo, where m^2 also wins).
- So 0 < xi_c <~ 2 costs only the early growth G (about x2 at xi_c 1), not a fine-tuning; both signs stay open for dark-matter psi at |xi_c| <~ 2.
- Threshold line closed (QCD and heavier steps only rescale psi_i). Not UET-distinct. Arithmetic only, round densities [recall].

## 2026-12-12 Addendum 4: muon threshold doubles the growth of a frozen psi for xi_c > 0 (no claim)
- Ideal gases from 150 MeV to 5 keV, neutrinos free below 2 MeV: muon trace share peaks at 0.054 (T 40 MeV; 0.084 with a crude pion gas).
- Total growth at xi_c = 1: x1.61 (e+e-), x2.04 (+muons), x2.33 (+pions); growth x10 needs xi_c 6.9, 3.9, 3.2. Higher thresholds not included, so these are lower bounds.
- Tests caught a Fermi/Bose sign swap before any number was recorded; 8 physics tests pass, including T_nu/T = (4/11)^(1/3). Next: QCD trace anomaly (lattice data, ask first).

## 2026-12-12 Addendum 3: sign of xi_c derived; e+e- annihilation grows a frozen psi when xi_c > 0 (no claim)
- Jordan and Einstein frames agree (physics test): m_eff^2 = m^2 - xi_c [kappa (rho - 3p) + 2 Lambda]; xi_c > 0 is the DEF scalarization and tachyonic (alpha < 0) branch, xi_c < 0 the stable one with the BBN bound (C_SY1 sign).
- Fermi-Dirac e+e-: trace share peaks at 0.101 at T = 0.158 MeV; frozen psi grows x1.61 (xi_c 1), x2 (1.53), x10 (6.9), x29 (12); muon and QCD thresholds not computed.
- Route (A) survives either sign at xi_c of order 1 (growth only rescales the unseen psi_i); xi_c < 0 is the clean branch. Code core/03_lanes/scalar_tensor/uet_xi_sign.py, 5 physics tests, contract xi_sign_formal.

## 2026-12-12 Addendum 2: xi is the field's quadratic universal coupling; pulsar-timing papers read (no claim)
- Einstein frame (where the author books the ledger): masses times F^(-1/2), so xi_c is Sibiryakov et al.'s alpha = phi^2/Lambda^2 with Lambda = M_P sqrt(2/xi_c); their BBN analysis applies to the xi part.
- Stated numbers: BBN sensitive to m Lambda, transition near 1/Lambda = 1e-18 GeV^-1 (xi_c about 12); negative alpha is tachyonic unless fine-tuned. NANOGrav 11-yr Psi_c < 1.14e-15; KR signal 4.9e-16 at 1e-23 eV.
- If xi_c > 0, dark-matter psi sits on the tachyonic branch; sign convention to be derived next. One psi ties rho_DM, d_s and Lambda(xi_c).

## 2026-12-12 Addendum: route (A) and the rest of the action (no claim)
- Misalignment [recall] needs psi_i ~ 0.045, 0.014, 0.004 reduced Planck masses at m = 1e-22, 1e-20, 1e-18 eV; frozen during BBN.
- Masses at BBN shift by at most 4e-7 (no conflict); G shifts by xi_c psi_i^2, so BBN gives xi_c <~ 50, 500, 5000: a new dark-matter link to the non-minimal coupling, alongside T001.
- Today G would oscillate at 2m with about 8 xi_c times the standard pulsar-timing signal; a possible second handle, not computed. Next: read Khmelnitsky-Rubakov and the NANOGrav ULDM search.

## 2026-12-12 Note: what the parent action allows dark matter to be (no claim)
- Author did not know whether dark matter carries psi, so it became a research question. The action holds only gravity, phi (= psi) and Standard Model matter (chi = bosonic composites); no separate dark-matter field.
- Options: (A) dark matter = oscillations of psi about phi* (misalignment; field class 1405.2925), (B) a new field outside the action, (C) no particle (topic 0.1: trouble with clusters, CMB).
- AI working choice (A): psi gets a history set by rho_DM; at the T051 coupling the mass oscillation is at most 9e-14 (m 1e-22 eV) to 9e-20 (1e-16 eV). Fixed route-B charge ratios across clocks are a possible UET-distinct handle. Next: field map of dilaton-DM bounds. Note core/NOTE_WHAT_DARK_MATTER_CAN_BE_2026-12-12.md.

## 2026-12-12 Sandbox: matter-driven psi is invisible after MICROSCOPE (no claim)
- Question: how far does a potential-free psi move if matter alone drives it, with the coupling at T051's bound (alpha 1.4e-11, beta_s 8.8e-6)?
- Klein-Gordon in LambdaCDM [recall values]: Delta ln s BBN to today <= 1.0e-9, last 1.8 Gyr <= 8.9e-12, today <= 4.3e-21 per yr; at least 1e7, 570 and 2.9e4 times below BBN, Oklo and T053.
- Reading: with matter-only driving, MICROSCOPE is the limiting measurement; any detected drift needs psi's own potential. Not UET-distinct (dilaton runaway class). Note core/NOTE_MATTER_DRIVEN_PSI_2026-12-12.md.

## 2026-12-11 Theory Card amendment: every mass scale carries s(psi)
- Author in chat: "Yes, carries psi" (M_R, topic 0.7; Higgs vev, topic 0.6), then "Amend card".
- UET-PARENT-MATTER-B now names the Higgs vev (W, Z, H masses; G_F as s^-2) and M_R as carrying s(psi); route B = varying-Higgs-vev class with the strong coupling fixed high.
- Fermion-mass results unchanged (v s times a fixed Yukawa = m_f s). Version kept at 1. Checks: schema, preregistration, standard tests, calculation audit 0 errors.

## 2026-12-11 - DW1: daily cycle (leaf-to-ecosystem step 2)

- Author in chat: "ต่อๆ". Light only in daytime, afternoon-dry air, night water loss; slow (P-model) and instant (Medlyn form) stomata.
- Factor 0.90 humid, 0.80 dry (0.81, 0.73 with 10% night loss); the two stomatal readings differ by under 0.5% (Claude's guess of 2x was wrong).
- With PF1 and LA1: eta_water 0.037-0.042 humid, 0.022-0.024 dry, either side of Kleidon's fitted 0.034. AI example climates, not data.
- C_DW1_DAILY_WUE -> L1; counts 209 (L1 169). Not UET-distinct. Next: step 3 in words, or a card on data no fit has used.

## 2026-12-11 - LA1: canopy warmer than air (leaf-to-ecosystem step 1)

- Author in chat: "ต่อๆ". Correction: maximum power fixes the sensible heat H, not the canopy-to-air gap; that needs g_a (position).
- dT = H/(rho c_p g_a): 0.3-1.5 K humid, 1.1-5.4 K dry for g_a 0.05-0.01 m/s; WUE factor 0.89-0.98 humid, 0.76-0.95 dry.
- Joined eta_water at g_a 0.02: 0.046 humid, 0.030 dry, against Kleidon's fitted 0.034. AI example climates, not data.
- C_LA1_LEAF_AIR -> L1; counts 208 (L1 168). Not UET-distinct. Next: daytime weighting (step 2) in words.

## 2026-12-11 - PF1: plant share f2 from maximum power (position) and least cost (selection)

- Author in chat: research both paths together, "Yes, join them". Field map in topic 0.22.
- Kleidon's maximum-power evaporation times the P-model least-cost water-use efficiency A/E = c_a (1 - chi)/(1.6 D): no fitted WUE.
- Leaf-level eta_water 0.064 (D 1 kPa) and 0.041 (D 2 kPa) against Kleidon's ecosystem fit 0.034; example eta_light 1.3% humid, 0.28% dry.
- C_PF1_PLANT_SHARE -> L1; counts 207 (L1 167). Not UET-distinct. Next: leaf-to-ecosystem step, then a card on gridded data unused by both fits.

## 2026-12-11 - SC2: layer-3 supply S is a chain whose top the action sets

- Author accepted the frame in chat ("ได้ ทำต่อแบบนี้"): S = top from the action times shares set by position and history.
- Chain S_n = P0 prod f_k eta_k, books close exactly; top = hydrogen left by weak freeze-out under the GR-limit H: Y 0.250, fuel >= 0.53% of rest mass.
- Faster expansion leaves less fuel (dY/dln H 0.17, matches the field's 0.013 per dN_eff); the guess "S = 0 at both H extremes" is not borne out.
- C_SC2_SUPPLY_CHAIN -> L1; counts 206 (L1 166). Not UET-distinct (BBN + trophic bookkeeping). Next: shares f_k for a real chain (Sun -> Earth -> leaf).

## 2026-12-11 - T053 PASS: two clocks give one psi drift in route B

- Author approved T053 in chat ("Approve T053"); one run (bcd0ceec2), result R_T053_ROUTE_B_CLOCKS.
- E3/E2 (alpha only) gives (7.9 +- 8.7)e-17 /yr, E3/Cs (mostly mu) (3.9 +- 4.3)e-17 /yr; chi2 0.17-0.25 over the light-quark range.
- Combined present psi drift (4.7 +- 3.9)e-17 /yr, needing no outside X_q bound. Both data null; not UET-distinct.
- L2: author raised C_T053_ROUTE_B_CLOCKS_ONE_DRIFT to L2 in chat ("Raise T053 to L2"); counts 205 (L0 1, L2 31).

## 2026-12-10 - Route-B clock card T053 drafted (E3/E2 and E3/Cs, one psi drift)

- Brief `core/PROPOSAL_T053_ROUTE_B_CLOCKS_2026-12-10.md`; card DRAFT; script refuses to run before approval; L0 claim C_T053_ROUTE_B_CLOCKS_ONE_DRIFT.
- New data: LANGE2021_CLOCK_ALPHA_DRIFT (excerpt of the PDF already read) and FLAMBAUM_DZUBA_2009_SENSITIVITY (downloaded with the author's permission).
- Disclosed forecast: chi2 about 0.17, expected PASS; combined d ln s/dt about (4.7 +- 3.9)e-17 /yr. Consistency check only, not UET-distinct.
- Next: author approves, changes or rejects the card.

## 2026-12-10 - Wave AR1: alpha in route B, next to mu and X_q (C_ALPHA_ROUTE_B, L1)

- Code `core/03_lanes/scalar_tensor/uet_alpha_route_b.py`, 10 physics tests (324d8a005). Author chose 'alpha clocks in route B'.
- q_alpha = (2 alpha/3pi)(6 + 2 w_light) = 0.0100-0.0124 (light-quark screening weight w is an AI range); mu moves 56-70 times more, opposite sign.
- X_q = m_q/Lambda_3 moves by 7/9, so Lange's mu drift (which assumed X_q bounded apart) is not a clean route-B number; Yb+ E3/E2 sees alpha only (K = -6.95).
- Not UET-distinct. Next: a CONSTRAINT card on d ln s/dt from the E3/E2 alpha drift (needs a new excerpt of the Lange paper already read).

## 2026-12-10 - T051 PASS, T052 FAIL: route B meets MICROSCOPE and m_p/m_e

- Author approved both cards in chat ("Approve both"); one run each (R_T051_ROUTE_B_MICROSCOPE, R_T052_ROUTE_B_MU).
- T051 PASS: eta >= -6.99e-15 gives g_c <= 1.91e-15 eV (lambda >= 1e8 m), 1.65 times T016's; claim stays L0 until the author decides.
- T052 FAIL: Delta mu/mu = +3.72e-7 at z = 0.886, methanol pull +3.61 sigma (clock -1.31); C_T052_ROUTE_B_MU_DRIFT is FAILED.
- Cause: the added assumptions (one psi for both roles, g_c at its bound, T040 history); route B and the core stand; points to g_c = 0.
- L2: author raised C_T051_ROUTE_B_MICROSCOPE_G_C to L2 in chat ("Raise T051 to L2"); counts 203 (L0 1, L2 30).
- Next: a methanol-based bound on g_c in route B is possible as a new card, not a rescue.

## 2026-12-10 - Route-B Test Cards drafted: T051 (MICROSCOPE), T052 (m_p/m_e)

- Brief `core/PROPOSAL_T051_T052_ROUTE_B_2026-12-10.md`; cards DRAFT; scripts refuse to run before approval; L0 claims C_T051_ROUTE_B_MICROSCOPE_G_C, C_T052_ROUTE_B_MU_DRIFT.
- Same data and criteria as T016 and T050; only the route-B physics changes.
- Disclosed forecast: T051 PASS (g_c about 1.65 times T016's); T052 expected FAIL (methanol about +3.6 sigma, from the sign flip).
- Next: author approves, changes or rejects the cards.

## 2026-12-10 - Wave NP3: m_p/m_e in route B (C_MU_ROUTE_B, L1)

- Code `core/03_lanes/scalar_tensor/uet_mu_route_b.py`, 43 physics tests (ad7efefcb).
- Delta ln mu = (Q_p - 1) Delta ln s = -0.696 Delta ln s (old lane +1). MR1 best point: +2.26e-7 at z = 0.89 (old -3.25e-7), -3.3e-17/yr (old +4.8e-17).
- T050 stays L2 for its lane; route-B numbers not compared with data (new card needed). Fermions scale together, mu still moves.
- Next: author decides on route-B Test Cards (MICROSCOPE, methanol/clocks).

## 2026-12-10 - Wave NP2 inputs: published binding sensitivity (C_MATERIAL_PSI_CHARGE, L1, restated)

- Data DAMOUR_DONOGHUE_2010_BINDING (eq. 58); code 4d0f67398, 86 physics tests; alpha threshold running added (+0.0124, sign caught by a numeric test).
- K_B = -3.7 (Ti) to -4.4 (Pt): binding dominates. Q per mass 0.33; Q(TA6V) - Q(PtRh10) = -2.1e-3 (-1.5e-3 to -2.7e-3).
- Supersedes the K_B = 0 reading (-0.8e-5). Old lane +7.8e-4: same size of alpha bound, opposite sign; T016 one-sided bound does not carry over.
- Next: NP3 (mu under route B); a route-B MICROSCOPE Test Card only if the author asks.

## 2026-12-10 - Wave NP2: material psi charges in route B (C_MATERIAL_PSI_CHARGE, L1)

- Code `core/03_lanes/scalar_tensor/uet_material_psi_charge.py`, 63 physics tests (84895b2a6); T016 composition rows reused.
- Q per mass 0.306 for every element. TA6V - PtRh10: -0.8e-5 at K_B = 0 (pieces cancel; isospin input uncertainty 1.3e-4), slope -5.7e-4 K_B.
- Old lane: 7.8e-4. Route-B reading of T016 is looser (alpha 18-330x) and of open sign; T016 stays true for its lane.
- Next: K_B from Damour-Donoghue 2010 (ask before download); NP3 (mu).

## 2026-12-10 - Wave NP1 inputs: published sigma terms (C_NUCLEON_PSI_CHARGE, L1)

- Data SIGMA_TERMS_2015_2024 (Hoferichter 2015; FLAG 2024), excerpt registered; code c9e56f6bc, 54 physics tests.
- Q_N = 0.305(8) scattering, 0.307(9) FLAG Nf=2+1+1, 0.294(6) FLAG Nf=2+1; Hoferichter eq. 24 quotes 0.305(9).
- The sigma_piN dispute (59 vs 42 MeV) moves Q_N by 0.013 only. mu charge -0.69 to -0.71.
- Next: NP2 (material charges, eta) and NP3 (mu drift under route B).

## 2026-12-10 - Wave NP1: nucleon psi charge in route B (C_NUCLEON_PSI_CHARGE, L1)

- Plan `core/NUCLEON_PSI_PLAN_2026-12-10.md`; code `core/03_lanes/scalar_tensor/uet_nucleon_psi_charge.py`, 53 physics tests (8761e4fb1).
- Lambda_3 = Lambda_6^(7/9)(mc mb mt)^(2/27): psi reaches gluon energy with weight 2/9 (SVZ second route). Q_N = 2/9 + (7/9) sigma/m_N.
- Recalled sigma gives Q_N 0.27-0.31; electron 1; mu charge Q_N - 1 about -0.7 (old lane +1). Old-lane L2 records need re-reading.
- Narrows 'masses scale together'. Not UET-distinct. Next: sigma values from a source (ask), NP2 (materials, eta), NP3 (mu).

## 2026-12-10 - Wave MS3: atom force and gas viscosity in route B (C_ATOM_FORCE_VISCOSITY, L1)

- Code `core/03_lanes/scalar_tensor/uet_atom_force.py`, 47 physics tests (af90f01a3); deflection exact against 1/r and 1/r^2 orbits.
- Pauli core + QED dispersion tail (helium LJ, C6 within 13% of ab initio): 2.01e-5 Pa s at 300 K, measured about 2.0e-5 [recall].
- Removes H3's factor of about 43; the matter sector now reaches gas transport. Field does this to 0.1% already: no card.
- Not UET-distinct. Matter sector MS1-MS3 done; open: psi coupling of QCD mass (GS1) and nucleon structure.

## 2026-12-10 - Wave MS2: chi as the low-energy field of a bosonic composite (C_CHI_COMPOSITE_LIMIT, L1)

- Code `core/03_lanes/scalar_tensor/uet_composite_chi.py`, 55 physics tests (795db125d).
- lambda|chi|^4 carries only the scattering length (error k^2); the size enters as the effective range (error k^4), not fixed by the action.
- Helium (recalled a, r_e): chi alone holds below about 0.23 K; k r_e = 36 at 300 K, the expected cause of H3's miss.
- Not UET-distinct. Next: MS3, atom-atom force from QED and Pauli, helium viscosity at 300 K (Test Card if compared with data).

## 2026-12-10 - Theory Card amended: matter sector route B (author approval in chat)

- Author: 'Yes, edit the card'. Added UET-PARENT-MATTER-B: SM fermions with masses m_f s(psi), s = sqrt(1 - g_c psi/m_chi2), plus SM gauge as given (GS1).
- chi_A kept as the low-energy field of bosonic composites; atom sizes and atom-atom forces from QED and Pauli.
- Card version stays 1 so earlier Test Cards keep their reference; the four original equations are unchanged; T015 stays FAILED.
- Files: core/theory_card.json, core/THEORY_CARD.md section 1b and lane table, AUTHOR_PROPOSITION section 4. Next: MS2, MS3.

## 2026-12-10 - Matter sector, author route B; wave MS1: fermion matter with psi in the mass (C_FERMION_MATTER_PORTAL, L1)

- Plan `core/MATTER_SECTOR_PLAN_2026-12-10.md`; author chose route B (AUTHOR_PROPOSITION section 4). Code `core/03_lanes/scalar_tensor/uet_fermion_matter.py`, 102 physics tests (5bc3f67fd).
- y = g_c/(2m): a fermion sources psi exactly as a chi quantum of the same energy, so portal results carry over; dP/dm = -<psibar psi> gives H1's force.
- Atom size is the QED Bohr radius; a common psi mass shift scales all atoms together. Theory Card not changed yet (needs the author).
- Not UET-distinct. Next: MS2 (chi as the low-energy limit of a bosonic composite), MS3 (atom-atom forces, helium viscosity at 300 K).

## 2026-12-02 - Wave MC1: counting modes at the author's horizon (L1)

- Topic 0.26, page R14; theory problem 4. Code: `core/03_lanes/observation/uet_horizon_mode_count.py`, 9 physics tests, 7 of 8 mutations caught. Claim `C_HORIZON_MODE_COUNT`.
- Derived: the comoving event horizon shrinks one unit per unit conformal time and never readmits a mode; per phase it is crossed by 0.086, 0.147 and 14.9 modes, against 14.9 each at the Hubble radius.
- Padmanabhan's Lambda formula and its free number are unchanged; his three-phase equality (the reason for N = 4 pi) does not hold at the author's horizon.
- Negative for the hope that the author's horizon removes the free number; no card.

## 2026-12-02 - Test Card T044: holographic dark energy with c = 1 is FAILED

- Theory problem 5: the first value fixed by the theory's own principles (c = 1, wave HC1) against DESI DR2 BAO, Pantheon+ and Planck 2018 distance priors.
- Result: dchi2 = +112 against LambdaCDM (FAIL > 9), 53 from the CMB; free c = 0.69 is still 35 worse. Late-time only: c = 1 better by 3.4.
- Cause: the holographic model form (Li 2004, AI_FROM_FIELD) cannot fit the CMB angle and late distances together; not UET's core equation.
- Claim `C_HORIZON_CAPACITY_C` is FAILED; the HC1 derivation stays as L1 mathematics. No rescue started.

## 2026-12-02 - Wave HC1: the horizon fixes the holographic constant c = 1 (L1)

- Topic 0.26, page R14; theory problem 4. Code: `core/03_lanes/observation/uet_horizon_capacity.py`, 9 physics tests, 8 mutations caught. Claim `C_HORIZON_CAPACITY_C`.
- Derived: no collapse in the horizon sphere gives c <= 1; dR_h/dt = c/sqrt(Omega_de) - 1, so the area never falls only for c >= 1 (same as w >= -1); hence c = 1, w0 = -0.891 at 0.70.
- Joins the author's choice (horizon of what can be seen) to the registered horizon ledger; the CMB-preferred 0.725 shrinks the horizon today.
- Field has the model (Li 2004 prefers c = 1); AI choice: the bound counts only vacuum energy; no card.

## 2026-12-02 - Wave HB1: when a new house is born (L1)

- Topics 0.14 and 0.26, page R13; theory problem 3. Code: `core/03_lanes/observation/uet_house_birth.py`, 7 physics tests, 8 mutations caught. Claim `C_HOUSE_BIRTH`.
- Derived: birth at Ra/Ra_c = 1 (growth beats fading); born rolls carry Nu = 1 + 2(r-1)/r; strength ~ (r-1)^1/2; Ra_c = 27 pi^4/4; rolls end at 470/19.
- Joins D13 (stay alive) and HS1 (die): born, live and die in one ledger; behaviour = energy through rises at birth.
- Field has it (Rayleigh, Lorenz 1963); 'most burning wins' disputed (Meysman and Bruers 2010 against); no card.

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

## 2026-12-01 - Wave NV1: what news of a given age is worth to a store (L1)

- Topics 0.14 and 0.24, page R7. Code: `core/03_lanes/observation/uet_news_value.py`, 60 physics tests, 30 mutations caught. Claim `C_NEWS_VALUE`.
- Derived: square-root bound, date of expiry, harm of believing old news, store law with news, refreshing, agreement expiry.
- Joins delay (observation layer), burn (store law) and living together (agreements).
- Field has the parts; no Test Card, no data.

## 2026-12-01 - Wave PS1: the store a boundary holds (L1)

- Topics 0.9 and 0.14, page R6. Code: `core/03_lanes/open_system/uet_pair_store.py`, 82 physics tests, 21 mutations caught. Claim `C_PAIR_STORE`.
- Derived: boundary stores of a hierarchy, local burn, environment balance, usable part and late message, size in equilibrium, help and harm.
- Gives the range in which the stores of OS1 and OS2 may be added.
- Field has the parts; no Test Card, no data.

## 2026-12-01 - Wave OS2: hits that depend on the store, a hit as a meal (L1)

- Topic 0.14, step R5. Code: `core/03_lanes/persistence/uet_store_network.py`, 66 physics tests, 29 mutations caught. Claim `C_L3_STORE_NETWORK`.
- Derived: balance with E[l(F)]; takers and taken; one pool and one sink keep one type; sink powers; trace as a store; negative heat capacity.
- Led by an exploration on published salmon means (seen data, no test).
- Field has the parts; mapping untested; no Test Card.

## 2026-12-01 - Wave OS1: one store law, food and sink in one threshold (L1)

- Topic 0.14, steps R3F and R3G. Code: `core/03_lanes/persistence/uet_one_store.py`, 106 physics tests, 30 mutations caught. Claim `C_L3_ONE_STORE`.
- Derived: one threshold; earlier store waves as cases; sum of lives; crowd on one sink; own-use ceilings; rows.
- Scope notes added to C_L3_ENTROPY_DIVIDER and C_L3_ENTROPY_CHAIN (exported work). R3C, R3D noise results and R3E stay L0.
- Field has the parts; mapping to real systems untested; no Test Card, no data.

## 2026-12-01 - Wave HS1: an occupant of a house that is itself a store (L1)

- Topic 0.14, step R2. Code: `core/03_lanes/persistence/uet_house_store.py`, 134 physics tests, 25 mutations caught. Claim `C_L3_HOUSE_STORE`.
- Derived: fixed draw on a house store (threshold 1/2 from the risk at birth), rivals, ceiling F + g D, cost of old information.
- Corrected: above the threshold there are two points where no rival gains alone, not one (sandbox page R2C).
- Neighbouring results exist in four fields; mapping to real systems untested; no Test Card, no data.

## 2026-11-30 - Wave AG1: one exponent for burns without a scale (L1)

- Topic 0.10. Code: `core/03_lanes/persistence/uet_scale_free_burn.py`, 36 physics tests, 11 mutations caught. Claim `C_SCALE_FREE_BURN`.
- Derived: If the burn is a power of the store, P = k F^m, the store decays as t^(-n) with n = 1/(m-1) for m > 1, the life left F/P tends to t/n, and an ensemble with steady births has number per unit ln F ~ F^(1-m): decay in time and abundance share one exponent.
- Limits: Topics 0.10, 0.11, 0.24. See the claim note for the rest.
- Field results reproduced where they exist; no Test Card, no data.

## 2026-11-30 - Wave GF1: the horizon ledger for gauge and fermion matter (L1)

- Topic 0.13. Code: `core/03_lanes/open_system/uet_ledger_any_matter.py`, 86 physics tests, 10 mutations caught. Claim `C_LEDGER_ANY_MATTER`.
- Derived: The horizon ledger does not depend on what the matter is: an operator of scaling dimension D in the vacuum seen at acceleration a is a bath at a / 2 pi for every D (scalar 1, Dirac field 3/2, electric field 2, Dirac density 3), P = T sigma >= 0 holds for each, and heat counts through T_kk alone.
- Limits: Audit 7.5 group C: the missing gauge and fermion fields are not the only block; a principle that fixes parameters is missing. See the claim note for the rest.
- Field results reproduced where they exist; no Test Card, no data.

## 2026-11-30 - Wave EQ1: one measure of distance, another of upkeep (L1)

- Topic 0.14. Code: `core/03_lanes/persistence/uet_one_measure.py`, 55 physics tests, 10 mutations caught. Claim `C_ONE_MEASURE`.
- Derived: The registered layer 3 has an exact distance to balance, V = h(R, R1*) + F_1 h(n_1, n_1*) + sum F_j n_j, whose rate is -(delta + a_1 F_1 n_1*)(R - R1*)^2/R - sum a_j F_j n_j (R_j* - R1*).
- Limits: Topic 0.14. See the claim note for the rest.
- Field results reproduced where they exist; no Test Card, no data.

## 2026-11-30 - Wave RP1: when stores on one pool last together (L1)

- Topic 0.11. Code: `core/03_lanes/persistence/uet_ripening_selection.py`, 50 physics tests, 10 mutations caught. Claim `C_RIPENING_SELECTION`.
- Derived: For stores living on one closed pool without births, a small difference grows at -c(e) dR*/de with R*(e) = P(e)/c(e): they last together if and only if a bigger store needs a richer pool (P ~ e^p, c ~ e^q: together for p > q, one takes all for p < q).
- Limits: Topics 0.11 and 0.25, author 2026-11-17 on shared behaviour. See the claim note for the rest.
- Field results reproduced where they exist; no Test Card, no data.

## 2026-11-30 - Wave NL1: the store two systems hold together (L1)

- Topic 0.9. Code: `core/03_lanes/open_system/uet_shared_store.py`, 71 physics tests, 10 mutations caught. Claim `C_SHARED_STORE`.
- Derived: The layer-2 store of two systems is F_A + F_B + T I(A:B): the shared part belongs to neither, cannot be seen locally, and is the record term of R3.
- Limits: Topic 0.9. See the claim note for the rest.
- Field results reproduced where they exist; no Test Card, no data.

## 2026-11-30 - Wave NM1: traces of energy use are not the missing gravity (L1)

- Topic 0.1. Code: `core/03_lanes/persistence/uet_burn_gravity.py`, 65 physics tests, 10 mutations caught. Claim `C_BURN_GRAVITY`.
- Derived: In general relativity with conserved energy-momentum, energy use moves gravity and adds none: trapped light and its walls have no net stress, escaping light lowers the mass.
- Limits: Closes one route with its conditions; not a failure of any registered claim. See the claim note for the rest.
- Field results reproduced where they exist; no Test Card, no data.

## 2026-11-30 - Wave KV1: the horizon ledger in Card v1 and Card v2 (L1)

- Topic 0.13. Code: `core/03_lanes/open_system/uet_horizon_ledger_scalar.py`, 43 physics tests, 9 mutations caught. Claim `C_HORIZON_LEDGER_SCALAR`.
- Derived: With F(psi) R the horizon ledger keeps its form with A replaced by F A: d(F A)/4G = 2 pi int lam (T_kk + K_ab q'^a q'^b), every source being non-negative when T_kk is, while A alone can fall.
- Limits: Audit item K2. See the claim note for the rest.
- Field results reproduced where they exist; no Test Card, no data.

## 2026-11-30 - Wave SC1: layer 3 with a store in each structure (L1)

- Topic 0.22. Code: `core/03_lanes/persistence/uet_store_closure.py`, 63 physics tests, 11 mutations caught. Claim `C_L3_STORE_CLOSURE`.
- Derived: If every structure lives on its own store (de/dt = c R - P, gone at zero, dividing at E), the steady threshold is R* = P / c for every store size, store-conserving division and uptake noise, the same as the registered 1/(a tau); a larger store gives no advantage under steady supply and is a cost (P + mu e_bar)/c when structures are lost from outside.
- Limits: Topics 0.22 and 0.25; replaces the birth closure where LT1 found it fails. See the claim note for the rest.
- Field results reproduced where they exist; no Test Card, no data.

## 2026-11-30 - Wave BH2: a spinning hole as store, burn and trace (L1)

- Topic 0.2. Code: `core/03_lanes/persistence/uet_hole_engine.py`, 65 physics tests, 12 mutations caught. Claim `C_HOLE_ENGINE`.
- Derived: A spinning black hole has a store M - M_irr and its area is the trace that cannot be used again.
- Limits: Topic 0.2, author 2026-11-17. See the claim note for the rest.
- Field results reproduced where they exist; no Test Card, no data.

## 2026-11-30 - Wave BH1: an orbiting body and its black hole share energy through the horizon's shear (L1)

- Question (topic 0.2, author 2026-11-17): does what orbits a hole use energy together with it? Code: `core/03_lanes/persistence/uet_orbit_hole_exchange.py`, 57 physics tests.
- Derived: P = (16/45) M^6 F with the F of C_L3_TIDAL_SETTLING; it is the shear term of C_HORIZON_LEDGER; k2 Dt = R/60c.
- Result: a non-spinning hole takes v^8 of the wave power (shortens the orbit); a fast spinning one gives. Too small to be why orbits last.
- Field: Poisson 2004 and Alvi 2001 reproduced; no Test Card. Open: discs, magnetic extraction, interior, information.

## 2026-11-30 - Wave LT1: persistence on shared ash; two-type predictions frozen before the data (L1)

- Question (topic 0.22): what does layer 3 give for survival on the ash of the dead, alone and in a mixture? Code: `core/03_lanes/persistence/uet_shared_ash.py`, 103 physics tests.
- Derived: gamma = P/F for a recycling population (a step without sharing); loser of a mixture dies at gamma (1 + (c1/c2) N1/N2), winner stops dying.
- Scope limit: the published lag (Schink 2019, seen) fits the store closure; the registered layer-3 birth closure would give growth instead.
- Frozen: predictions A (linear), B (saturating), null. Preprint with data: abstract seen only. Claim C_SHARED_ASH at L1. Next: author permission for a masked data-shape check.

## 2026-11-30 - Wave MT1: ash, light and lifetime of one burn are one ledger (L1)

- Question: does the ledger that gives the light also give the ash and the lifetime? Code: `core/03_lanes/persistence/uet_ash_and_light.py`, 78 physics tests.
- Derived: light = ash (1 - f_nu) <1/(1+z)>; free energy moves into the light; mean ash per member from the layer 3 burn law. Claim C_ASH_AND_LIGHT at L1.
- Field: Fukugita and Peebles 2004 already compared cosmic ash and light (5.3 +- 1.1 against 4.8 +- 1.4), so no Test Card. Not UET-distinct.
- Open: chemical and biological ash; what a reader gets from the ash.

## 2026-11-30 - Wave VT1: the accumulated trace is in radiation and matter, not in the vacuum (L1)

- Question (topic 0.12, author item 9): does the accumulated trace make the vacuum depend on history, or where is it? Code: `core/03_lanes/open_system/uet_trace_in_radiation.py`, 68 physics tests.
- Derived: a conserving burn changes Lambda by exactly zero; the photon record D is conserved under expansion and erased only by thermalisation (visibility squared).
- Numbers: readable fraction at most 0.1945 eps (mu) and 0.550 eps (y); half the record is lost above 0.655 z_th. Claim C_TRACE_IN_RADIATION at L1. Not UET-distinct.
- Open: the value of Lambda; records in neutrinos, gravitational waves and matter. No Test Card (screen B1, B3).

## 2026-11-30 - Wave TB1: layer-2 burn and horizon area are one ledger, for horizons only (L1)

- Question: do P = T sigma (layer 2) and the area of space share one entropy account, without psi? Code: `core/03_lanes/open_system/uet_horizon_ledger.py`, 136 physics tests.
- Derived: sigma = d/dt(S_sys + A/4G); the accelerated vacuum is the ohmic bath layer 2 assumed (T = a/2pi). Claim C_HORIZON_LEDGER at L1.
- Limits: area counts heat, not burn; only at the horizon temperature (l_T = 1.2 um at 300 K); finite holes 1 + Q/2M; shear separate. Not UET-distinct.
- Synthesis audit 7.8. Next: where an ordinary structure's trace is counted (topics 0.12 and 0.2).

## 2026-11-30 - Synthesis audit part 7: the thermodynamics-of-spacetime trunk and the 26 topics

- Question: what source joins the author's thermodynamics to space, and how does each topic's problem attach to it? `SYNTHESIS_AUDIT.md` part 7.
- Finding: Jacobson (1995), a pillar of topic 0.13 in January 2026, was dropped from the core; verdict C2 ("no theory for space receiving heat") was incomplete. Sources P13-P17 with conditions; conflicts K1-K4.
- Number: matter-side over space-side bit count u = hbar c/(2 pi R k T) = 9.1e-17 for the Sun, 1 for a Schwarzschild hole (arithmetic, not a test).
- Topics (27, 0.0-0.26): 9 in the direct group (some only as open questions), 6 through layers 2-3, 9 have no route yet, 3 integrate or check. No claim or card. Next: wave TB1 (layer 2 to 1 without psi).

## 2026-11-29 — Literature map: global O(2) Goldstone through Higgs mixing (author choice)
ทำ: ผู้เขียนเลือก "Separate scalar + mixing"; แผนที่ (core/03_lanes/scalar_tensor/GOLDSTONE_HIGGS_PORTAL_MAP_2026-11-29.md) จาก Weinberg 2013 และงานที่ทดสอบต่อ (LHC, SN 1987A, ดาวนิวตรอน) กับ N_eff ล่าสุด
ผล: v2 ระดับ tree = Higgs-dilaton + Higgs portal ของ Weinberg ไม่มีข้อจำกัดเพิ่ม; ΔN_eff < 0.107 (Goldstein & Hill 2026) ตัด 0.39 ของ Weinberg; Goldstone ต้องหลุดสมดุลก่อน QCD (g* > 37.8), ΔN_eff ≥ 0.027 ถ้าเคยอยู่ในสมดุล
ระดับ: ไม่มี claim; §16 B1 วงการตอบแล้ว, B3 ความต่างจาก Weinberg เป็นศูนย์
ถัดไป: v2 ยังไม่มีความต่างที่วัดได้จากวงการโดยรวม; ผู้เขียนตัดสินว่าจะหาความต่างที่อื่นหรือรับ v2 เป็นการสังเคราะห์ของแบบจำลองที่มีอยู่

## 2026-11-29 — Card v2 global O(2): does a small λ_χ save the invisible Higgs width? (V2-GB)
ทำ: ผู้เขียนเลือก O(2) แบบ global ที่ λ_χ เล็ก; คำนวณ vertex r–Goldstone และ coupling ของ r กับสสารผ่าน metric Einstein frame (uet_card_v2_goldstone.py, physics test 82 ข้อ)
ผล: K_θθ = X/F; BR_inv = 1/(1 + R²c), c = 0.0128, R → n สำหรับมวล φ^(1−n)X^(n/2); ไม่ขึ้นกับ λ_χ, ρ₀; n = 1 ได้ 0.987, ขอบ ATLAS 0.107 ต้อง n ≥ 26
ระดับ: ไม่มี claim (การ์ดเป็นร่างคู่ขนาน); แก้ข้อ 2.2 ของ STRESS_15 ที่ถือว่า coupling ของสสารคงที่เมื่อ ρ₀ โต
ถัดไป: ผู้เขียนเลือก n ≥ 26, r เป็น scalar ที่ผสมกับ Higgs (Weinberg 2013) หรือ gauge O(2); ΔN_eff รอการเลือกนี้

## 2026-11-29 — Card v2 lane ชั้น 2–3 บน radial mode หนัก: อัตราเผาในอ่าง (V2-L2R)
ทำ: ผู้เขียนเลือก radial mode หนักเป็น lane ชั้น 2–3 (§11 ข้อ 8); โค้ด `03_lanes/scalar_tensor/uet_card_v2_radial_bath.py`, physics test 46 ตัว
ผล: r ในอ่าง Goldstone และ fermion ได้ KMS (Π>/Π< = e^(E/T)) และกลับสู่ Bose–Einstein; Γ = Γ₀(m/E)⟨1 + s n₁ + s n₂⟩ ตรงกับ Weldon; หยุดนิ่งได้ coth(m/4T) และ tanh(m/4T); ที่ความถี่ต่ำ Γ ∝ ω² (ไม่ใช่ ohmic แบบ v1); อ่างร้อนดันไปทาง Goldstone (16T²/m² เท่าเมื่อ T ≫ m)
ระดับ: `C_V2_L2_RADIAL_BURN` L1; ไม่เฉพาะกับ UET (thermal width ใน plasma)
ถัดไป: Landau damping ที่ momentum แบบ spacelike และชั้น 3 (capture จาก stream) ด้วย r

## 2026-11-29 — Card v2 layer 2: อ่างสสารทำให้ dilaton มีแรงเสียดทานไหม (V2-L2)
ทำ: ผู้เขียนเลือก derive ชั้น 2–3 ใหม่ด้วย mode ของ v2; โค้ด `03_lanes/scalar_tensor/uet_card_v2_dilaton_bath.py`, physics test 49 ตัว
ผล: อ่างที่ต่อผ่านมวลจาก field ทำให้ Q = qᵀKq̇ คงที่ทุกประวัติของอ่าง แรงเสียดทานของ dilaton แบบ homogeneous เป็นศูนย์ พลังงาน Q²F/2J แลกไปกลับ; มวลคงที่เปลี่ยน Q ที่ 2ξ(t); คลื่นแลกแบบไม่ย้อนกลับได้เฉพาะ k = m_r/2 (อัตรา εk/2)
ระดับ: `C_V2_L2_DILATON_NO_FRICTION` L1; ไม่เฉพาะกับ UET (scalar ที่มี shift symmetry, Mathieu)
ถัดไป: burn law ของ v1 ใช้กับ dilaton ไม่ได้; ผู้เขียนเลือก mode ของ lane ชั้น 2–3 (radial mode หนักหรือ Goldstone)

## 2026-11-29 — Literature map: does the v2 dilaton stay decoupled from matter at loop level?
ทำ: แผนที่งานวิจัย (core/03_lanes/scalar_tensor/DILATON_LOOP_DECOUPLING_MAP_2026-11-29.md) จาก Shaposhnikov & Zenhäusern 2009, Blas et al. 2011, Brax & Davis 2014, Ferreira, Hill & Ross 2016, Ghilencea 2015–2017, Cao et al. 2026
ผล: Brax & Davis 2014 ใช้แบบจำลองเดียวกับ v2 (λ = 4√f₀); ถ้า μ แปรตามสนามที่ให้ M_P ไดลาตอนไม่ต่อกับสสารทุกอันดับ เหลือ ≈ 8e-34 จาก graviton loop เทียบกับขอบ Cassini 3.4e-3; ถ้า μ คงที่ได้ α ระดับ 1
ระดับ: ไม่มี claim; §16 B1 วงการตอบแล้ว จึงไม่ derive ใหม่; v2 รับคำถามเปิดเรื่องความสมบูรณ์ของ scale-invariant regularization มาด้วย
ถัดไป: ถ้า ξ_χ ≠ 0 ผู้เขียนเลือกรูปของ μ; การทดสอบที่ทำให้ v2 ล้มได้ยังเป็น w(a)

## 2026-11-29 — Card v2 states the QCD mass condition (author decision)
ทำ: ผู้เขียนสั่งในแชต ("Yes, state it"); เพิ่มใน §1, §10, §11 ข้อ 5 ของ THEORY_CARD_V2_DRAFT.md และ matter_condition_qcd ใน JSON
ผล: ข้อกำหนดมวลดีกรี 1 รวม Λ_QCD ∝ φ ผ่าน regularization ที่รักษา scale symmetry (Shaposhnikov & Zenhäusern 2009); ผลพลังงานมืดของ v2 (ξ_φ ≈ 0.04) พึ่งพาข้อนี้
ระดับ: ไม่มี claim ใหม่; เป็นสมมติฐานเสริมที่ระบุชัด ยังไม่ได้ derive ว่า dilaton ไม่ต่อกับสสารที่ one loop
ถัดไป: wave L1 ลงทะเบียนการลดรูปเป็น exponential quintessence และทางแยกของเงื่อนไขมวล

## 2026-11-29 — DEM calibration cost: does UET bookkeeping remove DEM calibration runs?
ทำ: ตรวจว่าค่าไหนที่วงการยังต้องรัน DEM เพื่อจูน (Liu 2023, Lu 2014, Dufresne 2022, DeGiuli 2016, Dumont)
ผล: ความแข็ง ค่า restitution ของ coarse-grained DEM และเลขชี้กำลังของ μ(I) วงการ derive ด้วยบัญชีพลังงานแล้ว ส่วนที่ยังต้องจูน (การไถล การกลิ้ง รูปทรง) บัญชีอย่างเดียวให้ไม่ได้
ระดับ: ไม่มี claim; ปิด DEM ในฐานะโจทย์แสดงข้อดีด้านการคำนวณ เพราะไม่มีจุดที่แยกแยะได้ (§16)
ถัดไป: ผู้เขียนเลือกทางต่อ (Card v2 กับข้อมูลพลังงานมืด หรือสาขาอื่น)

## 2026-11-29 — DEM field map round 2: is the column-collapse gap still open?
ทำ: อ่าน Lube 2004, Staron & Hinch 2005, Larrieu 2006, Lagrée 2011, Siddani 2025 (ข้อความที่เปิดได้ฟรี)
ผล: แบบจำลองงบพลังงานของ column collapse มีแล้ว ได้เลขชี้กำลังถูก แต่ prefactor ผิด 2 เท่าถ้าไม่ calibrate μ; μ(I) จูนจาก DEM; การทดลองขัดกันว่าระยะไหลขึ้นกับแรงเสียดทานหรือไม่; Lube ไม่มีตารางรายครั้ง
ระดับ: ไม่มี claim; ช่องว่างที่ 1 แยกแยะได้ต่ำ จึงไม่เสนอ card; ช่องว่างที่ 2 วงการใช้ inertial number อยู่แล้วบางส่วน
ถัดไป: derive ว่า τ = E/P ต่างจาก I หรือไม่; หาวิธีเร็วที่วงการยังต้อง calibrate ด้วย DEM แต่ UET derive ได้จากค่าที่วัดแยก

## 2026-11-29 — DEM field map: does UET make granular computation faster?
ทำ: แผนที่วงการ DEM (core/03_lanes/game_physics/DEM_FIELD_MAP.md) จากบทคัดย่อ ไม่ดาวน์โหลดข้อมูล
ผล: บัญชีพลังงาน โมเมนตัม และ burn law อยู่ในวิธีเร็วของวงการแล้ว (coarse-grained DEM, Haff, สมการ silo ของ Darias 2020); ช่องว่างที่เหลือ: ODE งบพลังงานแบบไม่ฟิตสำหรับ column collapse, เกณฑ์สลับแบบจำลองจากเวลาเผาผลาญ, sleep ช่วงเบาบาง
ระดับ: ไม่มี claim; การเลือก DEM และช่องว่างทั้งสามเป็นข้อเสนอของ AI
ถัดไป: นับจุดข้อมูลของ Lajeunesse 2004/2005 กับ Lube 2004 และตรวจแบบจำลองพลังงานของ Staron & Hinch ก่อนเขียน question brief

## 2026-11-28 — Can UET physics make game physics cheaper? (game-physics lane)
ทำ: field map ฟิสิกส์ในเกม, lane ใหม่ core/03_lanes/game_physics (debris_bath.py, energy_budget.py, physics test 48 ข้อ), benchmark ด้วย run_benchmarks.py
ผล: แทนเศษวัตถุ 2,000 ชิ้นด้วยแรงลากจากทฤษฎีจลน์ + บัญชีพลังงานและโมเมนตัม ผิด 2–3% งานลด 2,000 เท่าต่อขั้น ไม่ต้อง calibrate; sleep ด้วยงบพลังงาน งานรวม −15% ฉากหลับเร็วขึ้นราว 30% ความคลาดเคลื่อนไม่เพิ่ม
ระดับ: ไม่มี claim; เทคนิคมีในวงการแล้ว (Langevin coarse-graining, energy sleep) UET ให้กรอบบัญชีที่ทำให้ไม่ต้องจูน
ถัดไป: เศษวัตถุที่ชนกันเอง, 3 มิติ, วัดเวลาในโค้ด engine จริง

## 2026-11-28 — Card v2 approved as a parallel card
ทำ: ผู้เขียนอนุมัติ Card v2 ในแชต ("Approve parallel card"); เพิ่ม approval ใน theory_card_v2_draft.json และ §12 ของการ์ด
ผล: v2 เป็นการ์ดคู่ขนาน (APPROVED); v1 ยังเป็นการ์ดหลัก; ระดับของสมการและ claim ไม่เปลี่ยน
ระดับ: ไม่มี claim ใหม่; check_schema ยังรับ Test Card ได้เฉพาะ v1 (แก้ตัวตรวจต้องขออนุมัติแยก)
ถัดไป: ลงทะเบียน derivation check ของ v2 เป็น claim L1 หรือ derive ชั้น 2–3 ด้วย mode ของ v2

## 2026-11-28 — Author decisions on Card v2
ทำ: ผู้เขียนตัดสิน 4 ข้อของ Card v2 ในแชต บันทึกใน §11 ของ THEORY_CARD_V2_DRAFT.md และ author_decisions ใน JSON
ผล: v2 คู่ขนานกับ v1; unimodular gravity (ข); χ คล้าย Higgs; รับข้อกำหนดมวลทุกตัวมาจาก field
ระดับ: การ์ดยังเป็น DRAFT (เลือกทางแล้ว แต่ยังไม่อนุมัติการ์ด); ไม่มี claim ใหม่
ถัดไป: ผู้เขียนอนุมัติการ์ดหรือไม่; หลังอนุมัติ derive ชั้น 2–3 ด้วย mode ของ v2

## 2026-11-28 — Theory Card v2, second draft (after V2-W4, V2-EF, V2-UM)
ทำ: เขียน core/THEORY_CARD_V2_DRAFT.md และ theory_card_v2_draft.json ใหม่จากผลสาม wave ข้างล่างและรายการเรื่องค้างใน topic 0.23 STRESS_14
ผล: เพิ่มข้อกำหนด "มวลทุกตัวมาจาก field", ทางเลือก gravity (ก)/(ข) พร้อมผล, ตาราง prediction, ผลต่อหลักฐาน v1 ทุกข้อ, สิ่งที่ยังไม่รู้
ระดับ: DRAFT ยังไม่อนุมัติ v1 ยังใช้อยู่; ไม่มี claim ใหม่
ถัดไป: ผู้เขียนตัดสิน 4 ข้อใน §11 ของการ์ด

## 2026-11-28 — Draft Card v2 under unimodular gravity: which w(a)? (V2-UM)
ทำ: Λ₀ จาก unimodular ใน Einstein frame และ integrate thawing (uet_card_v2_unimodular.py, physics test 29 ข้อ)
ผล: U = U₀ + A e^(−λσ), λ = 4√(ξ_φ/(1+6ξ_φ)) < 1.633; ถ้า U₀ = 0 w(a) ขึ้นกับ ξ_φ ตัวเดียว, wa/(1+w₀) ล็อกที่ −1.51 ถึง −1.28; λ = 0.48–0.77 ของวงการ ↔ ξ_φ ≈ 0.016–0.048
ระดับ: ไม่มี claim (การ์ดเป็น DRAFT); exponential quintessence ไม่ใช่ผลเฉพาะ UET
ถัดไป: ถ้าผู้เขียนเลือก (ข) Test Card ใหม่ต้องใช้ข้อมูลที่ไม่ได้ใช้ fit; วงการตอบรูปนี้แล้ว (§16 B1)

## 2026-11-28 — Does the draft Card v2 dilaton couple to matter? (V2-EF)
ทำ: Einstein frame ของ v2: Killing vector ของ field space, scalar charge, สเปกตรัมที่ vacuum (uet_card_v2_einstein.py, physics test 108 ข้อ)
ผล: มวลดีกรี 1 → charge = 0 พอดี ไม่มี Cassini bound บน ξ_φ; มวลคงที่ → Brans–Dicke ξ_φ ≤ 5.75e-6, β₀ = 0; สเปกตรัม {0, 0, m_r²}, ระยะ portal ≤ 0.21 fm
ระดับ: ไม่มี claim (การ์ดเป็น DRAFT); ตรงกับวรรณกรรม Higgs-dilaton ไม่ใช่ผลเฉพาะ UET
ถัดไป: ระดับควอนตัมต้องใช้ regularization ที่คงตัวต่อสเกล (ยังไม่ได้ทำ)

## 2026-11-28 — Do the draft Card v2 field equations follow from its action? (V2-W4)
ทำ: derivation check ด้วย sympy ของสมการ v2 ทั้งสี่ (uet_card_v2.py, physics test 65 ข้อ)
ผล: ตรงทุกสมการ (20 จุดต่อสมการ, rel < 1e-10); identity ใหม่ φE_φ + χE_χ + tr E = ½□J (scale current); de Sitter ที่ H² = β_eff φ₀²/(12ξ_φ) สำหรับ φ₀ ทุกค่า
ระดับ: ไม่มี claim (การ์ดเป็น DRAFT); เป็นสมการตำราของคลาส Higgs-dilaton
ถัดไป: V2-EF

## 2026-11-27 — Is optomechanical backaction antisymmetric in the detuning? (T042)
ทำ: Test Card T042 (ผู้เขียนอนุมัติก่อนเปิดรูป) อ่านจุดจากรูป Arcizet 2006 Fig. 4 และ Benevides 2017 Fig. 3a ด้วยโปรแกรม รันครั้งเดียว
ผล: INCONCLUSIVE; Arcizet R = +0.040 (ได้คู่จากหางเท่านั้น เพราะฝั่งน้ำเงินใกล้ศูนย์วัด damping ต่ำกว่า 0 ไม่ได้); Benevides R = +0.217 ± 0.106 (รูปเล็ก)
ระดับ: C_O8_OPTOMECHANICS_LANE ยัง L1; ไม่ใช่ผลเฉพาะ UET; มี deviation 2 ข้อที่ใส่ก่อนคำนวณ R และเปิดเผยไว้
ถัดไป: ต้องการข้อมูลตารางหรือรูปความละเอียดสูง และวัดเทียบที่ |Δ| เดียวกันทั้งสองฝั่งใต้ threshold
commit: acb826510 (draft) + approval + a79c55c0f (calibration, run) + this commit (result)

## 2026-11-27 — A lab lane for the layer 1 -> 2 -> 3 chain: optomechanics (O8)
ทำ: หาระบบในแล็บที่มี coupling แบบ ψ|χ|² และวัด coupling ได้ (STRESS_13 ข้อ 2.3); เลือก cavity optomechanics และ map ชั้น 2–3 ลงไป (uet_optomechanics_lane.py, ทดสอบ physics 8 ข้อ)
ผล: backaction คือแรงเสียดทานของชั้น 2 (ฝั่งแดง) และ capture ของชั้น 3 (ฝั่งน้ำเงิน) จาก coupling ตัวเดียว; threshold ของ parametric oscillation = R* ของชั้น 3; อัตราเย็นลงที่ −Δ ทำนาย threshold ที่ +Δ ได้โดยไม่มีพารามิเตอร์อิสระ
ระดับ: C_O8_OPTOMECHANICS_LANE L1; ไม่ใช่ผลเฉพาะ UET (optomechanics มาตรฐาน)
ถัดไป: ตรวจรูปข้อมูล (ปิดตัวเลข) ของงานที่วัดทั้งอัตราเย็นลงและ threshold บนอุปกรณ์เดียวกัน ก่อนร่าง Test Card
commit: dcf8cb419 (code) + this commit (records)

## 2026-11-27 — Where does combining sectors force new relations? (STRESS_13, J1)
ทำ: ทำแผนที่จุดต่อ 11 จุดระหว่างภาคและชั้นของ UET (topic 0.23 STRESS_13) และคำนวณจุดที่ยังไม่มีคนทำ: ψ ตัวเดียวทั้งเป็นพลังงานมืดและตัวกลาง portal (uet_portal_cosmology.py, ทดสอบ physics 4 ข้อ)
ผล: baryon ดัน ψ แบบ coupled quintessence; ที่ขอบ MICROSCOPE 1 + w0 เปลี่ยน 5.1e-5 ของตัวมันเอง วัดไม่ได้; ทุกจุดต่อเป็นความสัมพันธ์ระหว่างพารามิเตอร์อิสระ เล็กเกินวัด หรือเท่ากับฟิสิกส์เดิม
ระดับ: C_J1_PORTAL_IN_COSMOLOGY L1; ไม่ใช่ผลเฉพาะ UET
ถัดไป: หาระบบในแล็บที่ map กับภาค ψ–χ ที่ tree level ได้ เพื่อทดสอบความสัมพันธ์ชั้น 1 → 2 → 3 (จุดต่อ 7–8)
commit: 62ad7917b (code) + this commit (records)

## 2026-11-27 — Theory Card v2 drafted (Higgs-dilaton form)
ทำ: ร่าง Theory Card v2 ตามคำสั่งผู้เขียน (core/THEORY_CARD_V2_DRAFT.md + theory_card_v2_draft.json) จากผล S1, D1, C1, B1, A2
ผล: action ไม่มีพารามิเตอร์ที่มีมิติ; ไร้มิติ 5 ตัว (ξ_φ, ξ_χ, λ_χ, α, β) กับสเกลเดียว; สมการทุกบรรทัดยัง L0 (ยังไม่มี derivation check)
ระดับ: DRAFT ยังไม่อนุมัติ การ์ดที่ใช้อยู่ยังเป็น v1; ไม่มี claim ใหม่
ถัดไป: ผู้เขียนตัดสิน 3 ข้อ (แทน v1 หรือคู่ขนาน, gravity ปกติหรือ unimodular, lane ของ χ) แล้วจึงทำ W4-v2
commit: this commit

## 2026-11-27 — The Higgs-dilaton extension as a sandbox (A2)
ทำ: ลองเพิ่มพจน์ ξ_χ|χ|²R และ portal แบบ quartic แทน g_c (ทาง A ของ STRESS_12 แบบ sandbox ไม่แก้การ์ด) (uet_higgs_dilaton_sandbox.py, ทดสอบ physics 4 ข้อ)
ผล: พารามิเตอร์ 7 → ไร้มิติ 5 + สเกลเดียว; อัตราส่วนมวลทุกตัวเป็นอัตราส่วนของ coupling; การแลกเปลี่ยนสสารกับ space กลับมา; แต่ lane นิวคลีออนต้องใช้ α = 7.4e-38 ξ_ψ จึงย้ายลำดับขั้นไปไว้ใน coupling ไม่ได้อธิบาย
ระดับ: C_A2_HIGGS_DILATON_EXTENSION L1 (sandbox); ไม่ใช่ผลเฉพาะ UET
ถัดไป: ผู้เขียนตัดสินว่าจะรับเป็น Theory Card v2 ไหม
commit: 43a2c9f22 (code) + this commit (records)

## 2026-11-27 — What can an RG fixed point fix? (B1)
ทำ: แยกพารามิเตอร์ของการ์ดเป็น relevant/ไร้มิติ และดู one-loop flow ของภาค matter (ทาง B ของ STRESS_12) (uet_rg_closure.py, ทดสอบ physics 5 ข้อ)
ผล: fixed point ผูกได้แค่ λ_ψ, λ_χ, ξ_c; ค่าที่มีมิติ (Λ_eff, m_ψ, m_χ, g_c) ยังอิสระ; การ์ดไม่ปิดภายใต้ renormalization เพราะเกิดพจน์ ξ_χ|χ|²R (β = −λ_χ/(12π²) ที่ ξ_χ = 0)
ระดับ: C_B1_RG_FIXES_ONLY_DIMENSIONLESS L1; ไม่ใช่ผลเฉพาะ UET
ถัดไป: ทาง A2 (พจน์ Higgs-dilaton) ซึ่ง B1 บอกว่าอย่างน้อย ξ_χ|χ|²R ต้องมีอยู่แล้ว
commit: 362caffe5 (code) + this commit (records)

## 2026-11-27 — Can persistence selection fix the parameters? (C1)
ทำ: ดูว่าการคัดสรรด้วยการคงอยู่ (N = b τ) ในจักรวาลเดียวผูกค่าอะไรได้ (ทาง C ของ STRESS_12) (uet_selection_of_scale.py, ทดสอบ physics 5 ข้อ)
ผล: เลือกได้แค่สถานะ ไม่ใช่ค่าคงที่ของ action; สเกลของ S1 เป็นทิศราบ ทุกค่าอยู่ได้นานเท่ากัน จึงไม่ถูกเลือก; ถ้ามีพจน์มวล มวล Planck ลอย ≤ 2.3e-5 H (ต่ำกว่าขอบ LLR 96 เท่า)
ระดับ: C_C1_PERSISTENCE_SELECTS_STATES_NOT_COUPLINGS L1; ไม่ใช่ผลเฉพาะ UET
ถัดไป: ทาง B (asymptotic safety), ทาง A2 (พจน์ Higgs-dilaton)
commit: d082c1f1c (code) + this commit (records)

## 2026-11-27 — Can an attractor remove psi_i? (D1)
ทำ: ดูว่าศักย์ของ action แม่มี tracker/attractor ไหม (ทาง D ของ STRESS_12) และลอง S1 + พจน์มวล (uet_attractor.py, ทดสอบ physics 6 ข้อ)
ผล: ไม่มี tracker; 1 + w0 = 0.256 ψ_i² (exponent 2.0000) จึงยังต้อง fit ψ_i; S1 + มวลให้ exponential ที่ลบ ψ_i ได้ แต่ Cassini บังคับ 1 + w ≤ 7.7e-6 และยังต้องจูนพลังงานสุญญากาศ
ระดับ: C_D1_ATTRACTOR_INITIAL_CONDITIONS L1; ไม่ใช่ผลเฉพาะ UET (thawing, cosmon)
ถัดไป: ทาง C (การคัดสรรด้วยการคงอยู่), ทาง B (asymptotic safety), ทาง A2 (พจน์ Higgs-dilaton)
commit: fdf434a72 (code) + this commit (records)

## 2026-11-27 — What is left of the parent action under scale symmetry? (S1)
ทำ: บังคับสมมาตรของสเกลกับ action แม่โดยไม่เพิ่มพจน์ (ทาง A ของ STRESS_12 ที่ผู้เขียนเลือก) ตรวจด้วย geometry ของ sympy (uet_scale_symmetry.py, ทดสอบ physics 17 ข้อ)
ผล: พารามิเตอร์ 7 ตัวเหลือไร้มิติ 3 ตัวกับสเกลเดียว แต่ portal, มวลทุกตัว และพลังงานมืดแบบ thawing ถูกห้าม; ได้ Brans-Dicke ที่ Cassini บังคับ ξ_c ≤ 5.75e-6 และพลังงานมืดต้องใช้ λ/ξ² = 2.9e-120
ระดับ: C_S1_SCALE_INVARIANT_RESTRICTION L1; ไม่ใช่ผลเฉพาะ UET (induced gravity, Higgs-dilaton)
ถัดไป: ถ้าจะคืน portal และมวลต้องเพิ่มพจน์แบบ Higgs-dilaton เป็น Theory Card v2 ซึ่งผู้เขียนต้องตัดสิน
commit: 8e089c344 (code) + this commit (records)

## 2026-11-26 — Layer 3 as survival optimisation: the fuel order of a fast (D21)
ทำ: `uet_fuel_order.py` (การคัดเลือกจากการอยู่รอดของชั้น 3 = การหาทางรอดนานที่สุดแบบ Clark-Mangel; ใช้เพดานการปล่อยไขมัน k F^(2/3) จาก Hall 2010 และส่วนโปรตีนขั้นต่ำ q0) + physics tests 34 ข้อ + FORMAL contract
ผล: เผาไขมันให้มากที่สุดเท่าที่ทำได้ไม่มีกฎไหนชนะ; ระยะที่ 3 เริ่มเมื่อไขมันต่ำกว่า F* = [(1-q0) e/(rho_F k)]^(3/2); การคำนวณย้อนกลับ (DP) บรรจบสู่ผลเดียวกัน; ข้อค้นพบ: ลำดับการเผาสำคัญแค่เรื่องไขมันที่เหลือตอนตาย (พลังงานอนุรักษ์) การถนอมโปรตีนช่วงแรกจะคุ้มก็ต่อเมื่อการเสียโปรตีนมีต้นทุนต่อการทำงานก่อนตาย
ระดับ: C_L3_FUEL_ORDER → L1_CONSISTENT (ตรวจการสังเคราะห์กับ Clark-Mangel/Noren-Mangel ไม่ใช่ผลเฉพาะของ UET)
ถัดไป: Test Card กับสัตว์ที่วัดไขมันตอนเริ่มระยะที่ 3 (ต้องหาข้อมูลเปิดและตรวจรูปข้อมูลก่อน)
commit: b0e255d37 (code) + this commit (records)

## 2026-11-25 — Does L.'s survival-burn exponent hold for other fasts? (T036, D20)
ทำ: Test Card T036 (beta ของ D20 กับการอดอาหารอีก 10 ครั้งในตาราง 2 ของ Benedict: Succi 7 ครั้ง, Jacques, Beauté, Schenk) ผู้เขียนอนุมัติ 5763313c7 ก่อนคัดลอก; รันครั้งเดียว
ผล: beta ร่วม = 4.3 (ช่วง 95% 3.5-5.2) สูงกว่าช่วงที่ปรับเทียบจาก L. (1.5-2.6) และเกินเส้นตก 3.3 → FAILED; ร่างกายอื่นชะลอการเผาผลาญแรงกว่า L. อีก
ระดับ: C_L3_SURVIVAL_BURN → FAILED (beta ค่าเดียวใช้ข้ามร่างกายไม่ได้); ทิศทาง beta > 1 ยังเห็นในข้อมูล แต่ไม่ได้ทดสอบ ต้องเป็นสมมติฐานใหม่ถ้าจะอ้าง
ถัดไป: ผู้เขียนตัดสินว่าจะตั้งสมมติฐานใหม่ "beta > 1 โดยไม่กำหนดค่า" หรือหยุดเส้นนี้
commit: 5763313c7 (approval) + data commit + this commit (result)

## 2026-11-25 — Does the survival-burn exponent carry to a 382-day fast? (T035, D20)
ทำ: Test Card T035 (beta ของ D20 กับการอดอาหาร 382 วัน, Stewart & Fleming 1973) ผู้เขียนอนุมัติ 6471b5280 ก่อนอ่าน; รันครั้งเดียว
ผล: INCONCLUSIVE: บทความมีแค่น้ำหนักวันแรก 206.8 กก. กับวันสุดท้าย 81.6 กก. ไม่มีเส้นน้ำหนักตามเวลา (รูปที่ 1 เป็นภาพถ่าย ไม่ใช่กราฟ)
ระดับ: C_L3_SURVIVAL_BURN คง L0 (ยังไม่มีการทดสอบอิสระ)
ถัดไป: หาการอดอาหารยาวที่มีน้ำหนักรายวันหรือรายสัปดาห์ (เช่น Thomson 1966, Runcie 1970 ถ้าเปิดได้)
commit: 6471b5280 (approval) + data commit + this commit (result)

## 2026-11-25 — A survival process as a burn that follows the store (D20)
ทำ: `uet_survival_burn.py` (dR/dt = -P0 (R/R0)^beta: สูตรปิด อัตราต่อหน่วย เวลาถึงเกณฑ์ ตัวประมาณ beta จากสองช่วง) + physics tests 38 ข้อ + FORMAL contract
ผล: beta = 1 คือ D14 (ตกใน T030), beta > 1 คือระบบลดการเผาผลาญเมื่อของสำรองลด อัตราต่อหน่วยจึงลดลง; ปรับเทียบจาก Benedict 1915 ได้ beta = 1.95 (1.5-2.6 ตามช่วง) ซึ่งเป็นการปรับเทียบ ไม่ใช่การทดสอบ
ระดับ: C_L3_SURVIVAL_BURN → L0_SPECULATIVE (สมมติฐานใหม่หลัง FAILED; คณิตศาสตร์ผ่านระดับ L1)
ถัดไป: Test Card กับการอดอาหารอีกรายที่ไม่เคยใช้ (Stewart & Fleming 1973, 382 วัน) ว่า beta อยู่ในช่วงเดียวกันไหม
commit: 0afa07125 (code) + this commit (records)

## 2026-11-25 — Does protein loss rise as fat runs out in a fast? (T034, D15)
ทำ: Test Card T034 (D15 กับการสลายโปรตีนระหว่างอดอาหาร 10 วัน, Laurens et al. 2021) ผู้เขียนอนุมัติ b3f07785a ก่อนอ่านกราฟ; รันครั้งเดียว
ผล: INCONCLUSIVE ตามกฎ: กราฟมีวันอดอาหารแค่ 3 วัน (การ์ดต้องการ 6); ข้อสังเกตที่ไม่ใช้ตัดสิน: โปรตีนสลาย 41.7 → 31.3 g/วัน (วัน 1 → 9) ลดลง ตรงข้ามกับที่ D15 (ไขมัน = บ่อ) ทาย
ระดับ: C_L3_AFTER_CLOSING คง L1 (ยังไม่มีการทดสอบที่ตัดสินได้)
ถัดไป: ข้อมูลอดอาหารที่วัดโปรตีนรายวันครบ หรือข้ามไปทดสอบข้ออื่น
commit: b3f07785a (approval) + data commit + this commit (result)
## 2026-11-26 — How fast does structure grow in the parent action? (C3)
ทำ: G ที่สสารรู้สึกในขีด quasi-static (Boisseau et al. 2000) + สมการการเติบโตเชิงเส้นบนฉากหลัง C2 (uet_frw_growth.py, ทดสอบ physics 7 ข้อ)
ผล: จุดดีสุด T041 โตช้ากว่า ΛCDM -0.44% (fD ที่ z = 0.5 -1.07%); จุดอื่นที่ผ่านขอบเขต -1.5% ถึง -4.3%; ส่วนใหญ่มาจากฉากหลัง ไม่ใช่การคัปปลิง
ระดับ: C_C3_FRW_GROWTH L1; ไม่ใช่ผลเฉพาะ UET (extended quintessence)
ถัดไป: Test Card เทียบ f sigma8 หรือ S8 (ต้องขออนุญาตข้อมูลและให้ผู้เขียนอนุมัติก่อน)
commit: 020c0b435 (code) + this commit (records)

## 2026-11-26 — Does the parent action's dark energy survive the CMB? (T041)
ทำ: Test Card T041 (CMB distance priors ของ Chen et al. 2019 + DESI DR2 BAO + Pantheon+) ผู้เขียนอนุมัติ 75ded3d26 ก่อนเปิดข้อมูล; รันครั้งเดียว 76 นาที
ผล: dchi2 เทียบ CPL = 3.94 (ผ่าน <= 4) → PASS แบบเฉียดเส้น; ตอนไม่มี CMB (T040) ได้ 0.03; CPL ดีกว่า LCDM 5.4 แต่ UET ดีกว่าแค่ 1.5
ระดับ: C_C2_FRW_CMB_ANGLE → L2_CONFRONTED (ผู้เขียนอนุมัติ 2026-11-26); จุดดีสุดอยู่ขอบกริด (xi_c = 0.05, psi_i = 0.1); ไม่ใช่ผลเฉพาะ UET
ถัดไป: CMB likelihood เต็มรูปแบบ (มี perturbation) หรือกริดที่กว้างขึ้น ต้องเป็นการ์ดใหม่
commit: 75ded3d26 (approval) + f846978f1 (run) + this commit (result)

## 2026-11-26 — Background back to recombination and the CMB angle (C2)
ทำ: ใส่รังสีในสมการ FRW ของ C1, ปล่อย ψ ที่ z = 1e6 และคำนวณมุม θ* = r_s/D_M ของ CMB (uet_frw_cmb.py, ทดสอบ physics 8 ข้อ)
ผล: ξ_c = 0 w(a) เท่ากับ C1 ภายใน 1e-4; ξ_c ≠ 0 ขยับ w0 ได้ถึง 0.05; θ* ขยับจาก ΛCDM +0.57% ที่จุดดีสุดของ T040 (Planck วัดได้ราว 0.03%)
ระดับ: C_C2_FRW_CMB_ANGLE L1; ไม่ใช่ผลเฉพาะ UET (extended quintessence)
ถัดไป: Test Card ใส่ CMB prior (ต้องขออนุญาตข้อมูลและใช้นิยาม z* เดียวกันทั้งโมเดลและข้อมูล)
commit: 76de8050b (code) + this commit (records)

## 2026-11-25 — Does the parent action's dark energy fit BAO + supernovae? (T040)
ทำ: Test Card T040 (ร่างเป็น T033, อนุมัติ 3942abe2b ก่อนเปิดข้อมูล; เปลี่ยนเลขเพราะชน) w(a) ของ C1 กับ DESI DR2 BAO + Pantheon+ ไม่ใช้ CMB; รันครั้งเดียว
ผล: dchi2 เทียบ CPL = 0.03 (ผ่าน <= 4) → PASS; ดีกว่า LCDM 5.1; จุดดีสุด xi_c = -0.003, w0 = -0.90, wa = -0.12
ระดับ: C_C1_FRW_DARK_ENERGY → L2_CONFRONTED (ผู้เขียนอนุมัติ 2026-11-25); ไม่ใช่คำทำนายเฉพาะของ UET (quintessence แบบ thawing ให้ผลเดียวกัน)
ถัดไป: ใส่ CMB prior (option B) จะทดสอบได้คมกว่า ต้องเป็นการ์ดใหม่
commit: 3942abe2b (approval) + 430b664d7 (run) + this commit (result)

## 2026-11-25 — Do real power plants run at the max-power ceiling? (T033)
ทำ: Test Card T033 (D13 กับโรงไฟฟ้าจริง 13 แห่ง จากตารางของ Esposito et al. 2010) ผู้เขียนอนุมัติ ad04e5965 ก่อนอ่านตาราง; รันครั้งเดียว
ผล: ค่ามัธยฐานความห่างจาก 1 - sqrt(Tc/Th) = 19% (ผ่าน <= 10%, ตก >= 25%) → INCONCLUSIVE; นิวเคลียร์สมัยใหม่เกินเพดาน 12-22% กังหันก๊าซต่ำกว่า 23-28%
ระดับ: C_L3_OPENNESS_ORDER → L2_CONFRONTED (ผลสรุปไม่ได้, ผู้เขียนอนุมัติ 2026-11-25); การตีความ "ระบบจริงทำงานที่เพดาน" ยังไม่ยืนยันและยังไม่ถูกลบ
ถัดไป: เพดานที่ไม่สมมาตร (การสูญเสียสองข้างไม่เท่ากัน) ต้องเป็น wave ใหม่ ถ้าผู้เขียนต้องการ
commit: ad04e5965 (approval) + data commit + this commit (result)

## 2026-11-25 — First batch of L1 claims confronted with data (T031, T032)
ทำ: Test Card T031 (D17 กับ Gravity Probe B) และ T032 (D18 กับดาวคู่ SB9) ผู้เขียนอนุมัติ 27484cf81 ก่อนอ่านข้อมูล; รันครั้งเดียว
ผล: T031 ทาย 39.17 mas/yr วัดได้ 37.2 ± 7.2 (z = 0.27) PASS; T032 วงโคจรวงกลม 78% ที่คาบ 1-3 วัน ลดลงตามลำดับถึง 18% ที่ 100-300 วัน (rho = -1) PASS
ระดับ: C_L3_MACH_FRAME_DRAGGING และ C_L3_TIDAL_SETTLING → L2_CONFRONTED (ผู้เขียนอนุมัติ 2026-11-25); การทดสอบอ่อน ผลรู้คร่าว ๆ อยู่ก่อน ไม่ใช่ผลเฉพาะของ UET
ถัดไป: ชุดที่สองเลือกข้อที่ AI ตีความฟิสิกส์ไปใช้กับระบบอื่น ซึ่งมีโอกาสตกจริง
commit: 27484cf81 (approval) + d64214d69, b3fcc9320 (data) + 903bc0043 (results) + 7c1a12641 (L2)

## 2026-11-24 — What does resisting free fall cost? (D19)
ทำ: `uet_price_of_resisting.py` (ความเร็วที่จรวดเสียให้แรงโน้มถ่วง, ค่าลอยค้าง, เวลาของตัวเองที่เสียเมื่อไม่ตกอิสระ) + physics tests 46 ข้อ + FORMAL contract
ผล: จรวดตัวอย่างขึ้นตรงเสียความเร็ว 32% ให้แรงโน้มถ่วง; ลอยค้าง 1 นาทีเสีย 588 m/s, ลอยค้าง 1 ตันใช้ 14.7 MW; ยืนบนพื้นฝืนได้โดยไม่ใช้พลังงาน; นาฬิกาที่ตกอิสระเดินนานที่สุดเสมอ (โยนขึ้น 2 วินาทีได้เพิ่ม 3.6e-16 s = g^2 T^3/24c^2)
ระดับ: C_L3_PRICE_OF_RESISTING → L1_CONSISTENT (Tsiolkovsky, maximal aging ไม่ใช่ผลเฉพาะของ UET)
ถัดไป: ผู้เขียนตัดสินว่าการตีความ "ฝืน = ความเร่งที่วัดเองได้ไม่เป็นศูนย์" ตรงกับที่ตั้งใจหรือไม่
commit: 4c9b127bc (code) + this commit (records)

## 2026-11-24 — Does an orbit settle by itself where motion stops resisting? (D18)
ทำ: `uet_tidal_settling.py` (อัตราที่วัตถุถูกบีบ F = <|dT/dt|^2> ในกรอบของตัวเอง + พลังงานต่ำสุดที่โมเมนตัมเชิงมุมคงที่) + physics tests 32 ข้อ + FORMAL contract
ผล: วงกลม F = 18 (GM/a^3)^2 (n - omega)^2; ล็อกแล้วแต่วงรี F = 63 (GM/a^3)^2 n^2 e^2; F = 0 เฉพาะวงกลมและหมุนตรงจังหวะ ซึ่งเป็นพลังงานต่ำสุดเมื่อ mu a^2 > 3 I (Darwin-Hut); โลกยังถูกดวงจันทร์บีบ 1.25e4 ดวงจันทร์ถูกโลกบีบ 0.2 (หน่วยธรรมชาติ)
ระดับ: C_L3_TIDAL_SETTLING → L1_CONSISTENT (ทฤษฎีไทดัลของ Darwin-Hut-Zahn ไม่ใช่ผลเฉพาะของ UET); ตีความ "ความฝืน" = F โดย AI
ถัดไป: Test Card กับดาวคู่จริง (คาบที่วงโคจรกลายเป็นวงกลมเทียบกับอายุกระจุกดาว) ต้องให้ผู้เขียนอนุมัติก่อนเปิดข้อมูล
commit: d37baad7f (code) + this commit (records)

## 2026-11-24 — Does surrounding matter decide what "not rotating" means? (D17, Mach)
ทำ: `uet_mach_frame_dragging.py` (สมการหมุนช้าของ GR ผ่านเปลือกมวลที่หมุน คำนวณเชิงตัวเลขแล้วเทียบกับ Brill-Cohen 1966) + physics tests 15 ข้อ + FORMAL contract
ผล: กรอบเฉื่อยข้างในหมุนตาม (4/3) GM/(Rc^2) ของการหมุนเปลือก และหมุนตามเต็มที่เมื่อเปลือกใกล้ขอบฟ้าของตัวเอง; สสารในรัศมีฮับเบิลมี GM/(Rc^2) = 0.16 (ทั้งความหนาแน่นวิกฤต 0.5) ซึ่งอยู่ในระดับที่สสารกำหนดกรอบได้ (ภาพประกอบ ไม่ใช่แบบจำลองจักรวาล)
ระดับ: C_L3_MACH_FRAME_DRAGGING → L1_CONSISTENT (Lense-Thirring/Brill-Cohen ไม่ใช่ผลเฉพาะของ UET); กับ D16: การตกอิสระไม่อิสระจากวัตถุอื่นทั้งแรงไทดัลและการหมุน
ถัดไป: แบบจำลองจักรวาลที่ขยายตัวจริง (การรบกวนของ FLRW) ถ้าผู้เขียนต้องการตอบหลักของมัคให้ครบ
commit: 1e490a211 (code) + this commit (records)

## 2026-11-24 — Is free fall really free of the other bodies? (D16)
ทำ: `uet_free_fall_freedom.py` (แรงไทดัลที่การตกอิสระลบไม่ได้ เทียบกับแรงยึดตัวเองของระบบ G m/r^3) + physics tests 34 ข้อ + FORMAL contract
ผล: โลก 1e-7 (ดวงจันทร์); ระบบสุริยะถึงเนปจูน 5e-12; ทางช้างเผือก 0.1 (แอนโดรเมดา); กลุ่มกาแล็กซีท้องถิ่น 0.24 (Λ, รัศมีแรงโน้มถ่วงศูนย์ 1.6 Mpc); กระจุกเวอร์โก 6e-3 (Λ)
ระดับ: C_L3_FREE_FALL_FREEDOM → L1_CONSISTENT (Hill sphere/zero-gravity radius ไม่ใช่ผลเฉพาะของ UET); จักรวาลวัตถุเดียวใช้แทนส่วนหนึ่งของจักรวาลเราได้เฉพาะที่ epsilon << 1
ถัดไป: หลักของมัค (ความเฉื่อยมาจากสสารอื่นหรือไม่) ยังเปิด; ถ้าผู้เขียนต้องการ ทดสอบกับการวัดมวลกลุ่มกาแล็กซีท้องถิ่นจริง (ต้องมี Test Card)
commit: b373a10d2 (code) + this commit (records)

## 2026-11-24 — What does the full layer 3 do after the supply stops? (D15)
ทำ: `uet_layer3_after_closing.py` (สมการชั้น 3 เต็ม: บ่อ R กับโครงสร้าง n ที่กินบ่อ) + physics tests 73 ข้อ + FORMAL contract
ผล: ของสำรองรวมลดด้วย δR + Fn/τ อัตราต่อหน่วยเริ่มระหว่าง δ กับ 1/τ แล้วไปจบที่ตัวที่ช้ากว่า จึงช้าลงในที่สุดเสมอ; ตอนมีอาหาร โครงสร้างโตแบบทบต้นแล้วกดบ่อลงถึง R* = 1/(aτ) ไม่ใช่ศูนย์
ระดับ: C_L3_AFTER_CLOSING → L1_CONSISTENT (consumer-resource ไม่ใช่ผลเฉพาะของ UET); สร้างหลังเห็น T030 จึงใช้ T030 ทดสอบไม่ได้
ถัดไป: Test Card กับข้อมูลชุดอื่นที่แยกบ่อกับโครงสร้างได้ (เช่นการอดอาหารที่วัดไขมันและโปรตีนแยกกัน)
commit: 96e57b042 (code) + this commit (records)

## 2026-11-23 — Does a fasting body leak like a closed pool? (T030)
ทำ: Test Card T030 (ผู้เขียนอนุมัติ 9527c2180 ก่อนอ่านตาราง) กับน้ำหนักตัวรายวันของ L. ที่อดอาหาร 31 วัน (Benedict 1915, public domain) วันที่ 6–31
ผล: อัตราลดต่อน้ำหนักตัวลดลงจาก 0.682 เป็น 0.629 %/วัน, r = 0.922 ต่ำกว่าเส้นตก 0.934 (exponential ต้องอยู่ใน 1 ± 0.022, เผาผลาญคงที่ต้องได้ 1.089)
ระดับ: C_L3_OPENNESS_LAYER3 → FAILED (บ่อปิดที่รั่วด้วย delta คงที่ไม่ใช่ภาพของร่างกายที่หยุดได้รับอาหาร; พีชคณิตของ D14 ยังถูกในฐานะคณิตศาสตร์)
ถัดไป: delta ที่เปลี่ยนตามสภาพ (เช่นการปรับลดเมแทบอลิซึม) ต้องเป็นสมมติฐานใหม่ L0 พร้อมการ์ดใหม่ ถ้าผู้เขียนต้องการ
commit: 9527c2180 (approval) + this commit (data, run, records)

## 2026-11-23 — Does openness compose with layer 3? (D14)
ทำ: `uet_openness_layer3.py` (เอางานที่ระบบดึงได้จากความเปิดใน D13 ไปเติมบ่อของชั้น 3 ใน L3-2: dR/dt = S − δR) + physics test 32 ตัว (ODE ของบ่อเทียบเวลาอยู่รอด/เวลาเกิดแบบสูตรปิด rel < 1e-9, identity ของเกณฑ์สองตัว, การลู่ออกแบบ log ที่เกณฑ์ ลำดับ 1)
ผล: ประกอบกันได้โดยไม่ต้องเพิ่มพารามิเตอร์: เกณฑ์ของ D13 กับเกณฑ์ของ L3-2 เป็นเงื่อนไขเดียวกัน; ปิดระบบแล้วโครงสร้างอยู่ต่อได้ ln(R_ss/R*_i)/δ; เปิดระบบแล้วโครงสร้างเกิดหลัง −ln(1 − R*_i/R_ss)/δ ซึ่งยาวไม่สิ้นสุดเมื่อความเปิดเข้าใกล้เกณฑ์
ระดับ: C_L3_OPENNESS_LAYER3 → L1_CONSISTENT (การตรวจการสังเคราะห์ ไม่ใช่ผลเฉพาะของ UET); "ระบบปิดตาย" คือเวลาอยู่รอดหลังปิด ซึ่งกำหนดโดยการรั่วของบ่อ δ
ถัดไป: หาระบบจริงที่วัดได้ทั้งความเปิด การรั่ว และเวลาอยู่รอดหลังถูกตัดขาด (เช่นเซลล์อดอาหาร หรือระบบนิเวศที่ถูกตัดแหล่งพลังงาน) เป็น Test Card
commit: 2044312a3 (code) + this commit (records)

## 2026-11-23 — More open, more order? Who makes the order? (D13)
ทำ: `uet_openness_order.py` (ระบบอยู่ระหว่างด้านร้อน T_h กับด้านเย็น T_c ต่อกันด้วยการนำความร้อน g_h, g_c; ข้างในอาจมีเครื่องยนต์ของตัวเอง) + physics test 43 ตัว (หาค่าสูงสุดเชิงตัวเลขเทียบสูตรปิด rel < 1e-10, limit สองแบบลำดับ 1, กฎข้อ 2 ทุกจุด, identity ของเกณฑ์อยู่รอด)
ผล: ความเปิด K = g_h g_c/(g_h + g_c) เป็นเพดาน: งานสูงสุด K (√T_h − √T_c)² จึงยิ่งเปิดยิ่งเก็บระเบียบได้มาก; ความเปิดเท่ากันแต่ไม่มีเครื่องยนต์ของระบบเองได้งาน 0 และสร้าง entropy มากที่สุด; โครงสร้างอยู่รอดเมื่อ K ≥ T_c σ_d/(√T_h − √T_c)² ระบบปิดเก็บระเบียบไม่ได้
ระดับ: C_L3_OPENNESS_ORDER → L1_CONSISTENT (Novikov/Curzon–Ahlborn ไม่ใช่ผลเฉพาะของ UET); ตรงกับคำผู้เขียน: ความเปิดเป็นเพดาน ระเบียบมาจากระบบ สภาพแวดล้อมเป็นข้อจำกัดไม่ใช่ตัวเลือก
ถัดไป: ทดสอบกับระบบจริงที่วัดได้ทั้งความเปิดและระเบียบ (ต้องมี Test Card) หรือแบบที่ถ่ายเทด้วยการแผ่รังสี (T⁴) แทนการนำ
commit: 8c0c3628f (code) + this commit (records)

## 2026-11-23 — Merger card renumbered T028 → T029
ทำ: เปลี่ยนเลขการ์ดมวลที่หายของหลุมดำชนกันจาก T028 เป็น T029 เพราะ PR #78 ใช้เลข T028 บน main ไปก่อน (การ์ด สคริปต์ contract และผล)
ผล: เนื้อหา เกณฑ์ การอนุมัติ ข้อมูล และตัวเลขไม่เปลี่ยน; ประวัติเดิม draft f0f681c87, อนุมัติ 9725e1e1d, รัน 7473e3007; บันทึกเดิมที่เขียนว่า T028 สำหรับการ์ดนี้หมายถึง T029
ระดับ: ไม่เปลี่ยน (C_L3_FALLING_TOGETHER ยังเป็น L2)
ถัดไป: merge กับ main
commit: this commit

## 2026-11-23 — How full is space? (D12)
ทำ: `uet_space_capacity_used.py` (entropy ที่อยู่ในขอบฟ้าเหตุการณ์วันนี้ เทียบกับเพดาน Gibbons-Hawking) + physics test 37 ตัว (entropy ของรังสีจากปริพันธ์ Bose/Fermi เทียบสูตรปิด, รัศมีขอบฟ้าสองทาง, limit ลำดับ 3, identity หลุมดำ/ขอบฟ้า)
ผล: เพดาน 3.3e122 k; ขอบฟ้าเหตุการณ์วันนี้ 16.7 Gly; รังสีใช้ไป 1.4e-34, หลุมดำยักษ์ราว 8e-21 (ค่าตัวอย่างที่ AI เลือก); ถ้าสสารทั้งหมดในขอบฟ้ายุบเป็นหลุมเดียวก็ใช้ได้แค่ 0.157 = (Om/OL)^2 (R_eh H_L/c)^6
ระดับ: C_L3_SPACE_CAPACITY_USED → L1_CONSISTENT (Gibbons-Hawking ไม่ใช่ผลเฉพาะของ UET); space "ไม่เปิด 100%" จริง แต่วันนี้ใช้ไปราวหนึ่งในแสนล้านล้าน และสสารเติมจนเต็มไม่ได้
ถัดไป: เทียบกับฟังก์ชันมวลหลุมดำที่วัดได้ (ข้อมูลภายนอก ต้องมี Test Card) หรือถามว่าการจัดระเบียบของระบบเอง (ไม่ใช่ space) ใช้ความจุนี้อย่างไร
commit: 05f338cca (code) + this commit (records)

## 2026-11-23 — One free-falling mass alone: does its fall burn anything? (D11)
ทำ: แก้บันทึกเรื่องผัด/คลุก (เป็นคำอธิบาย ไม่ใช่แบบจำลอง) + `uet_lone_body_gr.py` (จักรวาลที่มีมวลเดียวตกอิสระ ไม่ใส่ Λ ไม่มีขอบฟ้า) + physics test 43 ตัว (กำลังคลื่นจากตำแหน่งด้วยอนุพันธ์สเปกตรัมเทียบสูตรปิดสองระบบ rel < 1e-10, การเคลื่อนที่สม่ำเสมอ dddQ = 0, การพองยุบทรงกลม Q_TF = 0, limit m² ลำดับ 1)
ผล: มวลเดียวที่ตกอิสระไม่แผ่และไม่สูญเสียอะไรเลย (P = 0 พอดี) ตกอิสระเฉยๆ แยกจากอยู่นิ่งไม่ได้; จะเสียพลังงานต้องมีอย่างอื่น: ส่วนของตัวเองที่หมุนไม่สมมาตร, วัตถุที่สอง (ลดลงตาม m², ดวงอาทิตย์กับโลก 196 W) หรือ Λ
ระดับ: C_L3_LONE_BODY_GR → L1_CONSISTENT (Birkhoff + หลักสมมูล + สูตร quadrupole ไม่ใช่ผลเฉพาะของ UET); ข้อจำกัด (ผู้เขียน): Schwarzschild นิ่ง จึงเป็นภาพหยุดนิ่ง ไม่ใช่จักรวาลที่เริ่มขึ้นและเป็นพลวัต; ขั้น "space → พฤติกรรม → เผาผลาญ" ของผู้เขียนไม่มีสมการใน GR สำหรับวัตถุเดียว ถ้า UET จะมีขั้นนี้ต้องมีกฎของตัวเอง และกฎนั้นจะต่างจาก GR ตรงนี้
ถัดไป: ผู้เขียนตัดสินว่าขั้นนี้คือสิ่งที่ UET เสนอเพิ่มหรือไม่ ถ้าใช่ เขียนเป็นสมการแล้วหาข้อมูลที่แยกจาก GR ได้
commit: a9a5f88b2 (records fix) + 6a2fb65b9 (code) + this commit (records)

## 2026-11-23 — T028: mass radiated in black-hole mergers against GWTC
ทำ: ดาวน์โหลดรายการ GWTC จาก GWOSC (391 เหตุการณ์, ล็อก sha256) + Test Card T028 (ผู้เขียนอนุมัติก่อนรัน) + รันหนึ่งครั้ง
ผล: 225 จาก 227 การรวมหลุมดำที่เกือบไม่หมุน เสียมวลระหว่าง 0.0572 η กับเพดานทฤษฎีบทพื้นที่ ไม่มีตัวไหนเกินเพดาน; มวลที่หายจริง 3.13 เท่าของส่วนหมุนเข้าหากัน (ช่วงชนและ ringdown ที่ D8 ไม่รวมคือส่วนที่เหลือ)
ระดับ: C_L3_FALLING_TOGETHER → L2_CONFRONTED (ผู้เขียนอนุมัติ 2026-11-23); แบบทดสอบอ่อน มวลหลังชนมาจากการคำนวณ GR ไม่ใช่ผลเฉพาะของ UET; สาขาผัดยังไม่ได้ทดสอบ
ถัดไป: แบบทดสอบที่คมกว่า (posterior samples แทนค่ามัธยฐาน) หรือหาจุดที่ UET ทำนายต่างจาก GR
commit: f0f681c87 (draft) + 9725e1e1d (approval) + 7473e3007 (run) + this commit (records)

## 2026-11-22 — The record of a vanished mass in the real universe
ทำ: `uet_record_real_universe.py` (optical depth ของก๊าซระหว่างกาแล็กซี + memory ของการรวมหลุมดำ) + physics test 29 ตัว (สัมประสิทธิ์ memory 17/96 จากปริพันธ์, limit ยุคสสารลำดับ 3, การบวกกันได้ของ τ)
ผล: บันทึกแยกเป็นสามทาง: (1) รังสีที่ปล่อยตอนนี้หลุดรอดสสารเกือบหมด (τ ทั้งอนาคต = 7.3e-4); (2) บันทึกจากยุคแรกถูกสสารดูดไว้ (τ = 2.4 ถึง z = 100); (3) เหตุการณ์ไม่สมมาตรทิ้ง memory ในเรขาคณิต Δh = GE sin²i(17+cos²i)/(24c⁴r) (ตัวอย่าง 2.5e-22)
ระดับ: C_L3_RECORD_REAL_UNIVERSE → L1_CONSISTENT (ไม่ใช่ผลเฉพาะของ UET); space แบบ Λ ไม่เก็บอะไรทั้งสองแบบจำลอง เรขาคณิตจากมวลเก็บเหตุการณ์ไม่สมมาตร
ถัดไป: Test Card เรื่อง memory หรือมวลที่หายจริงจากข้อมูล LIGO (ข้อมูลภายนอก ต้องให้ผู้เขียนอนุมัติ)
commit: fa48abbaf (code) + this commit (records)

## 2026-11-22 — One mass disappears completely: does space keep the record?
ทำ: `uet_evaporation_record.py` (หลุมดำก้อนเดียวระเหยจนหมดใน space ที่มีแต่ Λ) + physics test 31 ตัว (อายุสูตรปิด, ∫M dt สองทาง, ระยะโฟตอนใน de Sitter, memory ของการแผ่แบบสมมาตรเป็นศูนย์, beam limit ลำดับ 1)
ผล: space กลับเป็นเหมือนเดิมทุกประการ (แผ่ออกเท่ากันทุกทิศ memory = 0); บันทึกคือ (1) รังสี ซึ่งออกพ้นขอบฟ้าของหลุมดำหลัง ln2/H = 12.1 Gyr และไม่กลับมา (2) นาฬิกาที่เคยอยู่ใกล้ช้ากว่าถาวร (G/rc²)∫M dt ซึ่งต้องมีสสาร
ระดับ: C_L3_EVAPORATION_RECORD → L1_CONSISTENT (ไม่ใช่ผลเฉพาะของ UET); สนับสนุนการแยก space กับบันทึกของผู้เขียน; T_H กับ T_dS เป็นของผู้สังเกตต่างกัน (ระบุไว้)
ถัดไป: เทียบจักรวาลจริง: รังสีถูกสสารอื่นดูดไว้ และเหตุการณ์ที่ไม่สมมาตร (การรวมหลุมดำ) ทิ้ง memory ไว้ในเรขาคณิตได้
commit: a1bd29576 (code) + this commit (records)

## 2026-11-22 — Falling together: frying and mixing (model B)
ทำ: `uet_falling_together.py` (ผัด = dynamical friction, คลุก = หลุมดำรวมกัน) + physics test 41 ตัว (สูตรปิด Maxwellian, limit, ODE วงโคจร, งานเท่ากับพลังงานที่เสีย, ISCO, area theorem ผ่านฟังก์ชัน entropy)
ผล: ผัด: หลุมดำ 1e6 M_sun จม 1 kpc → 10 pc ใน 5.9 Gyr และให้ entropy แก่ทะเลดาว 2(M/m) ln(r_i/r_f) = 9.2e6 k (ทะเลดาวคือตัวหาร); คลุก: เสียมวล 1.4–29% เป็นคลื่นความโน้มถ่วง และสร้าง entropy ราว 1.7e89 k มากกว่าผัด ~82 ระดับขนาด
ระดับ: C_L3_FALLING_TOGETHER → L1_CONSISTENT (Chandrasekhar + area theorem ไม่ใช่ผลเฉพาะของ UET); มวลลดจริงเมื่อคลุก วัดได้จากข้างนอกในกรอบ GR
ถัดไป: เทียบมวลที่หายจริงของหลุมดำที่ LIGO วัดได้ (ข้อมูลภายนอก ต้องเป็น Test Card) หรือหาว่าแรงลาก portal เปลี่ยนการผัดได้แค่ไหน
commit: 6c86b6b07 (code) + this commit (records)

## 2026-11-22 — Is a lone body in space-only really alone? (model A)
ทำ: `uet_lone_body_horizon.py` (ของชิ้นเดียวใน space ที่มีแต่ Λ เย็นลงสู่อุณหภูมิขอบฟ้า) + physics test 46 ตัว (สูตรปิดเทียบปริพันธ์และ ODE, limit ลำดับ 4, กฎข้อ 2, อัตราผ่อนคลาย, identity ความยาวคลื่น)
ผล: ไม่ได้อยู่คนเดียว ขอบฟ้า 2.2e-30 K รับ entropy ไปเกือบทั้งหมด (หิน 1 m: ตัวเองเสีย 3.4e30 k ขอบฟ้าได้ 9.8e61 k) ไม่ถึง 0 K เข้าสมดุลได้แค่เข้าใกล้; แต่ความยาวคลื่นของขอบฟ้า = 4π² เท่ารัศมีขอบฟ้าพอดี วัตถุจึงแลกความร้อนกับมันแทบไม่ได้ (≥ 1e94 ปี)
ระดับ: C_L3_LONE_BODY_HORIZON → L1_CONSISTENT (Stefan + Gibbons–Hawking ไม่ใช่ผลเฉพาะของ UET); space แบบที่ 1 หาร entropy ได้ในหลักการ แต่ช้าไม่สิ้นสุด
ถัดไป: แบบจำลอง B — หลายก้อนตกร่วมกัน (dynamical friction = ผัด, มวลที่หายตอนรวมตัว = คลุก)
commit: a0b1cdfd0 (code) + this commit (records)

## 2026-11-21 — Of what we see, how much still exists, in an expanding universe?
ทำ: `uet_seen_but_gone_cosmic.py` (กรวยแสงอดีตของ ΛCDM + อายุ τ + การเกิดคงที่ตั้งแต่ t = 0) + physics test 27 ตัว (ระยะ comoving สองทาง, limit สู่ S2 ลำดับ 1.00, τ ≥ อายุเอกภพ, Monte Carlo)
ผล: ทั้งกรวยแสง τ = 10 Gyr ยังอยู่ 10.7% (อวกาศนิ่งให้ 0.24%, ต่างกัน 44 เท่า); τ = 1 Gyr ยังอยู่ 7.9e-6; τ ≥ 13.8 Gyr ยังอยู่ครบ เพราะยังไม่มีใครตายเลยตั้งแต่ต้นเอกภพ
ระดับ: C_L3_SEEN_BUT_GONE_COSMIC → L1_CONSISTENT (look-back time ไม่ใช่ผลเฉพาะของ UET); อัตราเกิดคงที่เป็นการเลือกของ AI
ถัดไป: ใช้อัตราการเกิดดาวที่วัดจริง (peak ที่ z ~ 2) แทนอัตราคงที่ — ต้องใช้ข้อมูลภายนอก จึงเป็น Test Card
commit: 0d9bf5860 (code) + this commit (records)

## 2026-11-21 — Of what we see, how much still exists?
ทำ: `uet_seen_but_gone.py` (เวลาแสงเดินทาง + อายุจำกัด τ = F/P + การสำรวจจำกัดความสว่าง) + physics test 30 ตัว (สูตรปิด, limit, การต่อของสองช่วง, Monte Carlo ในกาลอวกาศ)
ผล: สัดส่วนที่ยังอยู่ = 1 − Dλ/(D+1) เมื่อ λ = d/(cτ) ≤ 1 และ λ^(−D)/(D+1) เมื่อเกิน; λ ~ P^(3/2): ชนิดที่เผาเร็ว 100 เท่า λ มากขึ้น 1000 เท่า (ตัวอย่าง: 99.25% ยังอยู่ เทียบ 0.025%)
ระดับ: C_L3_SEEN_BUT_GONE → L1_CONSISTENT (look-back / duty cycle ไม่ใช่ผลเฉพาะของ UET); แสงยืนยันว่าตอนแสงออกมายังอยู่ ไม่ใช่ตอนนี้
ถัดไป: ใส่การขยายตัวของเอกภพ (redshift, ระยะบนกรวยแสง) แทนอวกาศนิ่ง
commit: d6004cb7c (code) + this commit (records)

## 2026-11-21 — Does what we see show the persistence ranking?
ทำ: `uet_observed_selection.py` (การสำรวจที่จำกัดด้วยความสว่าง ใน 1–3 มิติ + 1/V_max) + physics test 30 ตัว (ปริมาตรเชิงตัวเลขเทียบสูตรปิด, limit, เลขชี้กำลัง D/2−1, Monte Carlo seeded)
ผล: ใน 3 มิติ N ~ bF P^(1/2): ชนิดที่เผาเร็วกว่า 100 เท่า มีน้อยกว่า 100 เท่าในอวกาศ แต่เห็นมากกว่า 10 เท่า (MC 19874 vs 1962); ในจาน 2 มิติ ผลสองอย่างหักล้างกัน; 1/V_max คืนค่าจริงได้ (0.987, 0.0100)
ระดับ: C_L3_OBSERVED_SELECTION → L1_CONSISTENT (Malmquist bias ไม่ใช่ผลเฉพาะของ UET); T002 ไม่กระทบ (ระยะเดียว), T008 ไม่กระทบ (ตรวจแล้ว: Hu, Wu & Wu 2007 ถ่วงด้วย 1/(V_max − V_min))
ถัดไป: ใส่เงื่อนไขการแก้ปริมาตรในทุก Test Card ชั้น 3 ที่นับวัตถุหลายระยะ
commit: b561eba20 (code) + this commit (records)

## 2026-11-21 — What is the last divider of an expanding universe?
ทำ: `uet_cosmic_divider.py` (ΛCDM แบบแบน + อุณหพลศาสตร์ขอบฟ้า de Sitter) + physics test 31 ตัว (อินทิกรัล Friedmann เทียบสูตรปิด, limit ยุคสสาร/ยุค Λ, มวลสูงสุดที่ระเหยสองทาง, complex step ของ S_dS)
ผล: ผู้หารคนสุดท้ายคือขอบฟ้า 2.2e-30 K (ไม่ใช่ศูนย์ ประสิทธิภาพ 100% เป็นไปไม่ได้) จุได้จำกัด 3.3e122 k; CMB เย็นกว่าหลุมดำมวลดวงอาทิตย์ที่ 3.2e11 ปี, Sgr A* ที่ 5.9e11 ปี, ต่ำกว่าขอบฟ้าที่ 1.2e12 ปี; หลุมดำเบากว่า 5.6e52 kg ระเหยหมดในที่สุด
ระดับ: C_L3_COSMIC_DIVIDER → L1_CONSISTENT (ΛCDM + Gibbons–Hawking ไม่ใช่ผลเฉพาะของ UET)
ถัดไป: รวมลำดับผู้หาร D1–D6 เป็นภาพเดียว และหาจุดที่ UET อาจทำนายต่างจากฟิสิกส์เดิม
commit: 6f4a452da (code) + this commit (records)

## 2026-11-21 — How does a black hole behave as the divider?
ทำ: `uet_black_hole_divider.py` (อุณหพลศาสตร์หลุมดำ Schwarzschild) + physics test 37 ตัว (complex-step ของ dS/dE และ C, ODE การระเหยเทียบสูตรปิด, กฎข้อสองแบบขยาย, มวล crossover สองทาง)
ผล: หลุมดำยิ่งรับยิ่งเย็น (C < 0) จึงเป็นผู้หารที่ดีขึ้นเมื่อมวลไหลเข้า; Sgr A* มี entropy 1.8e90 k; หลุมดำหนักกว่า 4.5e22 kg เย็นกว่า CMB และโตขึ้น; อายุการระเหย = F0/(3P0) หนึ่งในสามของ F0/P0
ระดับ: C_L3_BLACK_HOLE_DIVIDER → L1_CONSISTENT (อุณหพลศาสตร์หลุมดำ ไม่ใช่ผลเฉพาะของ UET)
ถัดไป: การขยายตัวของจักรวาลเป็นผู้หารคนสุดท้าย (ขอบฟ้า de Sitter) และหลุมดำหมุน
commit: c979fa040 (code) + this commit (records)

## 2026-11-21 — What does dividing entropy mean for systems held together by gravity?
ทำ: `uet_gravitating_divider.py` (heat capacity ติดลบจาก virial, contact เชิงเส้นและแผ่รังสี, สองวัตถุ C1 < 0 กับ C2 > 0) + physics test 46 ตัว (ODE vs closed form, เวลา runaway, พลังงาน/entropy, อัตราช่องว่างสองทาง)
ผล: ระบบแรงโน้มถ่วงเสียพลังงานแล้วร้อนขึ้น วิ่งหนีผู้หาร (ไม่หมดลงอย่าง D1); สมดุลได้ก็ต่อเมื่อ C2 < |C1| (Lynden-Bell & Wood) ผู้หารไม่จำกัดอย่างอวกาศจึงไม่ให้หยุดเลย; t_KH ดวงอาทิตย์ 31.4 Myr
ระดับ: C_L3_GRAVITATING_DIVIDER → L1_CONSISTENT; จำกัดขอบเขต C_L3_ENTROPY_DIVIDER ให้ใช้กับ C > 0 เท่านั้น
ถัดไป: หลุมดำเป็นผู้หาร (entropy ∝ พื้นที่, heat capacity ติดลบเช่นกัน) และการขยายตัวของจักรวาล
commit: 962284a6d (code) + this commit (records)

## 2026-11-21 — With radiative contacts, is sharing along a chain still zero-sum?
ทำ: `uet_entropy_chain_radiative.py` (contact แบบ J = G(T_h^n − T_c^n)/n, n = 4 คือการแผ่รังสี) + physics test 54 ตัว (กฎ contact, n = 1 ตรงกับ D2, อนุพันธ์สองทาง, เครื่องหมายของ c − 1, Carnot limit)
ผล: zero-sum เฉพาะ n = 1; n > 1 (รังสี) งานที่ทอดหน้าเอาไป 1 หน่วยทำให้ทอดหลังเสียมากกว่า 1 (c > 1), n < 1 กลับกัน; ผลเล็กเว้นแต่ contact ทำงานใกล้ขีดจำกัด (c = 1.015 ในตัวอย่างดวงอาทิตย์–ดาวเคราะห์–อวกาศ)
ระดับ: C_L3_ENTROPY_CHAIN_RADIATIVE → L1_CONSISTENT (endoreversible + radiative contact ไม่ใช่ผลเฉพาะของ UET)
ถัดไป: การเจือจางของแสงอาทิตย์ (เรขาคณิตท้องฟ้า) และผู้หารที่ร้อนขึ้นเอง
commit: 93022e6d9 (code) + this commit (records)

## 2026-11-21 — Does dividing entropy along a chain create resource, and how is it shared?
ทำ: `uet_entropy_chain.py` (engine N ทอดต่ออนุกรม เชื่อมด้วยการนำความร้อนเชิงเส้น) + physics test 44 ตัว (สูตรปิด N = 1–4, Carnot limit, สมดุล entropy ราย contact, ทางที่สองจากอุณหภูมิ, การแบ่งแบบ zero-sum)
ผล: กำลังรวมสูงสุด = K_chain(√T0 − √T_N)² โดย K_chain คือทุก contact ต่ออนุกรม → ห่วงโซ่ไม่สร้างทรัพยากร ทอดที่เพิ่มทำให้ลด (contact เท่ากัน: 1/N); ที่ entropy flux เดียวกัน ส่วนแบ่งระหว่างทอดเป็น zero-sum
ระดับ: C_L3_ENTROPY_CHAIN → L1_CONSISTENT (engine อนุกรมแบบ endoreversible ไม่ใช่ผลเฉพาะของ UET)
ถัดไป: contact แบบแผ่รังสี (T⁴) ซึ่งอาจทำลาย zero-sum และผู้หารที่ร้อนขึ้นเอง
commit: 4be44658d (code) + this commit (records)

## 2026-11-21 — How does the environment that takes a system's entropy set its resource and persistence?
ทำ: `uet_entropy_divider.py` (exergy ของคลังความร้อน + engine แบบ endoreversible ที่ไหลคงที่) + physics test 43 ตัว (closed form, limit "อยู่คนเดียว", สมดุลพลังงาน/entropy, หา max ด้วยตัวเลขเทียบสูตร)
ผล: ทรัพยากรที่ใช้ได้ = C[(T0−T_c) − T_c ln(T0/T_c)] เป็นศูนย์เมื่อผู้หารร้อนเท่าคลัง; ระบบที่ต้องใช้งาน W_m รอดได้เฉพาะ T_c ≤ T_c* = (√T_h − √(W_m/K))², K = K_hK_c/(K_h+K_c) (ทางตัวเลขจับสูตร Curzon–Ahlborn ที่ใช้ผิดได้)
ระดับ: C_L3_ENTROPY_DIVIDER → L1_CONSISTENT (exergy + Novikov ไม่ใช่ผลเฉพาะของ UET)
ถัดไป: ผู้หารที่ร้อนขึ้นเอง และผู้หารต่อกันเป็นทอด (ดวงอาทิตย์ → โลก → อวกาศ)
commit: fbb12029e (code) + this commit (records)

## 2026-11-21 — Which part of "becoming present with what is seen" can resources buy?
ทำ: `uet_two_delays.py` แยกสองเวลาหน่วง (บันทึก vs การแก่ของผู้เดินทาง) + physics test 41 ตัว (worldline ทั่วไป vs closed form, Newtonian limit, metric identity, rocket equation vs four-momentum)
ผล: อายุบันทึกเมื่อไปถึง > 2d/c เสมอไม่ว่าจ่ายเท่าไร; การแก่ลดได้ด้วยการแปลงมวลนิ่ง m0/m1 ≥ e^{2η}; 1000 ปีแสงแก่ 10 ปี: γ = 100, มวล 4.0×10⁴ เท่า, บันทึกเก่า 2000 ปี
ระดับ: C_OBS_TWO_DELAYS → L1_CONSISTENT (สัมพัทธภาพพิเศษ ไม่ใช่ผลเฉพาะของ UET)
ถัดไป: เพิ่มแรงโน้มถ่วง/การขยายตัวของจักรวาล (event horizon: ของที่เห็นแต่ไปไม่ถึงตลอดกาล)
commit: eb302b96f (code) + this commit (records)

## 2026-11-16 — Do migrated checkouts preserve byte and payload-tree identity?
ทำ: กติกา LF สำหรับโค้ด/records พร้อมเก็บ input/ref bytes; ซ่อม Calorine ให้ payload และ sibling scan ใช้ physical tree เดียวกัน
ผล: 83/83 กรณีที่ล้มเพิ่มบน Desktop ผ่าน; 132 focused software tests ผ่าน; physics 193 ผ่าน / 1 skipped
ระดับ: ไม่เปลี่ยน claim; software/identity checks ไม่ใช่ physical validation และเก็บ STALE เดิม
ถัดไป: ตรวจรวม revision ที่ซ่อมแล้ว และแยก legacy source-version blockers จากข้อผิดจริงต่อ
commit: this commit

## 2026-11-08 — What is the parent action, and what known theory is it?
ทำ: เขียน Theory Card v1 (THEORY_CARD.md + theory_card.json) จากโค้ดเดิม พร้อม map ไปเป็นตัวแปร canonical
ผล: เป็น DEF-class scalar-tensor (ξ_c ψ² R) + O(2) portal; ε ซ้ำซ้อน; ε→0⁺ คือ strong coupling (λ_ψ→∞) โดย ξ_c และ m_ψ ไม่เปลี่ยน, ε=0 เป็นจุดเสื่อม ไม่ใช่ GR limit; sympy ยืนยัน map ได้ residual 0 (scratch, จะเข้า test ใน W4)
ระดับ: UET-PARENT-* → L0_SPECULATIVE (การ์ด DRAFT รออนุมัติ)
ถัดไป: W4 sympy derivation check ของ EOM สามชุด + test ของ canonical map
commit: (this commit)

## 2026-11-08 — Do the implemented equations follow from the action?
ทำ: sympy Euler–Lagrange ของ action ในการ์ด เทียบกับ residual ในโค้ด (scalar/matter บน metric ไม่เป็นเนื้อเดียวกันที่มีพจน์ off-diagonal; metric equation ผ่าน Bianchi I) พร้อม negative control 3 แบบ
ผล: 28/28 ผ่านที่ tolerance 1e-10 (20 จุดต่อสมการ); negative control จับ ξ ผิดเครื่องหมาย, k ผิด และ portal หายได้ทั้งหมด; พจน์ off-diagonal ของ metric equation ยังไม่ได้ตรวจ
ระดับ: C_PARENT_EOM_DERIVED, C_EPSILON_REDUNDANT → L1_CONSISTENT
ถัดไป: W5 map ξ_c, m_ψ ไปยัง DEF β₀ และ scalarization ของดาวนิวตรอน
commit: 689b56cef (tests) + this commit (records)

## 2026-11-08 — What does the parent action predict for neutron stars?
ทำ: map Jordan→Einstein frame ไปยังพารามิเตอร์ DEF (`uet_scalar_tensor_mapping.py`) + physics test 8 ตัว (Brans–Dicke limit, frame equivalence พร้อม negative control, เทียบ sympy) + รวบรวมแหล่งอ้างอิง binary pulsar
ผล: β₀ = −2ξ_c, α₀ = 0, γ−1 = 0 ที่ ψ₀ = 0; m*² = m_ψ² − 2ξ_cΛ − 4κξ_cερ*; scalarization ต้องการ ξ_c ≳ 2 (m_ψ เบา); ZFKSW22 ตัด scalarization ทิ้งที่ β₀ ∈ [−4.8, −4.0] (|α_A| ≲ 6×10⁻³)
ระดับ: C_UET_DEF_MAPPING → L1_CONSISTENT (ภายใต้สมมติฐานว่า matter ต่อแบบ minimal กับ Jordan metric)
ถัดไป: W6 ร่าง Test Card T001 (CONSTRAINT) + data manifest แล้วรอผู้เขียนอนุมัติ ต้องตัดสินใจเรื่อง mass domain และว่า ξ_c ถูกกำหนดล่วงหน้าหรือไม่
commit: 48ba3f9d4 (module+tests) + this commit

## 2026-11-09 — What exactly will binary pulsars test? (T001 draft)
ทำ: ลงทะเบียนข้อมูล ZFKSW22 (ขอบเขต DEF + P_b และมวลของ 7 ระบบ, sha256 ใน data manifest), เขียนสคริปต์วิธีคำนวณ, ร่าง Test Card T001 (CONSTRAINT) และ claim ระดับ L0; ยังไม่ได้รันการเทียบ
ผล: ยังไม่มีผล (รออนุมัติ) — เกณฑ์ล็อกไว้ว่าช่วง ξ_c ที่ถูกตัด = [−β₀max/2, −β₀min/2] และ domain ของ scalar เบา m_ψc² ≤ ħc/(10 a_max); ผู้เขียนกำหนดให้ ξ_c เป็น free ดังนั้น T001 ทำให้ทฤษฎีตกไม่ได้ ทำได้แค่จำกัดพารามิเตอร์
ระดับ: C_T001_BINARY_PULSAR_XI_C → L0_SPECULATIVE (การ์ด DRAFT)
ถัดไป: ผู้เขียนตรวจตัวเลขเทียบกับฉบับตีพิมพ์ แล้วอนุมัติ T001 จากนั้นรันสคริปต์ใน commit แยก
commit: this commit

## 2026-11-09 — Does binary-pulsar timing allow the parent action? (T001 run)
ทำ: รันวิธีของ T001 หลังผู้เขียนอนุมัติการ์ด (70e5b9d35) กับข้อมูล ZFKSW22 ที่ล็อก hash ไว้
ผล: PASS แบบ CONSTRAINT — ξ_c ∈ [2.0, 2.4] ถูกตัดทิ้งเมื่อ m_ψ ≤ 2.5×10⁻¹⁸ eV (a_max = 7.8×10⁹ m, J2222−0137); ξ_c > 2.4 และ scalar ที่หนักกว่านี้ไม่ถูกจำกัดโดย T001; ใช้ค่าจาก arXiv v2 ยังไม่ได้เทียบกับฉบับวารสาร
ระดับ: C_T001_BINARY_PULSAR_XI_C → L2_CONFRONTED (ผู้เขียนอนุมัติ 2026-11-09)
ถัดไป: หา observable ที่ UET ต่างจาก DEF (ส่วน "differences" ใน Theory Card ยังว่าง) หรือหาสิ่งที่กำหนด ξ_c ได้จาก lane อื่น
commit: this commit

## 2026-11-09 — Does selection follow from free-energy exhaustion alone? (layer 3)
ทำ: เขียน `03_lanes/persistence/uet_persistence_selection.py` ระบบหายไปเมื่อพลังงานอิสระหมด (τ = F/P) ไม่มี payoff ที่ตั้งด้วยมือ + physics test 12 ตัว
ผล: Little's law N* = bτ (ลู่เข้าอันดับ 1), replicator dynamics เป็น identity, ผู้ชนะคือ R* = P/(aF) ต่ำสุด, บิตต่อชีวิต F/(kT ln2) ไม่ขึ้นกับ P; negative control: ไม่มีการหมดทรัพยากร = ไม่มี steady state
ระดับ: C_L3_SELECTION_FORMAL → L1_CONSISTENT
ถัดไป: Test Card เทียบกับประชากรดาวฤกษ์ (สัดส่วนต่อช่วงวิวัฒนาการ ∝ อายุช่วงนั้น)
commit: cbebc3fad (model+tests) + this commit

## 2026-11-09 — Does N = b·F/P match real star counts? (T002 run)
ทำ: รันวิธีของ T002 หลังผู้เขียนอนุมัติการ์ด (50c483c4d) กับข้อมูล AYALA14_GC_R_PARAMETER ที่ล็อก hash ไว้
ผล: R_pred = 1.467 ± 0.023 (Y_HII) เทียบกับ R_obs = 1.39 ± 0.03, z = 2.05 → INCONCLUSIVE ตามเกณฑ์ที่ล็อกไว้ (ใช้ SBBN แทนได้ z = 1.25 แต่ไม่ใช้ตัดสิน) ไม่ได้รวมความคลาดเคลื่อนของแบบจำลองดาว
ระดับ: C_T002_STELLAR_PHASE_ABUNDANCE → L2_CONFRONTED (INCONCLUSIVE; ผู้เขียนอนุมัติ)
ถัดไป: หาค่าความคลาดเคลื่อนของแบบจำลองดาวที่ตีพิมพ์แล้ว หรือหาประชากรอื่นที่เป็นอิสระ ก่อนสรุปเรื่องช่องเผาพลังงานที่ซ่อนอยู่
commit: this commit

## 2026-11-10 — Do the equations say what the author means? (A1 fidelity matrix)
ทำ: จับคู่ตรรกะ 10 ข้อใน AUTHOR_PROPOSITION กับสมการและโค้ด ให้คำตัดสินข้อละหนึ่งค่า (docs/core/FIDELITY_MATRIX.md)
ผล: MATCH 1, PARTIAL 4, ASSUMED 2, MISSING 1, CONTRADICTS 1 (ข้อ 3: vacuum สถิตเป็นคำตอบเมื่อ Λ_eff = 0; test_fidelity_static_vacuum.py 40 ผ่าน) เจอ residual ที่เป็น 0 โดยนิยาม 2 จุด (KMS noise, exchange ledger)
ระดับ: ไม่เปลี่ยน claim ใด (เป็นงานตรวจ ไม่ใช่ข้ออ้างใหม่)
ถัดไป: ผู้เขียนเลือกความหมายของข้อ 3; ต่อด้วย A2+B1 (off-diagonal, reduction, stability, ψ₀ ในสสาร)
commit: this commit

## 2026-11-10 — Is layer 1 complete, and can it break from inside? (A2 + B1)
ทำ: derive metric equation ส่วน off-diagonal (13 test), derive การแลกเปลี่ยนสสาร ⇄ φ (10 test), โจมตี vacuum/ghost/ขอบล่าง (32 test), mutation test 8 ตัว
ผล: Q = ½εh|χ|²∇φ ผ่าน portal เท่านั้น; vacuum เลื่อนไปที่ ψ₀ ≈ g_c X_c/(2m_ψ²) ≠ 0 ได้เมื่อ χ condense หรือเมื่อ λ_χ เล็ก ทำให้ γ ≠ 1; จับ mutant จริงได้ 7/7; ผู้เขียนเลือกความหมายข้อ 3 = Λ_eff > 0
ระดับ: C_PARENT_EOM_DERIVED ครอบคลุม off-diagonal แล้ว (L1); claim ใหม่ C_EXCHANGE_DERIVED, C_VACUUM_SHIFT_ROUTE (L1)
ถัดไป: ผู้เขียนตอบว่า χ คือสสารธรรมดาหรือไม่; A3 สมการชั้น 2
commit: this commit + records commit

## 2026-11-10 — If χ is ordinary matter, what force does the portal make? (B1b)
ทำ: ผู้เขียนตัดสินว่า χ = สสารธรรมดา จึง derive แรงที่ portal สร้างระหว่างมวล (5 physics test: NR limit, sphere ODE ลู่เข้าอันดับ 2, อัตราส่วนต่อแรงโน้มถ่วง)
ผล: Yukawa α = g_c²/(2κm_χ⁴), λ = 1/m_ψ ไม่ขึ้นกับชนิดสาร; α = 1 ต้องการแค่ g_c ≈ 5×10⁻¹⁰ eV; ทาง χ condense ถูกตัด; T001 ใช้ได้เมื่อ portal α ≪ 1 เท่านั้น
ระดับ: claim ใหม่ C_PORTAL_FIFTH_FORCE (L1)
ถัดไป: ร่าง Test Card T005 (inverse-square law, LLR, ดาวเคราะห์) ให้ผู้เขียนอนุมัติก่อนรัน
commit: this commit + records commit

## 2026-11-10 — How strongly do fifth-force data limit the portal? (T005 draft)
ทำ: ร่าง Test Card T005 (CONSTRAINT) พร้อมข้อมูลสองจุดที่ล็อก hash แล้ว (Lee et al. 2020: |α| = 1 ถูกตัดที่ λ ≥ 38.6 μm; Merkowitz 2010 LLR: α < 5.9×10⁻¹¹ ที่ λ = a/2) และสคริปต์แปลงเป็น g_c_max
ผล: ยังไม่รัน; เปิดเผยแล้วว่าผลประมาณรู้ล่วงหน้า (g_c ≲ 5×10⁻¹⁰ eV ระยะสั้น, ≲ 4×10⁻¹⁵ eV ที่ระยะดวงจันทร์)
ระดับ: claim C_T005_PORTAL_G_C ที่ L0 (DRAFT)
ถัดไป: ผู้เขียนอนุมัติ หรือกำหนด g_min เพื่อให้ T005 ฆ่าทฤษฎีได้จริง; ตรวจตัวเลขกับฉบับวารสาร
commit: this commit

## 2026-11-10 — T005 run: portal coupling versus fifth-force data
ทำ: รันวิธีของ T005 หลังผู้เขียนอนุมัติการ์ด (2b4985485) กับข้อมูล T005_YUKAWA_BOUNDS ที่ล็อก hash ไว้
ผล: PASS แบบ CONSTRAINT: g_c < 5.1×10⁻¹⁰ eV (m_ψ ≤ 5.1×10⁻³ eV), g_c < 3.9×10⁻¹⁵ eV (m_ψ ≈ 1.0×10⁻¹⁵ eV); ช่องแลกเปลี่ยนของข้อ 2 แรงได้เฉพาะเมื่อ ψ หนัก
ระดับ: C_T005_PORTAL_G_C → L2_CONFRONTED (CONSTRAINT; ผู้เขียนอนุมัติ)
ถัดไป: A3 สมการชั้น 2; ตรวจตัวเลข T001/T002/T005 กับฉบับวารสาร
commit: this commit

## 2026-11-10 — Does an open system emerge from a closed one? (A3 layer 2)
ทำ: mode + สิ่งแวดล้อม 150–600 oscillator เป็นระบบปิดทั้งก้อน (Caldeira–Leggett) แล้วดูเฉพาะ mode (8 physics test)
ผล: แรงเสียดทาน ลู่เข้าอันดับ 1; พลังงานที่เสีย/∫P dt = 1.0002; noise+KMS เกิดเอง ⟨v²⟩/T = 0.97; ความร้อนไหลร้อน→เย็น; F ลดแบบ exponential (P ∝ F) ซึ่งขัดกับ P คงที่ของชั้น 3
ระดับ: claim ใหม่ C_LAYER2_OPEN_FROM_CLOSED (L1)
ถัดไป: A4 แก้ τ = F/P ให้ครอบคลุมทั้งแบบคุมอัตราเผาและแบบ passive; ระบุว่าสิ่งแวดล้อมคือสนามไหนใน parent action
commit: this commit + records commit

## 2026-11-10 — Does selection survive the real burn law, and is there a Nash equilibrium? (A4)
ทำ: แทน τ = F/P ด้วย τ = ∫dF/P(F) จากชั้น 2; จำลองการแข่งขันด้วยอายุคงที่จริงข้ามกฎการเผา 3 แบบ; ทรัพยากรสองชนิด + ผู้บุกรุก 4 แบบ (13 physics test)
ผล: R* ต่ำสุดยังชนะ (R = 0.2674 เทียบ 0.2670) แต่กฎ F₀/P₀ เดิมทำนายผู้ชนะผิดเมื่อมีระบบ passive; สองทรัพยากรให้ดุลยภาพผสม R* = (0.4375, 0.3125) ที่เป็น Nash (4/4); บิต ∝ F·P^(−1/4) สำหรับวัตถุดำ
ระดับ: claim ใหม่ C_L3_BURN_LAW_SELECTION (L1)
ถัดไป: B4 หาข้อทำนายที่ต่างจากฟิสิกส์มาตรฐาน; B5 red-team
commit: this commit + records commit

## 2026-11-10 — Does UET predict anything standard physics does not? (B4)
ทำ: เทียบทุกชั้นกับทฤษฎีที่มีอยู่ (ชั้น 3 = chemostat consumer–resource ของ Tilman ตรงตัว, sympy) แล้ว derive ผลที่เกิดเฉพาะเมื่อรวมชั้น 1+2 (6 physics test)
ผล: แต่ละชั้นลดรูปเป็นทฤษฎีมาตรฐาน; ผลข้ามชั้นเดียวที่หาได้คือ portal drag F = Γvq²/(12πR) เทียบกับ frame พิเศษ แต่มีพารามิเตอร์อิสระ 3 ตัว จึงยังไม่มีการทำนายเชิงตัวเลขที่ต่าง
ระดับ: claim ใหม่ C_B4_DISTINCTNESS_AUDIT (L1)
ถัดไป: ผู้เขียนผูกค่าต่ำสุดของ g_c หรือ Γ จากตรรกะ หรือระบุระบบ autocatalytic; B5 red-team
commit: this commit + records commit

## 2026-11-10 — How strongly does energy use write onto space? (R1 + T006 draft)
ทำ: คำนวณสองช่องที่ฟิสิกส์มาตรฐานมีอยู่แล้ว: แรงโน้มถ่วง (มวลที่เผาไปทำให้ GM ลดและวงโคจรขยาย) และ entropy ของรังสี (4L/3T); 5 physics test (Planck → s/u = 4/3T, วงโคจรขยายแบบ 1/GM); ร่าง Test Card T006 เทียบกับการวัด d(GM☉)/dt จาก MESSENGER
ผล: ดวงอาทิตย์เขียนบิตผ่านรังสีราว 9×10⁴⁵ บิต/วินาทีที่ผิว; T006 ยังไม่รัน เปิดเผยแล้วว่าประมาณการด้วยมือได้ z ราว 1.5
ระดับ: claim C_T006_ENERGY_USE_GRAVITY_TRACE ที่ L0 (DRAFT)
ถัดไป: ผู้เขียนอนุมัติ T006; ทำ R2
commit: this commit

## 2026-11-10 — Is there a non-living physical system that layer 3 governs? (R2)
ทำ: เทียบสมการอัตราของเลเซอร์หลาย mode กับชั้น 3 (sympy) และจำลองแบบโฟตอนรั่วออกแบบ exponential (3 physics test)
ผล: ตรงทุกเทอม (a = B, τ = อายุโฟตอน, F = 1, R = inversion); R* = threshold inversion; inversion ก้อนเดียว → mode threshold ต่ำสุดชนะและ gain clamping; สองบริเวณ → สอง mode อยู่ร่วมกัน
ระดับ: claim ใหม่ C_R2_LASER_LAYER3 (L1)
ถัดไป: ผู้เขียนอนุมัติ T006; B5 red-team
commit: this commit + records commit

## 2026-11-10 — T006 run: the Sun's energy use in its gravity
ทำ: รันวิธีของ T006 หลังผู้เขียนอนุมัติการ์ด (72d072c86) กับข้อมูล T006_SOLAR_MASS_LOSS ที่ล็อก hash ไว้
ผล: คำนวณ −8.76×10⁻¹⁴/ปี เทียบวัด −6.13×10⁻¹⁴/ปี, z = 1.48 → PASS; "ไม่ทิ้งร่องรอยทางแรงโน้มถ่วง" ถูกปฏิเสธที่ 4.2σ
ระดับ: C_T006_ENERGY_USE_GRAVITY_TRACE → L2_CONFRONTED (PASS; ผู้เขียนอนุมัติ)
ถัดไป: B5 red-team; ตรวจตัวเลข T001/T002/T005/T006 กับฉบับวารสาร
commit: this commit

## 2026-11-10 — Do the registered numbers match the published papers? (journal cross-check)
ทำ: เทียบตัวเลขภายนอกทุกตัวของ T001, T002, T005, T006 กับฉบับวารสาร/ฉบับ arXiv สุดท้ายก่อนตีพิมพ์ และตรวจการอ้างอิงงานคลาสสิก (docs/core/01_contracts/JOURNAL_CROSSCHECK_2026-11-10.md)
ผล: ไม่พบตัวเลขผิดแม้แต่ตัวเดียว ผลของ Test Card ทั้งสี่ไม่เปลี่ยน; ข้อจำกัด: CQG/PRL ฉบับเต็มติด paywall (ใช้ arXiv ฉบับก่อนตีพิมพ์), ค่าลมสุริยะเป็นค่าจากบทความทบทวนช่วง solar minimum, Statz–deMars ยังไม่ได้ตรวจ
ระดับ: ไม่เปลี่ยน claim ใด
ถัดไป: หาค่าลมสุริยะช่วง 2011–2015 ที่ตีพิมพ์แล้ว; B5 red-team; owner ตัดสินเรื่อง push
commit: this commit

## 2026-11-10 — What is the trace that energy use leaves? (R3)
ทำ: ผู้เขียนอธิบายว่าร่องรอยอาจเป็นแค่ตัวเลข/ความต่างศักย์; คำนวณแม่นตรงในระบบปิดของ A3 ว่า Σ = I(S:R) + D(R‖eq) (Esposito et al. 2010) (5 physics test)
ผล: เอกลักษณ์ถูกต้องถึง 10⁻¹⁰; ระยะยาว D (ความต่างศักย์ในสิ่งแวดล้อม) > 90% ของ Σ; สสารที่เย็นกว่าให้ Q < 0 แต่ I > 0 จึงต้องใช้ บิต = Σ/ln2 แทน Q/(kT ln2); ลู่เข้าสูตร x − 1 − ln x แบบอันดับ 1
ระดับ: claim ใหม่ C_R3_TRACE_RECORD_PLUS_POTENTIAL (L1); ข้อ 8 และ 9 → MATCH
ถัดไป: B5 red-team; owner ตัดสินเรื่อง push/merge
commit: this commit + records commit

## 2026-11-10 — Are the borrowed principles used correctly, and do they compose? (synthesis audit)
ทำ: ตรวจหลักการ 9 ข้อที่ UET ยืมมา เทียบเงื่อนไขของต้นฉบับกับวิธีที่ UET ใช้ และตรวจการต่อกัน 4 คู่ (docs/core/SYNTHESIS_AUDIT.md)
ผล: ใช้ถูก 4, ต้องแก้ 2 (กฎข้อ 2 ของข้อ 1; สูตร Landauer กลับด้าน), จำกัดขอบเขต 3 (τ = F/P, R*, Nash); ขัดกันหนึ่งคู่: ระบบที่มีแรงโน้มถ่วงสร้างโครงสร้างเพิ่มในระบบปิด (Lynden-Bell & Wood 1968)
ระดับ: ไม่เปลี่ยน claim (เป็นงานตรวจตรรกะ)
ถัดไป: ทาง ก — Test Card ต่อสาขา (เลเซอร์, เคมี, chemostat, ดาวแคระขาว) ให้ผู้เขียนอนุมัติทีละใบ
commit: this commit

## 2026-11-10 — Author accepts the point-1 fix
ทำ: ผู้เขียนรับการแก้ข้อ 1 ตาม SYNTHESIS_AUDIT C1
ผล: ข้อ 1 กลายเป็น "โครงสร้างที่ต้องเผาพลังงานเพื่อคงอยู่ต้องเปิด" (แรงโน้มถ่วงสร้างโครงสร้างในระบบปิดได้เอง) บันทึกใน AUTHOR_PROPOSITION ข้อ 1
ระดับ: ไม่เปลี่ยน claim
ถัดไป: Test Card แรกของทาง ก
commit: this commit

## 2026-11-10 — Does layer 3 predict real two-resource competition? (T007 draft, path ก)
ทำ: ร่าง Test Card T007 เทียบการคัดสรรของชั้น 3 กับการทดลอง chemostat ของ Tilman (1977): ทำนายจากสรีรวิทยาตอนเลี้ยงเดี่ยวเท่านั้น (Table 1) ล็อก hash ข้อมูลแล้ว
ผล: ยังไม่รัน; เปิดเผยแล้วว่าเลขขอบเขตที่คำนวณด้วยมือ (86.9 และ 6.2 เทียบกับที่วัดได้ราว 80 และ 6) ทำให้รู้ผลล่วงหน้า; กลุ่ม Si/P = 38 ตรงไม่หมด
ระดับ: claim C_T007_RESOURCE_SELECTION_CHEMOSTAT ที่ L0 (DRAFT)
ถัดไป: ผู้เขียนอนุมัติ T007; Test Card สาขาถัดไป (เลเซอร์, เคมี, ดาวแคระขาว)
commit: this commit

## 2026-11-10 — T007 run: layer 3 predicts Tilman's chemostat regions
ทำ: รันวิธีของ T007 หลังผู้เขียนอนุมัติการ์ด (5d23822e4) กับข้อมูล TILMAN1977_CHEMOSTAT ที่ล็อก hash ไว้
ผล: มี trade-off (Asterionella เก่งฟอสเฟต, Cyclotella เก่งซิลิกา); ขอบที่ทำนาย 86.9 และ 6.2 เทียบที่วัดได้ราว 80 และ 6 (|log10| 0.036, 0.012) → PASS; ตรงเต็มที่ 2 ใน 3 กลุ่ม, Si/P = 38 ตรงบางส่วน
ระดับ: C_T007_RESOURCE_SELECTION_CHEMOSTAT → L2_CONFRONTED (PASS; ผู้เขียนอนุมัติ)
ถัดไป: Test Card สาขาถัดไปของทาง ก (เลเซอร์จริง, เคมี, ดาวแคระขาว)
commit: this commit

## 2026-11-10 — Path-ก batch: feasibility of all planned systems; T008 and T009 drafted
ทำ: ค้นข้อมูลระบบ T008–T018 ตามแผน; เขียนโมเดล uet_path_a_models.py (Mestel cooling เป็น passive burner n = 7/2, secular equilibrium, negative control ปฏิกิริยาขนานไม่ autocatalytic) พร้อม 3 physics test; ร่าง T008 (ดาวแคระขาว) และ T009 (U-234) พร้อมข้อมูลล็อก hash
ผล: ยังไม่รัน; T013/T014 (เลเซอร์ clamping, chemostat ขาเข้า) ยังหาข้อมูลตัวเลขเปิดไม่ได้; negative control ส่วนเคมีผ่านระดับ L1 (ไม่มีผู้ชนะเมื่อไม่ autocatalytic)
ระดับ: claim ใหม่ C_T008_*, C_T009_* ที่ L0 (DRAFT)
ถัดไป: ผู้เขียนอนุมัติ T008/T009 พร้อมกัน; หาข้อมูล T013/T014/T016 ต่อ
commit: this commit

## 2026-11-10 — T008 and T009 run: abundance law in astronomy and nuclear physics
ทำ: รัน T008 และ T009 หลังผู้เขียนอนุมัติการ์ด (8eefb40c1) กับข้อมูลที่ล็อก hash ไว้
ผล: T008 ความชันที่ทำนาย 0.286 เทียบ 0.320 (|log10| 0.049) → PASS; T009 ครึ่งชีวิต 245,670 เทียบ 244,900 ปี z = 0.56 → PASS
ระดับ: C_T008_*, C_T009_* → L2_CONFRONTED (PASS; ผู้เขียนอนุมัติ); ตารางรวมผลทาง ก อยู่ใน SYNTHESIS_AUDIT ส่วนที่ 5
ถัดไป: หาข้อมูล T013/T014/T016; push ครั้งเดียวเมื่อผู้เขียนสั่ง
commit: this commit

## 2026-11-10 — T016 dropped (star-mass negative control)
ทำ: หาข้อมูล PDMF (Bovy 2017: ความชัน 4.7 สำหรับ M > 1 M☉) และ IMF จากกระจุกอายุน้อย (Kroupa 2001)
ผล: ตัด T016 ก่อนร่างการ์ด เพราะผลแกว่งตามเลขชี้กำลัง mass–luminosity (4.8–5.9) และความไม่แน่นอนของ IMF กว้างจนการทดสอบไม่ไม่ผ่านเลย; ผู้เขียนเห็นชอบ
ระดับ: ไม่เปลี่ยน claim
ถัดไป: negative control ที่คมกว่า; หาข้อมูล T013/T014
commit: this commit

## 2026-11-10 — One map of where the core equations live (CORE_MAP)
ทำ: เขียน docs/core/CORE_MAP.md ไฟล์เดียว บอกว่าสมการหลักแต่ละชั้น โค้ด test ข้อมูล และของเก่าอยู่ที่ไหน ตรวจพาธทุกตัวแล้ว
ผล: ชี้ชัดว่าสมการหลักชั้น 1 อยู่ใน THEORY_CARD + 02_equations/covariant, ชั้น 2–3 อยู่ใน 03_lanes และยังไม่ได้ derive จากชั้น 1; Master Equation 7 เทอมและ For Work เป็นของเก่า
ระดับ: ไม่เปลี่ยน claim
ถัดไป: merge PR #57
commit: this commit

## 2026-11-11 — Thought experiment rewritten (v3): no "being", no eternity claim
ทำ: ผู้เขียนอธิบายใหม่ว่า "เกิดขึ้นแล้ว" ไม่เท่ากับ "เป็นนิรันดร์"; เขียน docs/core/THOUGHT_EXPERIMENT.md v3 (ฉบับเดิมไม่แก้เพราะ manifest ล็อก hash) ตัดคำว่า being, การคำนวณเปลี่ยนอดีต, ภาพลวงตา
ผล: หลักการที่ยืนโดยไม่ต้องพึ่งนิยาม: P1 วัดได้สถานะในอดีต, P2 ช่องว่าง ≈ อัตราเปลี่ยน × อายุบันทึก, P3 ความพร้อมกันของที่ไกลไม่เป็นสากล, P4 บันทึกร่วม = สัมผัสเชิงเหตุผล + I(A:B) > 0; R3 แสดงว่าบันทึกที่อ่านได้ I จางลงทั้งที่ข้อมูลรวมไม่หาย
ระดับ: ไม่เปลี่ยน claim (เป็นงานเขียนเจตนา); P2 และ P4 ยังไม่มี physics test
ถัดไป: test P2 (light-time) และ P4 (light cone); ต่อชั้นสังเกตเข้าสมการหลัก
commit: this commit

## 2026-11-11 — Is the gap between record and present equal to rate x record age? (O1)
ทำ: หา retarded time ด้วย root search แล้วตรวจกับคำตอบปิดของการเคลื่อนที่สม่ำเสมอใน 3-D; ตรวจ Delta ≈ Xdot(t_e)·a ว่าลู่เข้าอันดับ 1; negative control ไม่คิดเวลาหน่วง (16 physics test)
ผล: root search ตรงคำตอบปิดที่ 1e-10 (10/10); อัตราส่วน error ของการประมาณอันดับ 1 ระหว่างการลดอายุลงครึ่งหนึ่ง 2.42, 2.17, 2.08 → 2; ไม่คิดเวลาหน่วงผิดพอดี rate × age
ระดับ: P2 ของ thought experiment v3 → L1 (บันทึกผลตอนท้าย)
ถัดไป: O2 บันทึกร่วมเกิดภายใน light cone เท่านั้น
commit: this commit

## 2026-11-11 — Do two systems share a record only after causal contact? (O2)
ทำ: โซ่ oscillator 121 ตัว เริ่มจาก product state (I = 0) แล้ววัด mutual information ของสองตำแหน่งตามเวลาและระยะ d; ตรวจ group velocity ≤ c = √κ; negative control สมมติความเร็วสัญญาณผิด (5 physics test)
ผล: ก่อนสัมผัส (0.6·d/2c) I = 1.5e-7, 2.7e-13, 0 ที่ d = 10, 20, 30 (ลดแบบ super-exponential); หลังสัมผัส (1.2·d/2c) I = 6.5e-3, 2.6e-3, 1.4e-3; ที่ t = 0.75 d/c ซึ่งสัญญาณตรงยังมาไม่ถึง I = 1.4e-2 แล้ว → สัมผัสเกิดผ่าน common past ที่ d/2c ไม่ใช่เฉพาะสัญญาณตรง ที่ d/c
ระดับ: P4 → L1 และ **ต้องแก้ถ้อยคำ P4**: contact = past cone ซ้อนกัน ไม่ใช่เฉพาะอยู่ใน cone ของกันและกัน
ถัดไป: O3 Markov กับ history-dependent
commit: this commit

## 2026-11-11 — When does a history of records beat treating the newest record as the present? (O3)
ทำ: เทียบตัวประมาณสถานะปัจจุบันสองแบบ ไม่มีความจำ (ใช้บันทึกล่าสุด) กับขึ้นกับประวัติ (ขยายจากบันทึกสองตัว) หาโมเมนต์แม่นตรง แล้วตรวจด้วย Monte Carlo 400k ตัวอย่าง (6 physics test)
ผล: error ลู่เข้าอันดับ 1 (อัตราส่วน 1.64, 1.84, 1.93 → 2) กับอันดับ 2 (3.93, 3.98, 3.996 → 4); การเคลื่อนที่สม่ำเสมอ: แบบประวัติแม่นพอดี แบบไม่มีความจำพลาด rate × age; ความแปรปรวนตรงสูตรภายใน 2%; ความจำชนะเมื่อ noise ต่ำกว่า σ* = 0.10 (แอมพลิจูด 1) และแพ้เมื่อสูงกว่า ทั้งในสูตรและการจำลอง
ระดับ: ข้อ 5 ของงานต่อใน thought experiment (Markov กับ history) → L1 ในโมเดลง่าย
ถัดไป: O4 สนามสเกลาร์ของ parent action เป็น causal
commit: this commit

## 2026-11-11 — Is the parent-action scalar field causal? (O4)
ทำ: แก้สมการ Klein–Gordon 1+1D ของสนาม ψ (รูป canonical ของ THEORY_CARD) ด้วย leapfrog แล้วเทียบกับคำตอบ retarded แม่นตรง G_R = ½θ(t−|x|)J0(m√(t²−x²)) และกับ d'Alembert (m = 0) ที่เป็นคำตอบปิดอิสระ; negative control การตอบสนองแบบทันที (5 physics test)
ผล: error ลู่เข้าอันดับ 2 (6.8e-3, 1.7e-3, 4.3e-4 ที่ dx = 0.1, 0.05, 0.025; ลำดับ 1.97, 2.00); m = 0 ตรง d'Alembert (4.0e-3, 1.0e-3, 2.5e-4); นอก cone (|x| > t + 8σ) น้อยกว่า 1e-10 ของค่าสูงสุด; การตอบสนองทันทีที่ |x| = 6, t = 1 ให้ 1.4e-3 เทียบกับ 4e-24 ของคำตอบเชิงเหตุผล
ระดับ: ชั้นสังเกตเชื่อมกับสนาม ψ ของสมการหลักได้ (L1, เชิงเส้น, flat, 1+1D)
ถัดไป: บันทึกผล claim และปรับ thought experiment v3 (P4 = common past)
commit: this commit

## 2026-11-11 — Records and corrections for the observation layer (O1–O4)
ทำ: บันทึกผล O1–O4 เป็น result และ claim ระดับ L1 สี่ข้อ (C_OBS_*); แก้ THOUGHT_EXPERIMENT v3 ตามผลทดสอบ; อัปเดต CORE_MAP และ FIDELITY_MATRIX
ผล: P4 ถูกแก้: บันทึกร่วมเกิดผ่านต้นเหตุร่วมที่ t ≥ d/(2c) เร็วกว่าสัญญาณตรง d/c; ข้อ 7 ในตรรกะผู้เขียน PARTIAL → MATCH ตรงรวม 9 ใน 10 ข้อ
ระดับ: C_OBS_DELAY_GAP, C_OBS_SHARED_RECORD_CONTACT, C_OBS_MEMORY_VS_MARKOV, C_OBS_FIELD_CAUSAL → L1_CONSISTENT
ถัดไป: ทดสอบ P2/P4 กับข้อมูลจริง (light-time ในตำแหน่งดาวเคราะห์) และขยายไปควอนตัม
commit: this commit

## 2026-11-11 — T010 draft: two carriers of one event's records (GW170817)
ทำ: derive c_T = 1 จาก parent action (test_tensor_speed.py 7 ข้อ, negative control v = 0.9 ไม่ผ่าน); ร่าง Test Card T010 เทียบกับขอบเขต (v_GW − v_EM)/v_EM ∈ [−3e-15, +7e-16] ของ Abbott et al. 2017
ผล: ยังไม่รัน การ์ดเป็น DRAFT รอผู้เขียนอนุมัติ; เปิดเผยแล้วว่าทฤษฎีใดที่มี c_T = 1 ก็ผ่าน
ระดับ: C_T010_TWO_CARRIER_RECORDS → L0_SPECULATIVE
ถัดไป: ผู้เขียนอนุมัติ T010 แล้วรัน; หาการทดสอบ P2 ที่ไม่วนกลับ
commit: this commit

## 2026-11-11 — T010 GW170817: two carriers of one event's records
ทำ: รัน Test Card T010 (อนุมัติ d2dc61506) เทียบ c_T = 1 ของ parent action กับขอบเขต GW170817
ผล: PASS: ทำนาย 0 อยู่ในช่วง [−3e-15, +7e-16]; ตรวจตัวเลขกับ abstract arXiv:1710.05834 แล้วตรง; ทฤษฎีใดที่มี c_T = 1 ก็ผ่าน จึงไม่ใช่ข้อทำนายเฉพาะของ UET
ระดับ: C_T010_TWO_CARRIER_RECORDS → L2_CONFRONTED (ผู้เขียนอนุมัติ 2026-11-11) การทดสอบแรกของชั้นสังเกตกับข้อมูลจริง
ถัดไป: หาการทดสอบ P2 ที่ไม่วนกลับ (light-time ที่มีวงโคจรจากแหล่งอิสระ)
commit: this commit

## 2026-11-11 — O5 and T011 draft: P2 with pulsating stars in binaries
ทำ: โมเดล uet_pulsation_timing.py; physics test 16 ข้อ: dτ/dt = −v_r/c, ช่องว่างเฟสจากตัวแก้ retarded time = อัตรา × อายุบันทึก, negative control สัญญาณทันทีไม่มีการกระเพื่อม; ร่าง Test Card T011 เทียบ a sin i/c จากจังหวะการเต้น (PM) กับจากความเร็วแนวเล็ง (RV) ที่แก้แยกกัน (Murphy et al. 2016)
ผล: ยังไม่รัน รอผู้เขียนอนุมัติ; เห็นตารางเต็มก่อนร่าง ความแม่นราว 10%
ระดับ: C_T011_PULSATION_RECORD_AGE → L0_SPECULATIVE
ถัดไป: ผู้เขียนอนุมัติ T011 แล้วรัน
commit: this commit

## 2026-11-11 — T011 pulsating binaries: P2 against real data
ทำ: รัน Test Card T011 (อนุมัติ 4ab60d3db) เทียบ a sin i/c จากจังหวะการเต้น (PM) กับจากวงโคจร RV อิสระ (Murphy et al. 2016)
ผล: PASS: PM/RV = 1.006 (z = 0.04) KIC 6780873, 1.021 (z = 0.17) KIC 5705575; แบบไม่มีเวลาหน่วงถูกตัดที่ 6.4σ และ 127σ; ตรวจตัวเลข 10 ค่ากับ Table 2 แล้วตรง
ระดับ: C_T011_PULSATION_RECORD_AGE → L2_CONFRONTED (ผู้เขียนอนุมัติ 2026-11-11) ไม่ใช่ข้อทำนายเฉพาะของ UET
ถัดไป: ทดสอบ P4 (บันทึกร่วมต้องมีการสัมผัสเชิงเหตุผล) กับข้อมูลจริง
commit: this commit

## 2026-11-11 — O6 and T012 draft: P4 with a quenched quantum chain
ทำ: โมเดล uet_two_signal_contact.py (t = d/(c_a + c_b), ลดรูปเป็น d/2c เมื่อความเร็วเท่ากัน) physics test 21 ข้อ; ร่าง Test Card T012 เทียบความเร็วหน้าคลื่นสหสัมพันธ์ที่วัดได้ (Cheneau et al. 2012, Bose–Hubbard quench) กับขอบเขตจากอดีตร่วม
ผล: ยังไม่รัน รอผู้เขียนอนุมัติ; เห็นค่าวัดครบและคำนวณขอบเขตของโมเดลแล้วก่อนร่าง (U/J = 5 หน้าคลื่นสูงกว่าขอบเขต Eq. 17 ราว 1.3σ จึงลงทะเบียนกฎความถูกต้อง U/J ≥ 6 ไว้ก่อนรัน); ตัวที่แยกอ่านเวอร์ชัน d/c กับ d/2c ได้คือขอบเขตแบบสัมผัสตรง
ระดับ: C_T012_COMMON_PAST_CONTACT → L0_SPECULATIVE
ถัดไป: ผู้เขียนอนุมัติ T012 แล้วรัน
commit: this commit

## 2026-11-11 — T012 Bose–Hubbard quench: P4 against real data
ทำ: รัน Test Card T012 (อนุมัติ 43bab6cdf) เทียบความเร็วหน้าคลื่นสหสัมพันธ์ (Cheneau et al. 2012) กับขอบเขตอดีตร่วม c_a + c_b
ผล: PASS ที่ U/J = 7 และ 9 (เกินขอบเขต −0.36σ และ −4.35σ); เร็วกว่าขอบเขตสัมผัสตรง 3.9σ และ 6.0σ (ตัววินิจฉัย จึงต้องผ่านอดีตร่วม); U/J = 5 อยู่นอกความถูกต้องของโมเดลไม่ตัดสิน; ตรวจค่ากับเปเปอร์แล้วตรง
ระดับ: C_T012_COMMON_PAST_CONTACT → L2_CONFRONTED (ผู้เขียนอนุมัติ 2026-11-11) ไม่ใช่ข้อทำนายเฉพาะของ UET
ถัดไป: P3 (ความพร้อมกันไม่เป็นสากล) ยังไม่ทดสอบกับข้อมูลจริง; ยังไม่มีข้อทำนายที่ UET ต่างจากฟิสิกส์มาตรฐาน
commit: this commit

## 2026-11-11 — O7 and T013 draft: P3 through the Ives–Stilwell observable
ทำ: โมเดล uet_lorentz_time.py (boost, ความพร้อมกันสัมพัทธ์ dt' = −γβdx, ค่า ε ของ Ives–Stilwell จากการ boost เวกเตอร์สี่มิติของโฟตอนด้วยการหารากสมการ) physics test 26 ข้อ รวมถึง Green function ของสนามตอบสนองใน parent action ไม่เปลี่ยนภายใต้ boost และ negative control (Doppler แบบเวลาสัมบูรณ์ให้ ε = γ − 1); ร่าง Test Card T013 เทียบกับ Botermann et al. 2014 (ε = (1.5 ± 2.3)×10⁻⁹ ที่ β = 0.338)
ผล: ยังไม่รัน รอผู้เขียนอนุมัติ; เห็นผลที่ตีพิมพ์และคำนวณ ε จากความถี่ทั้งสี่ได้ 1.47×10⁻⁹ ± 2.30×10⁻⁹ ตรงกับเปเปอร์แล้วก่อนร่าง; ขอบเขตที่ซื่อตรง: Ives–Stilwell ทดสอบ γ ร่วมกับหลักสัมพัทธภาพ การแยกความพร้อมกันสัมพัทธ์ต้องใช้ Michelson–Morley และ Kennedy–Thorndike ด้วย ซึ่งไม่ได้ทดสอบที่นี่
ระดับ: C_T013_LORENTZ_TIME_STRUCTURE → L0_SPECULATIVE
ถัดไป: ผู้เขียนอนุมัติ T013 แล้วรัน
commit: this commit

## 2026-11-11 — T013 Ives–Stilwell: P3 against real data
ทำ: รัน Test Card T013 (อนุมัติ f8c0e2ff6) คำนวณ ε จากความถี่ทั้งสี่ของ Botermann et al. 2014 และเทียบกับศูนย์ที่การ boost แบบลอเรนซ์ทำนาย
ผล: PASS: ε = (1.47 ± 2.30)×10⁻⁹ (z = 0.64) ตรงกับค่าที่ตีพิมพ์; เวลาสัมบูรณ์ (ε = 0.0625) ถูกตัดทิ้ง; ตรวจความถี่กับ Table 1 แล้วตรง
ระดับ: C_T013_LORENTZ_TIME_STRUCTURE → L2_CONFRONTED (ผู้เขียนอนุมัติ 2026-11-11) ทดสอบ P3 ในฐานะส่วนหนึ่งของการแปลงลอเรนซ์ ไม่ใช่ความพร้อมกันเดี่ยวๆ ไม่ใช่ข้อทำนายเฉพาะของ UET
ถัดไป: P1–P4 ทดสอบกับข้อมูลจริงครบ; ยังไม่มีข้อทำนายที่ UET ต่างจากฟิสิกส์มาตรฐาน
commit: this commit

## 2026-11-11 — B5: ค้นหาข้อทำนายเฉพาะของ UET และขอบเขตของแรงลาก portal
ทำ: ทบทวนผู้สมัครทั้งหมด (ชั้น 1–3, ชั้นสังเกต, ข้ามชั้น) แล้วจำกัดผู้สมัครเดียวที่ข้ามชั้น คือแรงลาก portal ด้วยการที่วงโคจรอยู่รอดมา 4.5672 พันล้านปี (uet_portal_drag_bound.py, physics test 9 ข้อ รวมการเทียบกับวงโคจรเคปเลอร์ที่อินทิเกรตจริงและหน่วยสองทาง)
ผล: Γ g_c² ≤ 9.1e-44 eV³ (ดาวพฤหัสบดี ตัวที่จำกัดแรงสุด) เมื่อ g_c เท่าขอบเขต T005 (5.12e-10 eV) เวลาหน่วงของ ψ ต้องมากกว่าราว 60 ปี; ยังไม่พบข้อทำนายที่ UET ต่างจากฟิสิกส์มาตรฐาน; สมมติกรอบสิ่งแวดล้อมคือกรอบดวงอาทิตย์
ระดับ: C_B5_PORTAL_DRAG_BOUND → L1_CONSISTENT (ขอบเขตที่ derive ได้ ไม่ใช่ข้อทำนาย ไม่ใช้ Test Card); แก้ SYNTHESIS_AUDIT ที่อ้างเลข T013/T014 ซึ่งถูกใช้ไปแล้ว
ถัดไป: กรอบสิ่งแวดล้อมแบบ CMB (แรงลากสม่ำเสมอ/ละเมิด EP) ยังไม่วิเคราะห์; ต้องให้ผู้เขียนตัดสินว่าจะผูกค่า Γ กับอะไร
commit: this commit

## 2026-11-15 — Root-layout import identity repair
- Repaired nested `docs.core.*` aliases to share canonical `core.*` objects; no equation or scientific threshold changed.
- Updated migration locators and the diagnostic planner scan root; old registry bytes remain unchanged.
- Verification: canonical migration 50/50, planner 3/3, runner/layout 24/24; physics directory and standard physics checker each recorded 193 passed / 1 skipped. The runner now preserves that skip as INCOMPLETE; targeted results do not replace the full-run report.
- Remaining: legacy identity mismatches and deferred Topic test admission; no physics claim or evidence level promoted.
- Commit: this scoped local repair; no publication.

## 2026-11-15 — Restore post-move foundation inventory readers
- Fixed canonical Topic discovery and the nine relocated compatibility inputs; existing classification/compatibility criteria are unchanged.
- Read the existing Topic 0.22 ontology-table headers without inventing formula IDs or treating its combined status/failure column as proof; retain original source fields.
- Inventory now discloses 40 Topics, 39 audit files, 27 files with rows / 412 rows, 12 unsupported/prose-only audit files and one missing audit; foundation remains BLOCKED.
- Focused checks passed 73/73; physics checker recorded 193 passed / 1 skipped (not complete coverage). No-write CLI checks preserve historical artifacts and work outside the repository.
- No equation, threshold, formula audit or old artifact/hash changed; remaining stale lineage is not refreshed. Local commit only.

## 2026-11-15 — Preserve moved raw-source locators and checkout rules
- Fixed the Farooqui metadata-only branch to compare its historical locator through the central logical path map; present-file size/MD5/SHA-256 checks are unchanged.
- Mirrored QH-15 byte-preservation and Core LF checkout attributes at their current root locations; protected historical rules remain in place. No raw data was fetched, normalized or checked as present.
- Connected attribute/ignore-only changes to existing shared-runner and PR research checks; no new physics criterion or gate introduced.
- Verification: 69 affected software tests passed; workflow YAML parses. Prior physics evidence is reused, not rerun: equation/physics-test tree identities remain unchanged, with prior 193 passed / 1 skipped.
- No physical acceptance, equation/parameter change or old artifact/hash refresh; local commit only.

## 2026-11-16 — B6: derive Γ ของ ψ จาก parent action แทนการเลือกค่า
ทำ: integrate out สสารธรรมดา (portal ½ g_c ψ|χ|²) แบบ linear response แบบเดียวกับ A3 (uet_portal_drag_derived.py, physics test 8 ข้อ รวมการเทียบกับ dynamical friction ของ Chandrasekhar ทุกความเร็ว)
ผล: Γ(k) = α_c² n √(π/2)/(T k σ) เป็นศูนย์ในสุญญากาศ ไม่มีพารามิเตอร์อิสระ; แรงลาก portal = α² × dynamical friction ของแรงโน้มถ่วง; ดาวพฤหัสบดีในลมสุริยะ ≤ 2.7e-31 ของขีดจำกัด B5
ระดับ: C_B6_PSI_FRICTION_DERIVED → L1_CONSISTENT; ผู้สมัครข้ามชั้นของ B4 ไม่ใช่ผลเฉพาะของ UET แต่เป็นการแลกโมเมนตัมผ่านแรงที่ห้าธรรมดา (ค่าอินพุตลมสุริยะ AI เลือก)
ถัดไป: ข้อทำนายเฉพาะต้องมาจากที่อื่น (bath ใหม่ของ ψ ต้องเพิ่ม field ใน action); test รันแยกนอก repo จนกว่าจะซ่อม import
commit: this commit

## 2026-11-16 — B7: คำนวณ P ของชั้น 3 จากระบบปิด แทนการสมมติ
ทำ: นิยาม F = T·KL(ρ‖Gibbs) และ P = γ⟨(p + T∂ₚ ln ρ)²⟩ = Tσ แล้วเทียบกับวิวัฒนาการแบบปิดที่แม่นตรงของ A3 (uet_free_energy_burn.py, physics test 5 ข้อ)
ผล: F ที่หายไปเท่ากับ ∫P dt คลาด 0.19% และลดลงตาม 1/ω_max; เวลาถึง 1% ของ F₀ = 22.84 (ระบบปิด) เทียบ ∫dF/P = 22.89 ขณะที่ F₀/P₀ ให้ 54.8
ระดับ: C_B7_FREE_ENERGY_BURN → L1_CONSISTENT; FIDELITY_MATRIX ข้อ 4 (P ไม่ได้คำนวณจาก action) ปิดได้ในระดับแบบจำลอง Caldeira–Leggett ไม่ใช่ข้อทำนายเฉพาะของ UET
ถัดไป: ทำซ้ำกับสนาม ψ ของ parent action โดยตรง (bath = สสาร ตาม B6); test รันแยกนอก repo จนกว่าจะซ่อม import
commit: this commit

## 2026-11-16 — B8: ชั้น 2–3 ของสนาม ψ โดยมีสสารเป็น bath
ทำ: ใช้ F, P = Tσ, τ = ∫dF/P ของ B7 กับ ψ ที่มีสสารธรรมดาเป็น bath ตาม B6 และตรวจแรงลาก B6 ด้วยวงโคจรกระเจิงแบบแม่นตรง (uet_psi_matter_burn.py, physics test 5 ข้อ)
ผล: คลื่น ψ อิสระไม่ถูกสสารดูดกลืนที่ลำดับแรก (เงื่อนไขเชเรนคอฟ, ตัวคูณ e^(−2e8)); ψ ที่มีแหล่งกำเนิดเผาผ่านแรงลาก ซึ่งวงโคจรแม่นตรงยืนยันสูตร B6 ได้ (ห่าง 1.4% และลดตามแรงคู่ควบ); ดาวพฤหัสเขียน ~3.6e7 บิต/วินาทีลงลมสุริยะ
ระดับ: C_B8_PSI_MATTER_BURN → L1_CONSISTENT; ทฤษฎีจลน์มาตรฐาน ไม่ใช่ข้อทำนายเฉพาะของ UET (ศักย์เกาส์เซียนและค่าลมสุริยะ AI เลือก)
ถัดไป: สายสมการชั้น 1 → 2 → 3 ของ ψ ครบในระดับคลาสสิก; การดูดกลืนแบบชน (ลำดับสอง) ยังไม่รวม
commit: this commit

## 2026-11-16 — T002: ความคลาดเคลื่อนของแบบจำลองดาว และร่างการ์ด T014
ทำ: แปลงช่วงฟิสิกส์ของแบบจำลองที่ตีพิมพ์ (12C(α,γ) และวิธีกด breathing pulse, Cassisi 2003; ตรวจกับ Tognini 2023) เป็นความคลาดเคลื่อนของ R (t002_model_systematics.py); ลงทะเบียนข้อมูลอิสระ Gontcharov 2026 และร่าง Test Card T014
ผล: σ_model = 0.029 (ตรวจไขว้ 0.034); ถ้าใส่ไว้ T002 จะห่าง 1.6σ แทน 2.05σ — เป็นการวิเคราะห์ความไวเท่านั้น ผล T002 ยังเป็น INCONCLUSIVE ตามกติกาที่ล็อกไว้
ระดับ: ไม่เปลี่ยน claim; T014 เป็น DRAFT ยังไม่รันเทียบข้อมูล รอผู้เขียนอนุมัติ (ไม่ blind: เห็นค่า R = 1.31 ใน abstract แล้ว)
ถัดไป: ผู้เขียนตัดสิน T014; แหล่งข้อมูลชี้ว่า HB รอบนอกกระจุกถูกดึงออกหลังผ่านจานกาแล็กซี ซึ่งท้าทายสมมติฐาน steady state ของกฎ Little
commit: this commit

## 2026-11-16 — T014: ทดสอบชั้น 3 ซ้ำด้วยการนับดาวอิสระ (Gontcharov 2026)
ทำ: รัน Test Card T014 (อนุมัติ 9585e9fec) เทียบ R ที่ทำนาย 1.467 กับ R = 1.31 ของกระจุก in-situ 8 กระจุก (HST ACS + Gaia) โดยใส่ σ_model = 0.029 ที่ล็อกไว้ก่อน
ผล: z = 2.22 → INCONCLUSIVE ทิศเดียวกับ T002 (2.05) ด้วยข้อมูลที่เป็นอิสระ; ไม่ได้รวมสองการ์ดเพราะไม่ได้ล็อกวิธีรวมไว้
ระดับ: R_T014 → L2_CONFRONTED (ผู้เขียนอนุมัติ 2026-11-16) เป็นหลักฐานเพิ่มของ C_T002_STELLAR_PHASE_ABUNDANCE; ไม่ใช่ข้อทำนายเฉพาะของ UET
ถัดไป: แยกสามคำอธิบาย (ช่องเผาเพิ่มใน HB, แบบจำลองดาวคลาด, ประชากร HB ไม่คงตัว) ต้องการข้อมูลแยกศูนย์กลาง/รอบนอกกระจุก
commit: this commit

## 2026-11-16 — SI-1: ชั้นหน่วย SI ของสมการแกนกับ Bose fluid
ทำ: แปลงภาค χ ของ action เป็น SI (ไม่มี E_ref อิสระ ใช้แค่ ħ, c) ได้ GP ด้วย λ = 8πam และหาว่า ψ เลื่อน scattering length เท่าไร
ผล: δa = −αGM³/m_ψ² ที่ขอบ T005 คือ 5e-18 ของค่า Rb-87; He II มี n a³ ≥ 0.38 จึงอยู่นอกขอบเขต GP แบบ tree level
ความหมาย: lane Φ ของ topic 13 (Φ = superfluid fraction, e0 จาก convention) ไม่ได้มาจาก action; ช่อง "action origin" ตอบได้แต่ไม่ปลดล็อก
ระดับ: R_SI1_PARENT_ACTION_SI → L1; ร่าง Test Card S1–S3 รอผู้เขียน (docs/meta/SI1_PARENT_ACTION_SI_DRAFT_2026-11-16.md)
commit: this commit

## 2026-11-16 — T015 (ร่าง): He II อธิบายได้ด้วยภาค O(2) ของ action ที่ tree level หรือไม่
ทำ: ผู้เขียนเลือก S2; ร่าง Test Card T015 (DRAFT) เทียบความเร็วเสียง tree level (λ = 8πam, a = 104 Å จาก Grisenti 2000) กับ first sound 233.1 m/s ที่ 1.70 K (Donnelly & Barenghi 1998)
เกณฑ์: D ≤ 0.10 PASS, D > 0.30 FAILED (AI เสนอ); ไม่ blind เพราะรู้แล้วว่าได้ราว 850 m/s; ล้มเหลวจะตัดเฉพาะ lane χ = อะตอม
แก้: ค่า first sound ใน SI-1 ที่เขียนจากความจำ (238) เป็น 233.1 m/s ตามตาราง
ถัดไป: ผู้เขียนตรวจเกณฑ์และค่า ρ แล้วอนุมัติหรือแก้การ์ด; ยังไม่รัน
commit: this commit

## 2026-11-16 — T015: He II ไม่ได้มาจากภาค O(2) ของ action ที่ tree level → FAILED
ทำ: รัน Test Card T015 (อนุมัติ c9ba72418) ความเร็วเสียง tree level ด้วย χ = อะตอม He-4 และ λ = 8πam จาก a = 104 Å
ผล: ทำนาย 848 m/s (771–880) เทียบ first sound 233.1 m/s ที่ 1.70 K → D = 2.31 > 0.30 → FAILED; n a³ = 2.5e4
ความหมาย: lane Φ = superfluid fraction ของ topic 13 ไม่ได้มาจาก action เป็น closure แบบ phenomenological; lane χ = nucleon ของ T005 ไม่กระทบ
ถัดไป: ผู้เขียนเลือกทาง (ก) บันทึก Φ ของ topic 13 เป็น phenomenological หรือ (ข) เพิ่มเทอมชั้น 2 ใน action
commit: this commit

## 2026-11-16 — ตัดสินใจ: Φ ของ topic 13 เป็น phenomenological closure นอก action
ทำ: ผู้เขียนเลือกทาง (ก) หลัง T015 FAILED; แก้ lane He-4 ใน THEORY_CARD §7 และ theory_card.json
ผล: ชั้น SI ของ action ตอบแล้วที่ L1 โดยไม่ต้องใช้ E_ref; หยุดไล่ data package ของ graphite เพื่อปิด SI anchor ของ topic 13
ค้าง: แก้สถานะในไฟล์ของ topic 13 หลังงานซ่อม path ของ Codex merge
commit: this commit

## 2026-11-16 — ร่าง UET engine: ทางเข้าเดียวจาก topic ไปยังสมการแกน
ทำ: สร้าง core/engine (layer1: parent action, แรงที่ห้า, DEF, Bose fluid, drag; layer23: burn law, lifetime, abundance, selection, bits) และ lane card พร้อมตัวตรวจ
พบ: topic ใช้ core เพื่อหา path เท่านั้น (166 ครั้ง) ไม่มี topic ใดเรียก parent action; core/__init__ v0.9 ยังส่งออก κ, β แยกตาม topic
ตรวจ: 8 physics test ผ่าน (สองเส้นทางโค้ดตรงกัน, known limits, abundance law เทียบ ODE ของ decay chain); 4 test ของ lane card
ถัดไป: ผู้เขียนตรวจ API แล้วเลือก topic นำร่อง; การบังคับ lane card เป็น gate ใหม่ ต้องอนุมัติก่อน
commit: this commit

## 2026-11-16 — นำร่อง engine กับดาว (ชั้น 2–3)
ทำ: lane card ของดาว และคำนวณผลของ T002, T014, T008 ใหม่ผ่าน core/engine (engine_pilot_stars.py)
ผล: ตรงกับที่บันทึกไว้ทุกตัว (R = 1.4669, z = 2.05/2.22, slope 2/7, log dev 0.049); slope จาก lifetime ของ engine ตรง closed form ถึง 1e-6 (เส้นทางคำนวณใหม่)
พบ: สคริปต์ผลิตผลของ T002, T008, T009 รันไม่ได้หลังย้าย root (ROOT ผิดระดับ, import docs.core) ผลที่บันทึกไว้ไม่เปลี่ยน แต่ทำซ้ำด้วยสคริปต์เดิมไม่ได้
ถัดไป: ตัดสินว่าจะซ่อมสคริปต์เดิมหรือให้ pilot เป็นทางทำซ้ำ; topic ถัดไปที่มีโฟลเดอร์จริง
commit: this commit

## 2026-11-16 — ซ่อมสคริปต์ผลิตผลของ Test Card T001–T013 หลังย้าย root
ทำ: สคริปต์ 11 ไฟล์ (T001, T002, T005–T013) รันไม่ได้หลังย้าย root (ROOT ชี้สูงไปหนึ่งระดับ, import docs.core); แก้เฉพาะ path ไม่แตะวิธีคำนวณ
ผล: รันได้ทั้ง 11 และได้ outcome ตรงกับที่บันทึกไว้ทุกใบ (เช่น T001 ช่วง 2.0–2.4, T002 z = 2.05, T008 log dev 0.049, T013 ตรงกับที่ตีพิมพ์)
contract: เปลี่ยน path ใน contract ของ T001–T009 จาก docs/core/ เป็น core/ และ refresh hash เฉพาะไฟล์ที่แก้; audit เหลือ 43 error เดิมของ topic 13
commit: this commit

## 2026-11-16 — topic 0.19 เข้า engine และร่าง T016 (MICROSCOPE)
ทำ: lane card ของ 0.19 (ชั้น 1) จับคู่ผลเก่า: CODATA/Planck เป็น bookkeeping, short-range อยู่ใน T005, PPN จาก W5; ข้อค้างคือ EP ที่ assert η = 0 โดยไม่เทียบ MICROSCOPE
derive: ถ้า portal ต้นทางคือจำนวน nucleon (AI ตีความ) แรงจะขึ้นกับชนิดสสาร η = α ε_S Δε Φ; Δε(TA6V−PtRh10) ≈ 8e-4; สูตรทรงกลมตรงกับ integral 1e-6 (L1)
ร่าง: T016 (DRAFT) คาดว่า α < 5.0e-12, g_c < 1.15e-15 eV เมื่อ λ ≥ 1e8 m แน่นกว่า LLR ใน T005 ราว 12 เท่าใน α; ข้อมูลองค์ประกอบโลหะต้องตรวจก่อนอนุมัติ
commit: this commit

## 2026-11-17 — T016: MICROSCOPE จำกัด portal (lane จำนวน nucleon)
ทำ: รัน Test Card T016 (อนุมัติ efa09c6f4) Δε(TA6V−PtRh10) = 7.8e-4, η ที่ยอมให้ ≤ 4.0e-15 (2σ ด้านเดียว)
ผล: PASS (constraint) α < 5.1e-12, g_c < 1.16e-15 eV ที่ λ = 1.922e8 m แน่นกว่า LLR ใน T005 ราว 11.6 เท่าใน α; λ = 1e6 m: α < 4.1e-11
ระดับ: รอผู้เขียนอนุมัติ L2 ก่อนบันทึก result; ใช้ได้เฉพาะ lane ที่ portal ดึงตามจำนวน nucleon
commit: this commit

## 2026-11-17 — T016 ได้ L2
ผู้เขียนอนุมัติ L2: R_T016_MICROSCOPE_PORTAL (PASS, constraint) α < 5.1e-12, g_c < 1.16e-15 eV ที่ λ ≥ 1e8 m; C_T016_MICROSCOPE_G_C → L2; T016 → CLOSED
ขอบเขต: เฉพาะ lane ที่ portal ดึงตามจำนวน nucleon; ไม่ใช่ UET-distinct
commit: this commit

## 2026-11-17 — topic 0.22 เข้า engine (ชั้น 2–3): abundance เมื่อประชากรโต
ทำ: lane card ของ 0.22 จัดกลุ่ม lane เก่า (biomarker/EEG/TCGA/clinical ใช้ข้อมูลสังเคราะห์ และอยู่นอก action; HP folding อยู่นอก action; homeostasis ขึ้นกับ topic 13) และ derive N = bτ เมื่อ b โตแบบ e^{λt}
ผล: λ → 0 ได้ bτ; สัดส่วนเซลล์ในแต่ละ phase = 2(2^{-a1/T} − 2^{-a2/T}) ตรงกับ agent model (cv 0.1) ถึง 0.005; รอบคงที่ไม่ผสมเข้าสู่การกระจายเสถียร
ระดับ: R_L3_GROWING_ABUNDANCE → L1; ถัดไป: Test Card T017 เทียบ mitotic index กับเวลาของ phase ที่วัดแยก (ยังไม่ร่าง)
commit: this commit

## 2026-11-17 — ยีสต์แบ่งตัวไม่เท่ากัน: derive และร่าง T017
ทำ: derive กฎชั้น 3 สำหรับ parent/daughter (2^{-P/T}+2^{-D/T}=1, สัดส่วน daughter ที่ไม่มีตา, budded = 2^{B/T}−1) และร่าง T017 กับ Hartwell & Unger 1977
ผล: agent model ตรงสูตร; ทำซ้ำค่าที่ผู้แต่งคำนวณได้ (T 165 นาที, 82%); ระหว่างร่างเห็น T ที่คำนวณต่างจากที่นับไม่เกิน 5% (z สูงสุดราว 1.8)
ระดับ: R_L3_ASYMMETRIC_DIVISION → L1; T017 DRAFT ไม่ blind; ตัวเลขถอดจาก PDF สแกนต้องตรวจก่อนอนุมัติ
commit: this commit

## 2026-11-17 — รัน T017 (ยีสต์): PASS
ทำ: ตรวจตัวเลข Table I/II กับข้อความที่สกัดจากสแกน (ตรงทุกค่า), ผู้แต่งอนุมัติ T017 แล้วรันตามการ์ด
ผล: T คำนวณ 152.8/164.9/225.5/240.7/304.9 นาที เทียบที่นับ 155/167/220/245/321; z = 0.61/0.45/1.12/0.81/1.81, z สูงสุด 1.81 ≤ 2 → PASS
รองที่ไม่ตัดสิน: สัดส่วน daughter ที่ไม่มีตา z = 1.6/4.7/2.1/1.2 (plate 220 ตึง)
ระดับ: C_T017 ยังเป็น L0 รอผู้แต่งอนุมัติผลเป็น L2; ไม่ blind, ไม่ใช่ผลเฉพาะของ UET
commit: this commit

## 2026-11-17 — T017 ขึ้น L2
ทำ: ผู้แต่งอนุมัติผล T017; เขียน R_T017_YEAST_ASYMMETRIC, ปิดการ์ด T017 (CLOSED)
ผล: C_T017_YEAST_GROWTH_FROM_CYCLES → L2 (z สูงสุด 1.81)
ระดับ: L2 แบบ constraint ไม่ใช่การทำนาย; ไม่ blind; ไม่ใช่ผลเฉพาะของ UET
commit: this commit

## 2026-11-17 — Topic 0.23 เป็นหัวข้อทดสอบว่าอะไรทำให้ UET พัง
ทำ: ผู้แต่งกำหนดให้ 0.23 เป็น theory stress test; ตรวจงานเก่า (Ω[C] κ/β, ตัวเลข "พัง" เป็นสูตรสมมติ, PASS เสมอ) → LEGACY_UNREVIEWED; เขียน FALSIFICATION_REGISTER
ผล: null (ฟิสิกส์มาตรฐาน) ผ่านเหมือน UET ทั้ง 13/13 claim ที่ L2; α ของ portal ≤ 5.1e-12 ที่ λ ≥ 7e6 m; ช่วง 3.9e-5 ถึง 1e5 m ยังไม่มีข้อมูลในทะเบียน
ระดับ: ไม่เปลี่ยน claim; จุดที่พังได้จริงที่สุดคือกฎชั้น 3 ข้ามสเกล (AI interpretation)
commit: this commit

## 2026-11-17 — 0.23 stress test 01: กฎชั้น 3 ข้ามสเกล
ทำ: ตรวจว่ากฎชั้น 3 ข้ามสเกลมีจุดที่ UET พังแต่ null ไม่พังไหม; ค้นข้อมูลอดอาหาร/จำศีล
ผล: ยังไม่มี (N = bτ เป็น Little's law, τ = F/P เป็น energetics มาตรฐาน, ไม่มีค่าคงที่ร่วมข้ามสาขา); ข้อมูล pygmy possum ตรง 3% แต่เป็น identity เพราะ P มาจากการลดน้ำหนัก
ระดับ: ไม่เปลี่ยน; ไม่ร่าง T018 จนกว่าผู้แต่งเลือกขอบเขตหรือทางทฤษฎี
commit: this commit

## 2026-11-17 — T018 FAILED: ขอบเขตอายุขัยข้ามสปีชีส์ของกฎชั้น 3
- ผู้เขียนยืนยันว่า UET อ้างว่าอายุขัย = คลังต่อกรัม ÷ อัตราเผาผลาญ แล้วอนุมัติ T018 ก่อนรัน
- AnAge Build 15: นกใช้พลังงานตลอดชีวิตต่อกรัมมากกว่าสัตว์เลี้ยงลูกด้วยนม 2.47 เท่า (d = 0.392, ช่วง 95% 0.330–0.455 เกินเส้น 0.30) → FAILED
- เป็นการพังครั้งแรกที่ null ไม่พังไปด้วย สมการแกน, τ = F/P ของคลังปิด และ N = b τ ไม่ถูกตัด

## 2026-11-17 — ช่องว่าง Yukawa, ข้อมูล globular cluster, เส้นทาง ข
- ร่าง T019 (Eöt-Wash Rot-Wash, 1 ซม. ถึง 1e5 ม.) รอผู้เขียนอนุมัติ ยังไม่ได้รัน
- T002/T014: ยังไม่มีข้อมูลนับดาวชุดใหม่ที่อิสระจริง จึงไม่ร่างการ์ด
- เส้นทาง ข (AI proposal, L0): ถ้าการเผาพลังงานเป็น source ของ ψ จะได้ค่าคงที่ร่วม τ_β (หน่วยเวลา) LLR จำกัดไว้ราว ≲ 9e15 s

## 2026-11-18 — Core alignment W1: covariant and lorentz_noether
- ทำ: อ่านโค้ด 22 ไฟล์ใน 02_equations/covariant และ lorentz_noether แล้วตัดสินป้ายรายไฟล์ใน core/CORE_ALIGNMENT_REGISTER.tsv
- ผล: A 6 (action แม่, บัญชีแลกเปลี่ยน, DEF), B 1, C 12 (3+1 GR numerics, สายฮีเลียมที่ T015 ตก, diagnostics เก่า), C? 3 รอ W3, D 2
- ตรวจ: physics test ที่ครอบไฟล์ป้าย A ผ่าน 85 ข้อ; ยังไม่ย้ายไฟล์ เพราะ regression test และ audit script ยังเรียกใช้
- ระดับ: ไม่เปลี่ยน claim ใด
- ถัดไป: W2 03_lanes ที่ใช้อยู่และ engine

## 2026-11-18 — Core alignment W2: active lanes and engine
- ทำ: ตัดสินป้าย 84 ไฟล์ใน 03_lanes (observation, open_system, scalar_tensor, persistence, carrier_observer, mass_density, review) และ core/engine
- ผล: A 56 (โมเดลสมการใหม่และ producer ของ Test Card), C 19 (comparator รุ่นเก่า, สาย C→ความหนาแน่น, observable เก่า), D 9
- ตรวจ: physics test ทั้งชุด 358 ผ่าน ข้าม 1; ไม่ย้ายไฟล์
- ระดับ: ไม่เปลี่ยน claim ใด
- ถัดไป: W3 02_equations/matter_space และตัดสิน C? สามไฟล์จาก W1

## 2026-11-18 — Core alignment W3: matter_space
- ทำ: ตรวจ 15 ไฟล์ใน 02_equations/matter_space และตัดสินสามไฟล์ C? จาก W1
- ผล: C ทั้งโฟลเดอร์ (ชุดสมการ C แบบ normalized และ engine Ω = C·I) และสามไฟล์สะพานจาก W1; ไม่มีไฟล์ใดที่ action แม่ใช้
- พบ: ไฟล์ใน topics 112 ไฟล์ (28 topic) ยังคำนวณด้วย uet_master_equation.py เก่า
- ระดับ: ไม่เปลี่ยน claim ใด; ไม่ย้ายไฟล์
- ถัดไป: รอบวิจัยแทรก แล้ว W4 02_equations/o2

## 2026-11-18 — O8 and T022 draft: Michelson–Morley and Kennedy–Thorndike
- ทำ: โมเดล uet_rms_light_speed.py หาความเร็วแสงไป-กลับจากเวลาเดินทางของแสงแบบตรง แล้วอ่านพารามิเตอร์ RMS จาก boost ของ O7 ได้ α = −1/2, β = 1/2, δ = 0; physics test 51 ข้อ มีตัวควบคุมแบบกาลิเลโอและแบบหดตัวอย่างเดียว
- ร่าง T022 เทียบกับ Herrmann et al. 2009 (P_MM) และ Tobar et al. 2010 (P_KT); เห็นค่าที่ตีพิมพ์แล้วก่อนร่าง; ยังไม่ได้รันสคริปต์
- ระดับ: C_T022_LORENTZ_LENGTH_AND_VELOCITY → L0_SPECULATIVE รอผู้เขียนอนุมัติการ์ด
- ถัดไป: ผู้เขียนอนุมัติ T022 แล้วรัน; จากนั้น W4 02_equations/o2

## 2026-11-18 — T022 run: FAILED by a numerical defect in the approved script
- ทำ: รันสคริปต์ T022 ตามการ์ดที่อนุมัติ (commit 7e541a5cc)
- ผล: ตามกฎในการ์ด ผลคือ FAILED: z_MM = 16.5, z_KT = 1.30
- สาเหตุ: สคริปต์คำนวณค่าโมเดลด้วยทศนิยม 64 บิตที่ v = 1e-3 ได้ P_MM = −1.3e-10 แทนที่จะเป็น 0 (ความคลาดจากการปัดเศษหารด้วย v²) ซึ่งใหญ่กว่าความไม่แน่นอนของข้อมูล 8e-12; คำนวณซ้ำด้วยความละเอียด 60 หลักได้ 0 พอดีทุกมุม; ข้อมูลไม่ใช่ต้นเหตุ
- ระดับ: ยังไม่เขียน Result; C_T022 คงที่ L0; รอผู้เขียนตัดสินว่าจะบันทึก FAILED ตามนี้ หรือแก้วิธีคำนวณเป็นการ์ดฉบับใหม่แล้วรันใหม่

## 2026-11-18 — T022 rerun under amendment 1: PASS
- ทำ: รัน T022 ใหม่หลังผู้เขียนอนุมัติการแก้ครั้งที่ 1 (commit 8122948aa: ค่าโมเดลคำนวณด้วย 60 หลัก)
- ผล: PASS: ค่าโมเดล P_MM = P_KT = 0; Michelson–Morley z = 0.50, Kennedy–Thorndike z = 1.30; แบบกาลิเลโอและแบบหดตัวอย่างเดียวถูกตัดทิ้งด้วย Kennedy–Thorndike (z ราว 1e7)
- ระดับ: C_T022 ยังเป็น L0 รอผู้เขียนอนุมัติ L2; ผลรันแรกที่ตกยังอยู่ในบันทึกข้างบน
- ถัดไป: ผู้เขียนอนุมัติ L2 แล้วบันทึก Result; จากนั้น W4
- 2026-11-18: ผู้เขียนอนุมัติ L2; บันทึก R_T022_MICHELSON_MORLEY_KENNEDY_THORNDIKE และ C_T022 → L2_CONFRONTED

## 2026-11-18 — Core alignment W4: o2
- ทำ: ตรวจ 90 ไฟล์ใน 02_equations/o2 (QFT อุณหภูมิจำกัดของสนาม χ ที่ทำไว้สำหรับสายฮีเลียมของ Topic 13)
- ผล: B 15 (SK/KMS, entropy production และ no-go ที่ derive จาก action ของ χ), C 74 (เครื่องมือเฉพาะสายฮีเลียมที่ T015 ตก), D 1
- พบ: ไฟล์ป้าย B เป็นวัตถุดิบของ derivation ชั้น 2 ที่ยังขาด; ไม่มี claim ใดใช้โฟลเดอร์นี้
- ระดับ: ไม่เปลี่ยน claim ใด; ไม่ย้ายไฟล์
- ถัดไป: W5 03_lanes/thermal และ topic13_support

## 2026-11-18 — Core alignment W5: thermal and topic13_support
- ทำ: ตรวจ 119 ไฟล์ใน 03_lanes/thermal และ topic13_support
- ผล: C 117 (สะพานความร้อนและบันทึกงานของ Topic 13 ที่ไม่ได้ derive จาก action แม่), D 2; ไม่มี claim ใดใช้
- ระดับ: ไม่เปลี่ยน claim ใด; ไม่ย้ายไฟล์ (topic อ้างถึง 90 ไฟล์)
- ถัดไป: รอบวิจัย SFI (scaling laws) แล้ว W6

## 2026-11-18 — SFI scaling theory against UET layer 3
- ทำ: อ่าน West–Brown–Enquist 1997 (ผ่านบทความทบทวน), Savage et al. 2008, Saavedra et al. 2025 และ Bettencourt et al. 2007 แล้วเพิ่ม P10–P12 ใน SYNTHESIS_AUDIT ส่วนที่ 6
- ผล [อนุมาน]: ต่อ metabolic scaling กับ N = b·τ ได้อัตราการเกิดต่อพื้นที่ ∝ M^−1 (Damuth) หรือ M^−5/4 (ระดับชุมชน); ทั้งสองไม่ใช่ข้อทำนายเฉพาะของ UET
- พบ: metabolic theory แบบง่ายก็ทำนาย LEP คงที่ ความต่างนก/สัตว์เลี้ยงลูกด้วยนมที่ทำให้ T018 ตกจึงขัดกับทฤษฎีนั้นด้วย
- ระดับ: ไม่เปลี่ยน claim ใด
- ถัดไป: ผู้เขียนเลือกหนึ่งในสามขั้นที่เสนอ; จากนั้น W6

## 2026-11-18 — Layer 3 against Saavedra et al. 2025 (SFI), term by term
- ทำ: uet_layer3_lv_map.py ลดรูปโมเดลชั้น 3 (ทรัพยากรร่วมหนึ่งชนิด) เป็น Lotka–Volterra เมื่อทรัพยากรปรับตัวเร็วและถูกดึงน้อย; physics test 27 ข้อ
- ผล: a_ij = (a_j F_j)/(a_i F_i), r_i = a_i S/δ − 1/τ_i; ถ้า F ∝ M, P ∝ M^{3/4}, a ∝ M^{−1/4} จะได้ Eq. (14) ของ Saavedra et al. พอดี; ช่องว่างกับโมเดลเต็ม 4–5e-4 ที่ ε = 0.04 และลดเป็นเส้นตรงตาม ε
- ต่างกัน: ทรัพยากรชนิดเดียวให้ผู้ชนะคนเดียว (เมทริกซ์อันดับ 1) และ UET ได้อัตราตายจาก P/F
- ระดับ: C_L3_LV_MAP → L1_CONSISTENT (derivation ไม่ใช้ข้อมูล)
- ถัดไป: W6

## 2026-11-18 — Species-level reserve and T023 draft (bats)
- ทำ: บันทึกคำผู้เขียนใน AUTHOR_PROPOSITION (ระบบอาจบริหารทรัพยากรเพื่อสายพันธุ์ ไม่ใช่ตัวเอง; พฤติกรรมอาจมาจากวัตถุอื่น); ตรวจแหล่ง: Austad & Fischer 1991, Brunet-Rossinni & Austad 2004, Wilkinson & South 2002, Matsuda & Makino 2024, Ikemoto et al. 2020
- ร่าง T023: ถ้าการบินลดการตายจากสิ่งแวดล้อมแล้วกำหนดทุนต่อกรัม ค้างคาวต้องอยู่กับนก (d_bat > 0.18 และ |d_bat − d_bird| ≤ 0.25); ข้อมูลเดียวกับ T018 (ค้างคาว 24 ชนิด); ยังไม่ได้คำนวณ LEP ของค้างคาว
- เปิดเผย: ไม่ blind; ค้างคาวจำศีลทำให้ LEP จากอัตราพักสูงเกินจริง เอียงไปทาง PASS
- ระดับ: C_T023_FLIGHT_LIFETIME_ENERGY → L0_SPECULATIVE รอผู้เขียนอนุมัติ

## 2026-11-18 — T023 run: INCONCLUSIVE (bats between mammals and birds)
- ทำ: รัน T023 ตามการ์ดที่อนุมัติ (commit c2c4e9413)
- ผล: ค้างคาวสูงกว่าสัตว์เลี้ยงลูกด้วยนมอื่น d_bat = 0.29 (1.96 เท่า, ช่วง 0.19–0.40) ผ่านเงื่อนไขแรก; แต่ต่ำกว่านก Δ = −0.17 (ช่วง −0.28 ถึง −0.07) ซึ่งไม่อยู่ใน ±0.25 ทั้งช่วงและไม่หลุดทั้งช่วง จึงเป็น INCONCLUSIVE ตามกฎ
- ไม่ใช้ตัดสิน: ข้อมูลในที่เลี้ยง d_bat = 0.32 (12 ชนิด); นกที่บินไม่ได้ 2 ชนิดอยู่ต่ำกว่านกที่บินได้ 0.27 และ 0.38
- ความหมาย: การบินอธิบายได้ราว 60% ของส่วนเกินของนก (0.29 จาก 0.46); ช่วงของ Δ ไม่รวม 0 จึงมีส่วนที่การบินอธิบายไม่ได้ ทั้งที่การจำศีลของค้างคาวเอียงไปทาง PASS
- ระดับ: C_T023 ยังเป็น L0 รอผู้เขียนตัดสินเรื่อง L2
- 2026-11-18: ผู้เขียนอนุมัติ L2; บันทึก R_T023_FLIGHT_LIFETIME_ENERGY (INCONCLUSIVE) และ C_T023 → L2_CONFRONTED

## 2026-11-18 — Core alignment W6: 01_contracts, 04_proofs, 99_review
- ทำ: ตรวจ 41 ไฟล์ใน 01_contracts, 04_proofs และ 99_review
- ผล: A 4 (แหล่งตัวเลขของ T001 และการตรวจกับวารสาร), B 3 (spec ของสนาม response, EOS ของ χ และหลักการชั้น 3), C 32 (spec ของ lane C, สรุป gate เก่า, uet_parameters, Proof_00), D 2
- ระดับ: ไม่เปลี่ยน claim ใด; ไม่ย้ายไฟล์ (contract ล็อก 4 ฉบับ, topic import uet_parameters 93 ไฟล์)
- ถัดไป: W7 05_tests รวมการซ่อม CI ของ contract เก่า

## 2026-11-18 — Core alignment W7: 05_tests labels and the CI cause
- ทำ: ติดป้าย 572 ไฟล์ใน 05_tests ตามโมดูลที่ test import หรือสิ่งที่มันอ่าน
- ผล: A 46 (physics test 36 ไฟล์ และ regression ของ action แม่), B 32 (O(2) SK/KMS และ no-go), C 491 (Topic 13, lane C, gate และ migration เก่า), D 3
- พบ: CI แดงเพราะ contract 20 ฉบับล็อก hash ของสคริปต์ 26 ไฟล์ที่ถูกแก้ path ตอนย้ายไป root (14–15 พ.ย.); ผลคำนวณที่เทียบได้ 8 ตัวเหมือนเดิม
- ระดับ: ไม่เปลี่ยน claim ใด; ยังไม่ซ่อม hash รอเจ้าของอนุมัติตาม AGENTS §6.3

## 2026-11-18 — W7 repair: refreshed stale hashes after the root move (owner approved)
- ทำ: คำนวณ sha256 ใหม่ใน contract 20 ฉบับของ Topic 0.13 (identity 55 ค่า และ baseline 1 ค่า) โดยไม่แก้ path, manifest ของ BaTiO3 (ไฟล์ immutable 15, input 2, payload 2) และสร้าง artifact ใหม่ 11 ไฟล์ใน Topic 0.13 และ 18 ไฟล์ใน core/07_artifacts (curved 3+1 และ phase field)
- ตรวจ: ส่วนที่เปลี่ยนใน artifact มีแค่ hash, เวลาที่สร้าง และ path ที่ producer เขียนเอง ไม่มีตัวเลขผลใดเปลี่ยน
- ผล: completeness audit 0 error (เดิม 43), audit tests 80 ข้อผ่าน, producer ของ Topic 0.13 ผ่าน --check ทั้ง 11 ตัว; test ของ core ล้มจาก 16 เหลือ 11 ไฟล์
- ยังค้าง: test ป้าย C ใน core ยังล้ม 11 ไฟล์ (สคริปต์ Topic 13 7 ตัวยัง import docs.core จึงรันไม่ได้, test 3 ข้อต้องใช้ข้อมูล raw ส่วนตัว, test Noether ขัดกับ pin ของ BaTiO3) และ test ใน topics/0.13 ล้ม 53 ข้อเพราะยังคาดหวังข้อความ path แบบ docs/core

## 2026-11-18 — Core alignment W8: 07_artifacts labels and archived failing tests
- ทำ: ติดป้าย 617 ไฟล์ใน 07_artifacts: A 7 (artifact ที่ regression ของ action แม่อ่าน), C 610 (Topic 13, gate และ migration เก่า); ไม่มี record วิจัยปัจจุบันอ้าง 07_artifacts
- ทำ: ตามที่เจ้าของตัดสิน ย้าย test ป้าย C ที่ยังล้ม 56 ไฟล์เข้าคลัง (core 12 ไฟล์ไป core/08_history/archived_tests, Topic 0.13 44 ไฟล์ไป topics/0.13_Thermodynamic_Bridge/Archive/tests) โดยเติม archived_ หน้าชื่อและไม่แก้เนื้อหา
- ผล: test ของ core ผ่านทั้งหมด (เดิมล้ม 16 ไฟล์), Topic 0.13 562 ผ่าน 0 ล้ม, completeness audit 0 error, audit tests 80 ผ่าน, runner tests 69 ผ่าน
- หมายเหตุ: ไฟล์ Topic 0.13 ที่เก็บมี test ผ่านอยู่ 791 ข้อซึ่งถูกเก็บไปด้วย

## 2026-11-18 — Core alignment W9: governance, data and history
- ทำ: ติดป้าย 564 ไฟล์ใน 00_governance, 06_data และ 08_history
- ผล: A 47 (contract 44 ฉบับของ Test Card และ formal check ปัจจุบัน), C 362 (สำเนา shim, บันทึก migration, log เก่า, source package เก่า), D 155 (redirect stub และ alias registry ที่ import ยังต้องใช้)
- ระดับ: ไม่เปลี่ยน claim ใด; ไม่ย้ายไฟล์ (contract ต้องอยู่ที่เดิมเพราะ CI audit อ่าน)
- ถัดไป: W10 เอกสารหน้า core และเพิ่มไฟล์ใหม่ที่ inventory ไม่ได้นับ

## 2026-11-18 — CI follow-up on PR #64
- ผล CI รอบแรก: Topic 0.13, calculation-audit-tests และ runner ผ่าน; topic 0.10 ล้ม; core-tests, physics-tests และ calculation-completeness ขึ้น INCOMPLETE
- แก้: physics test ของชั้น 3 ที่เคยข้าม 1 กรณี ตอนนี้สุ่มใหม่แบบกำหนดได้แทนการข้าม (อัปเดต hash ใน contract l3 และ t002); pattern ของ calculation-completeness ใน runner ไม่เคยตรงกับ output จริงที่มีช่องว่าง จึงแก้ให้รับช่องว่าง
- เก็บเข้าคลัง: test ของ topic 0.10 ที่ล้ม 18 ไฟล์ (สาย O(2) ฮีเลียม ป้าย C, hash ต้นทางเก่าจากก่อนย้ายโฟลเดอร์) ไปที่ topics/0.10_Fluid_Dynamics_Chaos/Archive/tests
- ค้าง (โครงสร้าง): ถ้า PR แก้ core runner จะรันทุก topic และนับ 34 topic ที่ไม่มี test เป็น coverage gap ทำให้ exit 2 เสมอ ต้องให้เจ้าของตัดสินกติกา

## 2026-11-18 — Runner rule: topics without a suite are advisory (owner decision)
- ทำ: แก้ topics/run_all_tests.py ให้ topic ที่ไม่มีชุด test หรือมีแค่ชุดจำกัดถูกรายงานเป็น ADVISORY และไม่ทำให้ exit code เป็น 2 ส่วน gap อื่น (checker หาย, collect ไม่ได้, change ที่จับคู่ไม่ได้) ยังทำให้ล้มเหมือนเดิม และถ้าไม่มีชุดไหนได้รันเลยก็ยังขึ้น incomplete
- ตรวจ: runner tests 70 ผ่าน (เพิ่ม test ที่แยก advisory กับ blocking)

## 2026-11-18 — Core alignment W10: core docs and register complete
- ทำ: เขียน core/README.md และ core/AGENTS.md ใหม่ (README เดิมเก็บไว้ที่ 08_history/README_LEGACY_2026-11-14.md), อัปเดต CORE_MAP เพิ่ม T021–T023 และชั้น 3 = Lotka–Volterra, เพิ่มไฟล์ใหม่ 14 แถวในทะเบียน
- ผล: ทะเบียนครบทุกไฟล์ใน core 2,156 ไฟล์: A 189, B 51, C 1,737, D 179; ไม่มีแถวที่ยังไม่ตัดสิน
- ถัดไป: ย้ายไฟล์ป้าย C ที่ไม่มี contract ล็อกและไม่มีใคร import เข้าคลัง; ขั้น 3 derive ชั้น 2 จาก action

## 2026-11-18 — Stage 3 wave L2-1: layer 2 from the parent action
- คำถาม: ถ้าให้สนามสสาร χ เป็นแหล่งความร้อน action แม่จะให้ φ มีแรงเสียดทานและ noise ที่เป็นไปตาม KMS เองไหม และแรงเสียดทานมีค่าเท่าไร
- ผล: ได้ (one loop, χ อิสระ) Π> = e^{ω/T}Π< ถึง 1e-9; ที่ T → 0 ได้อัตราสลาย φ → χχ ตามตำรา; γ(q,T) = Nσ²n(√(q²/4+M_χ²))/(16πq), σ = h√ε/(Z√k) อ่านจากโค้ด action เอง
- ความหมาย: γ ของชั้น 2 ไม่ใช่พารามิเตอร์อิสระแล้ว; โหมดสม่ำเสมอที่ต่ำกว่า 2M_χ ไม่สลายที่ลำดับนี้; ทฤษฎีใกล้สุดคือ Feynman–Vernon/Caldeira–Leggett และ warm inflation จึงไม่ใช่ข้อทำนายเฉพาะของ UET
- ระดับ: C_L2_FROM_ACTION → L1_CONSISTENT (agent ลงทะเบียน L1 ได้)
- ถัดไป: entropy production และ F ของชั้น 2 ในหน่วยจริงจาก γ นี้; แล้วการ์ด SFI

## 2026-11-18 — Archive move of C files: checked, not done
- ทำ: ไล่การอ้างอิงจากไฟล์ที่ยังใช้อยู่ทั้งหมด (A, B, D, topics, script) เพื่อหาไฟล์ป้าย C ที่ย้ายได้โดยไม่มีอะไรพัง
- ผล: ย้ายได้ 2 จาก 1,420 ไฟล์ เพราะ audit script 725 ไฟล์และไฟล์ topic 374 ไฟล์อ้างถึงไฟล์ C
- ข้อสรุป: ไม่ย้าย ป้ายในทะเบียนพอแล้ว การย้ายจริงต้องรอเก็บ audit script เก่าและย้าย topic ออกจาก engine เก่า (ขั้น 4)

## 2026-11-18 — Stage 3 wave L2-2: layer 2 second law from the action
- คำถาม: จาก spectral function ที่ derive จาก action กฎข้อ 2 และสายโซ่ กำลังเผา → entropy → บิต ของชั้น 2 ตามมาเองไหม
- ผล: ได้ ρ > 0 ทุกจุดที่ตรวจ, ความร้อนไหลจากร้อนไปเย็น, การผลิต entropy ≥ 0 และเป็นกำลังสองของ ΔT ใกล้สมดุล, โหมด coherent เผาด้วย P = ΓE
- ความหมาย: ชั้น 2 ช่องทาง portal ครบทั้งแรงเสียดทาน noise และกฎข้อ 2 จาก action; ทฤษฎีใกล้สุดคือ Kubo, detailed balance และ Landauer จึงไม่ใช่ของเฉพาะ UET
- ระดับ: C_L2_SECOND_LAW → L1_CONSISTENT
- ถัดไป: ใส่ค่าในหน่วยจริงต้องมีระบบจริงที่ระบุ φ และ χ ได้ ซึ่งยังไม่มี

## 2026-11-18 — T024 run: FAILED for Bettencourt (beta = 1.27)
- ทำ: รัน T024 ตามการ์ดที่ผู้เขียนอนุมัติ (commit 7b4f98580)
- ผล: ความชัน log Δt บน log N = −1.43 (95%: −2.14 ถึง −0.72) ไม่มี −0.27 แต่มี −1 จึงเข้ากับ Kremer (1993) ไม่ใช่ Bettencourt (2007); ชุดตระกูลแรก (ไม่ใช้ตัดสิน) −1.30 (−2.31 ถึง −0.28)
- ข้อควรระวัง: ช่วงห่างสมัยโบราณสองช่วงมีน้ำหนักมาก; ขอบเขตคือแสงสว่างกับประชากรโลก ไม่ได้ทดสอบ urban scaling ในเมือง
- ระดับ: C_T024 ยังเป็น L0 รอผู้เขียนตัดสินเรื่องบันทึกผล FAILED ที่ L2
- 2026-11-18: ผู้เขียนอนุมัติให้บันทึกผล; R_T024_INNOVATION_INTERVAL (FAIL) และ C_T024 → FAILED; ข้ออ้างรวม 48 ข้อ (L1 27, L2 18, FAILED 3)

## 2026-11-19 — Layer 3 rates from the action (C_L3_FROM_ACTION, L1)
- ทำ: `03_lanes/persistence/uet_layer3_from_action.py` ใช้ spectral function one loop ตัวเดียวกับชั้น 2 แต่ให้ χ มีการกระจายแบบใดก็ได้
- ผล: อัตราการตาย 1/τ = อัตราหน่วงชั้น 2; อัตราการจับ a = −ρ_stream/(2w) เป็นเชิงเส้นใน R แบบตรง; แหล่งที่เท่ากันทุกทิศหน่วงได้อย่างเดียว; กระแสที่ไหลด้วย v ป้อนเฉพาะ w < vq; R* ต่ำสุดชนะ
- ตรวจ: 36 physics tests (ลิมิตชั้น 2, Lorentz boost ทางอิสระ, bump กลับด้าน, Cherenkov, ความเป็นเชิงเส้น, การคัดเลือก)
- ยังไม่ได้: S, δ และชุดโหมด; กลไกกระแสไหลเป็นช่องที่ AI เลือก ใกล้ laser rate equations / beam-plasma; ไม่ใช่สิ่งเฉพาะของ UET

## 2026-11-19 — Layer 3 pool loss and supply threshold (C_L3_SUPPLY, L1)
- ทำ: `03_lanes/persistence/uet_layer3_supply.py` อ่าน λ/Z² จาก action แล้วคำนวณอัตราที่กระแส χ ถูกชนออก δ = n_sink⟨σv⟩
- ผล: δ มาจาก action; S ไม่ได้มา (ถ้ามีแต่สนามของ action, S = 0 และทุกโหมดตาย); อยู่รอดได้เมื่อขอบเขตเติม S > S* = δR*ₘᵢₙ
- ตรวจ: 13 physics tests (ค่า λ จาก action, ตาราง amplitude, ลิมิตไม่สัมพัทธ์ order T/M, ความหนาแน่น Bose → Boltzmann, เกณฑ์ S*)
- ข้อจำกัด: tree level, ใช้โมเมนตัมแบบ Boltzmann, การชนหนึ่งครั้ง = ออกจากกระแส; ใกล้ beam attenuation / chemostat / pump threshold ของเลเซอร์

## 2026-11-19 — Noether coverage of the parent action (C_NOETHER_COVERAGE, L1)
- ทำ: `03_lanes/symmetry/uet_noether.py` ตรวจปริมาณอนุรักษ์ของ symmetry ทุกตัวใน action: O(2), diffeomorphism, การเลื่อน และ boost
- ผล: ประจุ O(2) อนุรักษ์แม้มี portal; identity ของ diffeomorphism (Bianchi I) รักษา constraint ของพลังงานรวม; บน lattice ประจุ O(2) คงที่ถึง 2e-15 ส่วน E, P และประจุ boost K ลู่เข้าอันดับ 2.00
- ตัวควบคุมเชิงลบ: ทำลาย reparametrization แล้ว identity พัง; ให้ φ มี light cone ต่างไป K ไม่อนุรักษ์ (drift 0.57)
- เพิ่ม: โมเมนตัมเชิงมุมบน lattice 2+1 ลู่เข้าอันดับ 1.99
- เพิ่ม: generalized Bianchi identity ∇^μE_μν = −κ(E_φ∂_νφ + ΣE_A∂_νχ_A) ถือใน metric ที่ขึ้นกับ t, x และมี g_tx ที่ 20 จุด (rel < 1e-10)
- เพิ่ม: identity เดียวกันถือใน metric เต็มรูปที่ทั้ง 10 พจน์ไม่เป็นศูนย์และขึ้นกับครบ 4 พิกัด ที่ 20 จุด (geometry คำนวณด้วย mpmath และตรวจเทียบ sympy แล้ว)
- ขอบเขต: metric แบบพหุนามดีกรีต่ำรอบจุดสุ่ม; ไม่ใช่สิ่งเฉพาะของ UET

## 2026-11-19 — T025: T023 with a phylogenetic correction (INCONCLUSIVE)
- ทำ: PGLS แบบ Brownian motion บนต้นไม้ TimeTree 5 (เก็บในเครื่อง) วางได้ 285 จาก 298 ชนิด (ค้างคาว 23)
- ผล: d_bat = 0.235 (95% −0.315 ถึง 0.784), Δ = −0.198 (95% −2.07 ถึง 1.67) → ยังสรุปไม่ได้ ตามเกณฑ์ที่อนุมัติก่อนรัน
- เทียบ: OLS บนชุดเดียวกันได้ช่วงแคบ (d_bat 0.187–0.394) เหมือน T023; Pagel's λ = 0.80 (ไม่ใช้ตัดสิน) ให้ d_bat 0.004–0.470
- ความหมาย: ค่ากลางใกล้เดิม แต่นกและค้างคาวต่างเป็นกลุ่มสายพันธุ์เดียว ข้อมูลชุดนี้จึงแยกสมมติฐานไม่ได้เมื่อคิดสายวิวัฒนาการ
- ไม่ใช่สิ่งเฉพาะของ UET (ใกล้ disposable soma); ต้นไม้เผยแพร่ไม่ได้ตามเงื่อนไข TimeTree

## 2026-11-19 — แหล่งเติม S ในระบบจริง: chemostat (C_L3_SUPPLY_CHEMOSTAT, L1)
- ทำ: `03_lanes/persistence/uet_layer3_supply_chemostat.py` จับคู่สมการ chemostat กับสมการ pool ของชั้น 3 ทีละพจน์
- ผล: S = D·S0, δ = D, 1/τ = D, a_iR → μ_i(R), F_i → 1/Y_i; ผู้ทดลองเป็นคนตั้ง S จึงไม่ใช่ค่าที่ไม่รู้อีกต่อไป
- ผล: เกณฑ์ S* = δR*ₘᵢₙ ถือกับการดูดซึมแบบ Monod (20 ชุดสุ่ม ทั้งสองฝั่งเกณฑ์) และ n* = Y(S0 − R*) (rel < 1e-6); กรณีเส้นตรงตรงกับ integrator ของชั้น 3 จาก action
- ตัวเลข: ไดอะตอมของ Tilman ที่ D = 0.25/วัน: S* = 0.0033 (Asterionella, P), 0.48 (Asterionella, Si), 0.051 (Cyclotella, P), 0.14 (Cyclotella, Si) µM/วัน
- ไม่ใช่สิ่งเฉพาะของ UET (ทฤษฎี chemostat ของ Monod และกฎ R* ของ Tilman)

## 2026-11-19 — ร่องรอยป้อนกลับในชั้น 3 (C_L3_TRACE_FEEDBACK, L1)
- ผู้เขียน: ร่องรอยป้อนกลับโดยเปลี่ยนสภาพแวดล้อมของระบบที่มาทีหลัง ไม่ใช่แรง (บันทึกใน AUTHOR_PROPOSITION.md §4)
- ทำ: `03_lanes/persistence/uet_layer3_trace_feedback.py` ร่องรอย E เขียนตามทรัพยากรที่ใช้ (w) จางที่ κ และเปลี่ยนอัตราจับ a_i(E) = a_i0(1 + β_iE) (รูปนี้ AI เลือก)
- ผล: ผู้ชนะสลับที่ S_c = δR*₁ + κ(R*₂(0)/R*₁ − 1)/(wβ₂); ระหว่าง S_b ถึง S_c ผลขึ้นกับประวัติของ supply (hysteresis); ระบบรุ่นหลังอาจต้องมีผู้บุกเบิก
- ตัวควบคุม: β = 0 กลับเป็นชั้น 3 เดิมพอดี (R* ต่ำสุดชนะ ไม่ขึ้นกับ supply หรือประวัติ)
- ใกล้ niche construction, facilitation และ alternative stable states; จะเป็นของ UET จริงถ้า w ผูกกับพลังงานที่ใช้ (บิตต่อจูล) ซึ่งยังไม่ได้ทดสอบ

## 2026-11-19 — ร่องรอยในระบบจริง: ยีสต์กินซูโครส (C_L3_TRACE_YEAST, L1)
- ทำ: `03_lanes/persistence/uet_layer3_trace_yeast.py` กลูโคสที่ invertase ปล่อยออกนอกเซลล์คือร่องรอยที่ใช้ร่วมกัน
- ข้อมูล: จลนศาสตร์ invertase (Koschwanez et al. 2011) และค่าการเติบโตของ Dai et al. 2012 ลงทะเบียนเป็น YEAST_SUCROSE_PARAMETERS
- ผล: จุดพลิก N_c = 276 เซลล์/µl ที่ Dai fit ไว้ ตรงกับกลูโคสร่วม G* ≈ 1.6 mM (0.028%) เป็นค่าขอบบน
- ทำนาย: การวัดอัตราโตของยีสต์เทียบความเข้มข้นกลูโคสแยกต่างหาก ต้องเห็นการกระโดดจาก ~0.32 เป็น ~0.47 /ชม. ใกล้หรือต่ำกว่า 1.6 mM
- ยังไม่ได้เทียบข้อมูล ต้องมี Test Card; ไม่ใช่สิ่งเฉพาะของ UET (ใกล้แบบจำลอง public goods ของ Gore 2009)

## 2026-11-19 — T026 run: switch glucose of yeast (INCONCLUSIVE)
- การ์ดอนุมัติและ commit ก่อนเปิดข้อมูล (22f6d95c3); ข้อมูลเทียบคือ Gore et al. 2009 Supplementary Figure 10 อ่านค่าจากรูปหลังอนุมัติ
- ผล: อัตราโตเฉลี่ยในรูปสูงสุด 0.26 /ชม. ที่กลูโคส 0.03% ไม่ถึงเกณฑ์ 0.457 /ชม. → ยังสรุปไม่ได้ ตามกฎที่ตั้งไว้ก่อนรัน
- สาเหตุ: รูปนี้รายงานอัตราโตเฉลี่ย 23 ชม. ไม่ใช่อัตรา exponential ที่ใช้ในเกณฑ์ (ควรเลือกข้อมูลให้ตรงนิยามก่อนร่างการ์ด)
- ข้อมูลประกอบที่ไม่ใช้ตัดสิน: Supp. Fig. 2a อัตรา exponential ที่กลูโคส 0.005% (0.28 mM) ราว 0.33–0.37 และที่ 2% ราว 0.42–0.46 /ชม. ซึ่งเอียงไปทางที่ต้องใช้กลูโคสสูงกว่า 1.6 mM
- ε ≈ 0.01 ตรวจกับ Supp. Fig. 3 แล้วตรงกัน

## 2026-11-20 — T027 run: switch glucose of yeast, exponential rates (FAILED)
- การ์ดอนุมัติและ commit ก่อนเปิดข้อมูล (cbc52d6ac); ข้อมูลเทียบคือ Youk และ van Oudenaarden 2009 Figure 1 (wild-type CEN.PK2-1C, อัตรา exponential)
- ผล: อัตราโตถึง 0.968 ของค่าสูงสุด (0.59 /ชม.) ที่กลูโคส ≈ 16 mM (ช่วง 15.4–17.3 mM) สูงกว่าคำทำนาย 1.56 mM ราว 10 เท่า และเกินเกณฑ์ตก 4.7 mM ทั้งช่วง → ไม่ผ่าน
- ความหมาย: แบบจำลองร่องรอยแบบผสมทั่วถึง (กลูโคสร่วมสะสมในอาหารทั้งจาน) อธิบายจุดพลิกของยีสต์ไม่ได้ ตรงกับที่ T026 Fig. 2a เอียงไว้
- ทางเลือกที่ยังไม่ได้ทดสอบ: กลูโคสกระจุกรอบผิวเซลล์ (Gore 2009 Supp. Fig. 4) ต้องเป็นสมมติฐานใหม่และการ์ดใหม่
- ไม่กระทบ C_L3_TRACE_FEEDBACK (L1) ซึ่งเป็นแบบจำลองทั่วไป แต่การนำมาใช้กับยีสต์แบบนี้ตก

## 2026-11-20 — T028 run: does selection raise the readable fraction r? (INCONCLUSIVE)
- การ์ดอนุมัติและ commit ก่อนเปิดตาราง Ne (9e9c36843); ข้อมูลคือ Lynch & Marinov 2015 (ต้นทุนพลังงานต่อการแบ่งตัว) และ Sung et al. 2012 Table S8 (Ne)
- r ต่อสปีชีส์: E. coli 2.1e-5, B. subtilis 3.2e-6, C. reinhardtii 1.9e-6, S. pombe 4.1e-7, S. cerevisiae 3.4e-7
- ผล: มีสปีชีส์ที่อยู่ในทั้งสองตารางแค่ 5 ชนิด (เกณฑ์ต้อง ≥ 8) และช่วง 95% ของความชัน b_Ne คือ −0.62 ถึง 2.29 (ค่ากลาง +0.83) → ยังสรุปไม่ได้
- ทิศทางค่ากลางเป็นบวกตามที่สมมติฐานคาด แต่ข้อมูลไม่พอ และ drift-barrier ก็ทำนายทิศเดียวกัน

## 2026-11-24 — What w(a) does the parent action allow on an FRW background? (wave C1)
ทำ: derive สมการ Friedmann + สนาม ψ จาก action (ตรวจด้วย sympy minisuperspace), RK4, สแกน ξ_c, ψ_i, m/H0 พร้อมเงื่อนไข Cassini, LLR, T001
ผล: ψ=0 คือ ΛCDM; ξ_c=0 ได้ w ≥ −1 เสมอ, wa/(1+w0) ≈ −1.45 ที่ m=H0; ξ_c>0 ยอมให้ช่วง phantom ในอดีต 1+w ถึง −0.086 (บน grid) จบที่ z≈1.5–2.2 และ w0 ≥ −1 ทุกกรณีที่ผ่านเงื่อนไข
ระดับ: C_C1_FRW_DARK_ENERGY → L1_CONSISTENT; ไม่ UET-distinct (thawing/extended quintessence); ยังไม่เทียบ BAO/SN
ถัดไป: ร่าง Test Card เทียบ w(a) กับข้อมูล BAO + supernova (ต้องให้ผู้เขียนอนุมัติก่อนเปิดข้อมูล)
commit: d07d30813 (code) + this commit (records)

## 2026-12-13 Dark-matter note addendum 15: clocks do not beat T051 for route B in the open window
- Conversion d_X = sqrt(2) q_X beta_s (kappa = 1/(sqrt2 Mbar)); at beta_s <= 8.8e-6: |d_mu| <= 8.7e-6, |d_e| <= 1.2-1.5e-7.
- 2312.13723 Fig. 2 (by eye, +-0.5 dex): Yb+/Cs near |d_eff| ~ 1e-4 at 1e-20 eV, weaker above; about 10x above route B's cap. Addendum 1's "~1e-17, clocks win below 1e-18 eV" guess withdrawn. Not UET-distinct.

## 2026-12-13 Dark-matter note addendum 16: route B's mass shift at BBN is invisible for dark-matter psi
- Field: 2402.08626 bounds dv/v at BBN to ~0.01 (PDG helium 2 sigma: -0.001 to 0.008), with Lambda_QCD ~ v^(2/9) as in NP1.
- BG3 psi_pre/Mbar 0.055-0.0055 (1e-22 to 1e-18 eV) times the T051 cap gives dln s_BBN <= 4.9e-7 to 4.9e-8, at least 2000x inside. BBN sees route A only through xi_c. Not UET-distinct.

## 2026-12-20 ST1: exact time step for the store law
- Question: which step keeps stores non-negative, the shared total exact and death times right at any step size (owner: equations strong enough for efficient simulation).
- Intake g F, burn b F^m (AI choice): u = F^(1-m) makes each member linear, so one step of any size is exact; m < 1 below F* = (b/g)^(1/(1-m)) empties at t_d = ln(u*/(u* - u0))/((1-m) g).
- Sharing step exact (total and sign kept); Strang splitting second order (4 grids). Patankar step (field) removes dying members late: 134 % at dt 0.5, 0.38 % at 0.001.
- C_ST1_STORE_STEP at L1; not UET-distinct (Bernoulli ODE, von Bertalanffy, Allee, MPRK). Commit 9e3629bd1 (code).

## 2026-12-21 JM1: enough in total, but it does not arrive (statement 4 of UET_THEORY.md)
- Question: the author's 'jammed' = the total store is enough but does not reach those who need it. What does the store law say?
- The threshold must hold for every part, not only the whole; a starving part has at most t_A = F_A/(P_A - S_A - K_in(A)) left, even while the total grows.
- Without an obstacle: a path clogs after a push past its threshold; members hold back; old news breaks a row when slope x age > 1/2 (one store alone: pi/2).
- C_JAM_PART_THRESHOLD at L1; every piece known (Gale, Helbing, Newell, El Kaissi); not UET-distinct, no data. Commit a8066686f (code).

## 2026-12-21 VL1: does what we see still mislead when a system is fed? (section 4 of UET_THEORY.md)
- Question: join persistence selection (Lenton 2021) and detection bias (Kipping 2025, one energy budget per system).
- Fed systems on shared food: present ~ 1/P and seen ~ P^(kappa-1) as on one budget, but life 1/h does not know the burn.
- The seen lean to the short-lived iff burn falls with life faster than T^(-1/kappa); remains (kappa 1) are level on one budget, a full count keeps the order.
- C_SEEN_AND_LASTING at L1; elementary steps, nobody found who states the fed case (short search); no data. Commit 375ab2aa7 (code).

## 2026-12-21 Field map: do fed systems that burn more live shorter? (section 4 of UET_THEORY.md corrected)
- Question: is 'life does not know the burn' (C_SEEN_AND_LASTING, fed row) true of real systems? Read only; no card, no data taken in.
- Across species, no: wild mortality roughly follows burn per mass, fast trees die younger. Within one species under experiment (cold mice), yes.
- The fed row is now conditional on h not depending on P/F; if h ~ P/F, life ~ F/P as on one budget. No candidate data set passed all four criteria.
- Open: does burning wear out non-living fed systems too, or only living ones? Map: 03_lanes/persistence/LITERATURE_MAP_SEEN_AND_LASTING_2026-12-21.md

## 2026-12-21 SR1: lives counted in rounds of the own store (statement 3 of UET_THEORY.md)
- Question: the author's 'burns much, lives short' is relative to the own store; does burning wear out only living systems?
- One round without intake at any pace; every further round is intake. Fed: T = 1/(h0 + a P/F), at most 1/a rounds; repair keeps up below the pace r/a.
- Wear needs parts that last from round to round, not life: rechargeable cells wear by rounds, a flame does not.
- C_STORE_ROUNDS at L1; known piece by piece, no data comparison. Commit 4e39ba423 (code).

## 2026-12-21 T057 drafted: do storage and one slow pace give a battery's life at the other paces?
- C_STORE_ROUNDS_BATTERY at L0; Naumann et al. LiFePO4 data, two files, sha256 fixed from the repository's list before any download.
- Forecast from the field's published constants: law within 10 % up to 1C, 1.4 times off at 2C; only-rounds rule 1.4 times off everywhere.
- Criteria: PASS within a factor 1.2, FAIL outside 1.35 for every judged pace. Waits for the author's approval.

## 2026-12-22 T057 run: battery life at five paces from storage and the slowest pace
- PASS by the card's rule, at its edge: q = 1.19, 1.17, 1.20, 0.98, 1.07 (limit 1.2) at 9 % loss; run once (ade317da9).
- Fragile: about one repeat in three would pass; at 3-4 % loss it would fail; middle paces live 17-20 % longer than the law.
- Beats 'only rounds' (1.8 times off) and 'only the clock' (8 times); the field's own form from the same two points does equally well.
- C_STORE_ROUNDS_BATTERY to L1; L2 waits for the author.

## 2026-12-22 T057: author approves L2
- C_STORE_ROUNDS_BATTERY to L2_CONFRONTED by the author in chat; numbers, limits and wording unchanged.
- The PASS stays recorded as fragile; C_STORE_ROUNDS itself stays at L1.
- Next: a second cell type, to see whether the wear per round is constant.

## 2026-12-22 T058 drafted: is the wear per round constant in a second cell type?
- C_STORE_ROUNDS_BATTERY_NMC at L0; Luh and Blank NMC cells at 40 C, 48 cells, archive and MD5 fixed before any download.
- Stricter than T057: mean over loss levels and charge windows, and the outcome must survive redrawing the cells; T057 data would be INCONCLUSIVE under the averaging.
- Made-up cells: a true law passes 73-95 % of the time with quiet cells, 5-18 % with noisy ones; it almost never fails.
- Waits for the author's approval of the card and the 333 MB download.

## 2026-12-22 T058 run: the store-round rule in a second cell chemistry
- PASS by the card's rule: q = 1.10, 1.11, 0.99 (limit 1.2) over losses of 6-11.5 %, every redraw of the cells passes; run once (77e1fb537).
- The average hides opposite misses: 0-100 % window down to 0.78, narrower windows up to 1.24; no window alone would pass.
- On average the middle paces live longer than the law in both chemistries; constant wear per round is a fair average, not exact.
- C_STORE_ROUNDS_BATTERY_NMC to L1; L2 waits for the author.

## 2026-12-22 T058: author approves L2
- C_STORE_ROUNDS_BATTERY_NMC to L2_CONFRONTED by the author in chat; numbers, limits and wording unchanged.
- The claim keeps both halves: within 1.2 averaged over three charge windows, up to 1.3 in a single window; C_STORE_ROUNDS stays at L1.
- Next: why the wear per round depends on the way of use.

## 2026-12-22 WR1: does a round wear by how deep it goes or by where it goes?
- Author's meaning (chat): pace against the own store and how deep each round draws on it, both.
- Damage of a sweep d^s int w dx. Centred windows cannot separate the two; K equal tiles give K^s for any w (C_WEAR_PLACE_OR_DEPTH, L1).
- Seen T058 cells (exploration): 1 : 1.7 : 5.5 for 10-90, 10-100, 0-100 %; one power of depth is out; bottom tenth about 40 times the middle if read as place.
- Next: brief and card on the slid and centred windows of the Naumann LFP set, already on this computer; values not looked at.

## 2026-12-22 T059 drafted: does wear at other depths follow from place and one memory of depth?
- C_WEAR_DEPTH_POWER_LFP at L0; Naumann LFP cells at 40 C, 1C/1C, files already on this computer, hashes equal the published ones.
- Set by three 20 % windows, the 80 % window and stored cells; judged on the 40, 10 and 5 % windows, each on its own.
- Made-up cells: a true law fails at most 8 % of the time; the authors' published fit gives q = 0.89, 1.23, 1.42 and fails 78-88 %. Forecast: FAILED.
- Waits for the author's approval; no capacity value of these windows has been read.

## 2026-12-22 T059 run: FAILED
- q = 0.71, 1.77, 3.24 at 40, 10, 5 % depth; no redraw inside the limit. C_WEAR_DEPTH_POWER_LFP is FAILED.
- Narrow use around half charge loses 9 % in 31-45 days against 121 for the 80 % window, then part of it comes back.
- Cause: 'capacity lost = damage' is wrong for this cell type; much of the loss is store that is present but out of reach (Spingler et al. 2020). The AI missed that paper before drafting.
- The formal relation of WR1 and the store account are not hit. Next question: broken store against stuck store.

## 2026-12-22 SK1: store that is there but stuck
- Author's meaning (chat): stuck store is still the system's, but does not keep it going until it flows to where it is used.
- Flow follows the difference of levels: rising levels heal a spread, flat ones keep it, falling ones widen it (C_STUCK_STORE, L1).
- Usable = capacity minus spread; faster use reaches less; an open path with flat levels carries nothing, a fourth way to jam (JM1).
- A loss that later falls was at least partly stuck. Seen battery data (exploration): at least 15 of 17 points after narrow use, 1.5 of 5 after full use.
- Next: a possible card, loss in 17 charge windows against the voltage curve (Spingler et al. 2020, Fig. 2d); part of its outcome is known.

## 2026-12-22 T060 drafted: stuck store from the levels at the ends of the window
- Ten windows that are only in Fig. 2d of Spingler et al. 2020; two numbers set on the seven windows of T059; predictions fixed in the card.
- Leaving out one seen window at a time: 1.46 points rms, rivals 2.46 or more. A rival world passes in at most 2 %; a smooth place curve in up to 36 %.
- The figure is not opened. Waiting for the author: approval, and permission to download it (1.0 MB, CC BY 4.0).
- A FAIL stops this line (second try after T059).

## 2026-12-22 T060 run: FAILED
- rms miss 1.10 points in ten windows; a straight line in the depth 0.92. C_STUCK_BY_WINDOW_LFP is FAILED.
- In windows of 10 % depth the loss hardly depends on the levels at the ends (6.4-7.7 % for a six-fold range of slopes).
- Hit: the added assumptions (mean slope between the ends, same push everywhere, cell voltage as the level). Not hit: C_STUCK_STORE as a formal relation, stuck against broken store.
- Second failure after T059: the battery line stops (STANDARD 16.4). Next: back to the paper.

## 2026-12-22 FN1: the six statements as one account; first draft of paper 1
- Six premises hold together in one worked case that can be redone by hand; leaving out any one loses a conclusion (C_ONE_ACCOUNT_SIX_PREMISES, L1).
- What stands at age t was fed at least p t - F0; 'closed' holds only up to t = d F/g.
- Found assumed but unsaid: a least store, averages that do not suffice, one sink temperature, parts and not the whole universe.
- Paper: core/PAPER1_FOUNDATION_DRAFT_TH.md (Thai, unread by the author). Finite paths (premise 4) have never met data.
- Next: the author reads the draft and confirms the meaning of open or closed.

## 2026-12-22 Paper 1, draft 2: the references read, and where the least burn comes from
- The author confirmed: open or closed is relative to a span of time.
- The least burn p is how fast the store of the shape would fall if the supply were cut (Horowitz, Zhou, England 2017; checked for two states). It is measurable, not a free number.
- Outside premise 2: rest states, and shapes held by stored motion (Allahverdyan, Khalafyan 2022).
- Result 5 without stores is Gale's theorem itself; only the store and the time left are added. New near neighbours: Ge and Qian; Liverpool et al. 2025.
- Unread: Landauer, Prigogine; abstract only: Simon and Ando, Doolittle (paywall). Next: the author reads the draft.

## 2026-12-22 PW1: the paths of a system are stores too (L1)
- Rule agreed with the author in words after reading the biology notes: used paths are built, idle ones fade, some are kept ready (C_PATHS_ARE_STORES).
- The burn is no longer a function of the store alone: a steady task q times larger costs q^2 at once, q^(2/(1+s)) in the end.
- Each path answers only to its own flow, yet loss plus upkeep never rises. s < 1 keeps all paths, s > 1 one, with a threshold for newcomers.
- Not done: intake limited by supply, signals, overuse, data. T018, T027, T030, T036 stay FAILED. (1 - Tc/Th) now stated for heat only.
- Next: the intake side by the same rule, then a data set not used before.

## 2026-12-23 PW2: the ways in are stores too (L1)
- Same rule as PW1 for intake (C_WAYS_IN_ARE_STORES): c follows the food of the past, not the main store.
- s = 1 is the layer 3 selection law, checked against its own code; s < 1 keeps all ways in, s > 1 has a threshold.
- Best share to build: s at a held food level, s times the escaping part of the food on a pool that can be emptied.
- A system can die after the food is back: it needs a store for the time its way in is rebuilt.
- Not done: handling limit, signals, several foods, data. Next: a field map of organ size against food supply (birds, snakes) before any card.

## 2026-12-23 Field map: organs that follow use; PW2 is too slow for guts
- Rat mucosa down to 0.40 in 8 days is complete after 3 days; PW2 needs at least 22 days on the same food. Frog gut stops shrinking near 0.4 (5 months), PW2 says gone.
- Cause: PW2 stops building when no food passes. Rat mucosa is made at 136 % per day, still 105 % in a fast: paid from the store.
- "Kept ready" was in the rule agreed with the author and was left out of the equation. All numbers are seen: exploration only, no verdict.
- Next: put the upkeep into the equation; then quail gizzards (Starck 1999, numbers not read) if the shape of the data allows.

## 2026-12-23 PW3: paths kept from the store while idle (L1)
- dx/dt = B x^p + k (m - x): one equation for ways in (p = s) and carrying paths (p = -s); m = 0 gives PW2 and PW1 (C_KEPT_PATHS).
- Idle, a path shrinks at k and stops at m. A way in returns slower than it shrank, a carrying path faster; bounds need no free number.
- A paid loser stays, and paid enough it drives out a better way in.
- Keeping is worth most for a famine of a few 1/k and near the limit of intake. "Never zero" was wrong and corrected before the commit.
- m was added after seeing rats and frogs: no evidence. Next: shape of an unread data set (quail gizzards), then a brief.

## 2026-12-23 Which data could decide C_KEPT_PATHS (shape only, digits masked)
- Quail paper is for sale and has no open copy: dropped. Locust gut and two muscle sets are open but cannot decide (forecast dchi2 at most 5, or one point of loss).
- Red knot gizzards could tell the side of the path at 5 % error, and only just rule out one clock for both ways.
- Next: the author opens the free copy of Dekinga et al. 2001; then shape, brief and card, or stop.

## 2026-12-23 T061 drafted: do knot gizzards follow the law of kept paths? (waiting for the author)
- Data: Dekinga et al. 2001, seven changes between hard and soft food, scans every second day. Paper saved by the author; figure not opened.
- Law with one clock k and one exponent p for all phases against one clock both ways, and against a straight change that stops.
- Made-up worlds: passes 100 / 62 % (p = -1, scatter 0.15 / 0.3 g), 65 / 32 % (p = -0.5), 5 % if one clock is true, 0 % if the straight change is.
- Known before: growth is faster than loss (abstract), which favours p < 0; clear breakpoints, which favour the straight change. CONSTRAINT.
- Next: the author approves or refuses the brief and card (C_GIZZARD_CARRYING_PATH, L0).

## 2026-12-23 T061 run: FAILED
- Knot gizzards, seven phases, 53 points: a straight change that stops beats the law of kept paths (score -5.3, limit -4). One clock both ways is not excluded (2.4).
- p = +0.53, -0.47 without group C: the side of the path is not determined.
- Hit: loss in proportion to size, for this organ. Not hit: the balance of the store, C_KEPT_PATHS as mathematics.
- Design: scatter 0.7 g, over twice the forecast. A true law would still fail in 8 to 18 % of made-up worlds: moderate evidence, verdict unchanged.
- Next: no new term on this data; back to paper 1.

## 2026-12-23 Paper 1, draft 3: physics words and four repairs of the logic
- Finance words replaced by physics words in the whole draft, as the author asked on 2026-12-22; UET_THEORY keeps its words for now.
- Sixth premise: only 'seen through burning, kappa > 0' is independent; 'burning leaves entropy' follows from the meaning of P. Draft 2 used kappa = 0 inside the premise it negates.
- 'Lives to t if and only if' now says barring hits; the worked case says that the farm and town are summed without the hermit; the end is reaching the least level.
- Landauer 1961 read in part (4 of 9 pages): he bounds the heat of erasing, not the readable trace; citation moved. Prigogine could not be opened: credited, not cited.
- Next: the author reads draft 3.

## 2026-12-23 Paper 1: the author confirms the six premises; English draft 1
- Author in chat ('ตรงแล้ว'): the six premises of section 2 of draft 3 are what they mean. The rest of the text is not yet confirmed.
- core/PAPER1_FOUNDATION_DRAFT_EN.md follows the Thai draft line by line; the Thai one holds where they differ.
- Abstract corrected in both: four premises come from physics, two (necessary burn, end) are definitions.
- References completed from Crossref and arXiv; the book of Odum 1973 is not visible in the scan and is still missing.
- Next: author name for the paper; the rest of the text read by the author; an outside reader.

## 2026-12-23 Paper 1: author name and the last missing reference
- The author gave the name to print on the paper; it stands on both drafts.
- Odum 1973 is in the Festschrift for von Bertalanffy (Gray and Rizzo, eds.), pp. 361-375: page numbers fit the 15 scanned pages; one other list gives 361-65.
- Next: the author reads sections 3 and 9; then an outside reader.

## 2026-12-23 Paper 1: the author confirms results 1 to 8; result 9 from the author's own idea
- After an explanation in plain words the author says the results are right, 2 and 8 by name, and that the edge of a system must be clear.
- New result 9, the author's idea (what is in balance is not noticed, like breathing, until it is lost), put into A1 by AI: F constant fixes only that in = out, not how much passes; cutting the intake shows it. Two systems at F = 20 with 4 and 1 per day have 5 and 20 days left.
- An immediate consequence of the balance equation, elementary and known; no code, no new claim. Not the same as the cancellation in result 1.
- Next: the author checks result 9 and section 9; then an outside reader.

## 2026-12-23 Correction: the idea of result 9 is older than today's chat
- The author pointed to their own book of the core theory. It already says that balance is not stillness and that nature shows a lost balance through what goes wrong. The entry above credited only today's chat.
- Result 9 now says that it covers the simplest case only: a constant level with a flow behind it.
- Found while reading: the chain at the centre of that book (property, potential, need, outcome, effect as value or conflict, being needed by others) appears nowhere in UET_THEORY, the paper or AUTHOR_PROPOSITION.
- Next: the author decides whether the theory text is rewritten around that chain.

## 2026-12-23 Theory text redrafted around the author's own chain (draft 1, L0 where new)
- core/UET_THEORY_V2_DRAFT_TH.md follows the author's book: property, potential, need, outcome, choice, effect (value or conflict), need of others, return. The old text stays in force until the author accepts it.
- New, by hand: members that each fall short cannot stand by sharing alone; living together must raise outside intake or lower need by the summed shortfall. 20000 random groups: none breaks it.
- New: j needs i when the value from i exceeds what j has left over. Near balance a pair returns by itself iff e12 e21 < k1 k2 (20000 random pairs agree).
- Standard mathematics of ecology; not registered, no tests yet, no data. Differences from the book are listed in section 7.
- Next: the author checks the meanings; then a wave with tests and a field map for steps 6 to 8.

## 2026-12-23 The redraft around the book's chain is withdrawn
- The author refused it: the book is where the thinking came from, written before the research and not physics. Rewriting the theory to look like it would undo the research.
- core/UET_THEORY_V2_DRAFT_TH.md removed (kept in git at ae39dd80c). UET_THEORY draft 18 stands unchanged.
- Its three new rules (value, need of others, return) are dropped with it; nothing was registered.
- What was asked: understand why that way of thinking led to this theory. The book may explain the theory; it does not correct it.

## 2026-12-23 UET_THEORY draft 19: core only; the rest moved to its own file
- On the author's word ('แยกเลย'). UET_THEORY.md keeps the origin of the thinking (confirmed by the author), six statements, main equation, what is seen, gravity, limits, passes and failures.
- UET_THEORY_EXTENSIONS_TH.md holds batteries, wear, paths, organs, causes of jams, the full text on seeing and the comparison with other theories, failures included.
- Words of finance replaced by words of physics; 'ทุน' was the AI's own rendering of 'store'. Equations, numbers and levels unchanged: all 21 claim ids, 18 tests, 22 links and 134 numbers of draft 18 found again.
- New section 7 says what is settled (six statements, main equation) and what is not (how c, P and l adapt; gravity beyond horizons).
- Next: the author reads the core text.

## 2026-12-23 The author accepts UET_THEORY draft 19 (core only)
- Author in chat ('ตรงแล้ว') after the split. No evidence level changes: the acceptance is of the meaning, not of the tests.
- Paper 1, section 9: says openly that A1 rests on conservation laws and is hard to refute; R5, R8 and usefulness are what is at risk.
- Next: the author checks section 9 and result 9 of the paper; then an outside reader.

## 2026-12-23 Order and levels: what the core lacks (field map, no calculation)
- Author: draft 19 is not wrong but thin; the theory is about order and systems within systems. Four points told back and confirmed ('ใช่ แบบนี้').
- The main equation only adds members up: no order between them, no effect of the larger system on them.
- Pieces already here, outside the core: C_PAIR_STORE (whole = parts + T x shared information over every nested boundary), C_HOUSE_BIRTH (order is born when feeding beats fading), page R3D (levels are real when their speeds differ).
- Field: Haken has birth and binding without energy; Sudo and Bruschi have energy without birth or levels; synchrony may raise or lower the burn. Not found joined, after one day of search.
- Next: the physics in words, for the author's yes, before any equation. Paper 1 waits.

## 2026-12-23 NY1: layers of nearly one speed (L1)
- C_NEAR_LAYERS: phase locking read as the law between layers; gives page R16's third question a number, K over the difference of rates.
- The simplest case of the missing steps of the order map: a joint beat that belongs to no part, and many small ones moving the large. The pull itself is put in by hand.
- Shared information between a thing and the layer that holds it, times T, is the boundary store of C_PAIR_STORE.
- 10 tests, 14 of 14 deliberate errors caught. Known mathematics (Adler, Kuramoto). Theory text not changed.
- Next: unseen data; page R17.

## 2026-12-24 RT1, HP1, PO1: energy, place and seeing in core code (L1)
- C_ENERGY_PASSED_ON, C_PLACE_PASSES_WITH_ENERGY, C_STILL_RETURNABLE, from the page of topic 0.26 the author accepted ("ตรงแล้ว ทำต่อ").
- New: users in a row that burn what they gain share room for disorder, not energy; their uses add up to ln(T0/Tc) at most, 7.7 for sunlight. This corrects draft 2 of the page.
- Einstein's equation gives the law of what is sent out; R of the main equation gets its origin, the waste of those before.
- 24 tests, 32 of 32 deliberate errors caught. Known physics put together; not UET-distinct. Theory text not changed; five additions proposed in topic 0.26 Doc/PROPOSAL_THEORY_DRAFT20_2026-12-24.md.

## 2026-12-24 UET_THEORY draft 20: five additions
- Author: "ใส่เลย". Added: over for one body, not for the energy (1); R is what those before gave off, used again and again (3); seen is not returnable (5); place passes with energy (6); the energy law comes out of the space equation (gravity section, open point 2).
- The six headings, the main equation and the pass/fail table are unchanged. The glossary line for R now also names what earlier ones left.
- Paper 1 still follows draft 19.

## 2026-12-24 PO1 credit corrected; no card for the passing-on law
- The limit on room for disorder and the logarithm of PO1 are those of Hewitt, McKenzie and Weiss (1975) for convection; found while looking for data, after registration. Credit added in code, claim, result and theory text; level unchanged.
- Screen (STANDARD 16.2): hurricanes 0.7 sigma, engineered rows cannot fail, stars only in simulations. No Test Card drafted. Page R27 in topic 0.26.
- What data could refute is not in the law yet: what the later one catches, burns, and how many there are.

## 2026-12-24 CM1: how much the later one catches (L1)
- C_CATCH_BY_MATCHING: opening and burning together fix the share; most when a thing burns as fast as it is open. Gives c(F) of the main equation for things without life: sqrt(F) hook for what comes in step, k(W - F) for heat.
- c and P were two free functions; two rates are left. Storing most, using most and lasting longest exclude one another.
- 11 tests, one with a wave on a grid and no rates put in; 13 of 13 deliberate errors caught. Known as critical coupling; credited before writing.
- Open: whether things move toward the match. One line proposed for the theory text (page R28), not applied.
- Next: a thing in nature whose opening and burning are measured apart from its share.

## 2026-12-24 UET_THEORY draft 21: c and P tied together for things without life
- Author: "ใส่เลย". One line under the main equation (3), from C_CATCH_BY_MATCHING; the line on what the equation does not say, and open point 1, brought in step with it.
- Marked as not yet set against real data. Headings and main equation unchanged. Paper 1 still follows draft 19.

## 2026-12-24 CM1 and real data: no card (page R29, topic 0.26)
- Gulfs cannot judge it; the field has already tested the formula in light and sound. The line in UET_THEORY says so now. Level of C_CATCH_BY_MATCHING unchanged.
- Open: whether anything moves things without life toward the match.

## 2026-12-24 Paper 1: Thai draft 4, English draft 2
- Brought in step with UET_THEORY draft 21. New result 10: the end of one is supply for the next; the same energy used again, within Hewitt, McKenzie and Weiss's limit; two hand-worked lines in the example.
- A3 says that the system ends, not the energy; 'usable' says for whom; a sixth unstated assumption named. Premises and results 1-9 unchanged.
- Place, return and catching are only named as outside the six premises. One test holds the paper's new numbers. The author has not read these texts yet.

## 2026-12-24 T062 drafted: a region cut off from its grid
- First card for premise 4 of paper 1 (limited paths). South Australia, one link, four separations in one table (AEMO 2017). Law: f0 D/(2 E), no fitted number; it is the field's swing equation, so a check of consistency.
- Made-up worlds: passes 93 / 69 % if true, at most 2.4 % if the store does not matter; it cannot tell whether the deficit matters.
- No digit of the table or plots seen; 2016 is nearly known from general knowledge, the three older events are not. Waiting: approval and permission to fetch one PDF (20.9 MB).

## 2026-12-24 T062 run: INCONCLUSIVE
- Approved by the author, report fetched, readings committed before the run. One of four events usable (2004); the card needs four.
- The plots of 1999 and 2005 stop above the frequencies after the cut; in 2016 a jump of the recording leaves two readings.
- Cause: question design (AI): the existence of the plots was checked, their axes were not. The law was neither supported nor hurt; claim stays L0, premise 4 stays without data.

## 2026-12-24 T063 drafted: an island that loses a sea cable
- Second card for premise 4 of paper 1 after T062. 48 sudden losses of cables feeding Great Britain, chosen from the flows alone; law f0 D/(2 E), no fitted number.
- Made-up worlds with the real losses and energies: passes 97 / 81 % if true, at most 1 % if the store or the deficit does not matter.
- Frequency is published every second, so the moment after the loss is in the record; no value of it seen. The field has made this comparison (Wright et al. 2024). Waiting: approval and permission to fetch the frequency (about 3 MB).

## 2026-12-24 T063 run: FAILED
- One run on 48 losses: mean 0.49 of the law, scatter 0.94; one rate for all leads by 9.2 and the store does not matter by 7.6 (limit 4).
- 8 records show no fall at all, 7 of them all the summer losses from April 2025 to April 2026: data or data handling, cause not settled. Verdict stands, no rerun.
- After the run and chosen by the outcome, no evidence: the other 40 give 0.74 of the law, scatter 0.20. Premise 4 still has no passed comparison.

## 2026-12-24 T063: cause of the 8 odd records
- Six were read an hour off: the monthly tables of April to September 2025 start at local midnight (AI error in data handling). Two show no fall in three hours and were probably no sudden losses.
- With the hour put right the fall meets the clock of the cable flow within about 30 s in 46 of 48 losses. Verdict stays FAILED; all 48 with the right hour would have been INCONCLUSIVE.
- For a next card, on unused losses only: the record must fall at the moment the flow gives, a rule fixed before.

## 2026-12-24 T064 drafted: losses that T063 did not use
- 29 new sudden losses of cable flow (324 to 1100 MW), chosen from the full 5-minute flows; gaps of the recorder removed. Same law, no new term; the one rescue of this line.
- New rules fixed before: hour of each table against a second record, and the fall must come at the moment the flow gives. The hour check finds the known shift of 2025 in the old records of T063.
- Made-up worlds: passes 100 / 88 % if true, 92 / 65 % if it slows with the years as in T063, at most 0.2 % for the rivals. Waiting for the author.

## 2026-12-24 T064 run: PASS (L1, L2 waits for the author)
- 27 unused losses: on time, 0.74 of the law, scatter 0.28, leads 17.1, 17.7, 30.4 over the rivals. First comparison with data that premise 4 of paper 1 passes.
- Firm: the stored energy matters. Weak: that the size of the loss matters rests on three losses of Greenlink; without them INCONCLUSIVE.
- Consistency with the field's swing equation in the first second; the slower fall (load, batteries) is not modelled. T063 stays FAILED.

## 2026-12-24 L2 for C_LOST_PATH_IN_PROPORTION; paper 1 has data for premise 4
- The author approved L2 for T064 in chat.
- Paper 1 (Thai draft 5, English draft 3), Section 8: T062, T063 and T064 with the weak point, the reading error and what is not tested. Premises and results unchanged.
- UET_THEORY.md not touched; its table of comparisons does not list T062 to T064 yet.

## 2026-12-25 Paper 1: the explanation of premise 2 is longer
- The author asked for more on premise 2 and confirmed the new Thai wording in chat ("ตรง ใส่เลย"); the English draft follows it. Claude Opus 5.6.
- Nothing stands still, but not everything must burn to keep its form; an end is not the end of the energy; things that need no burn can be supply for others (coal). Premise, equation and results unchanged.

## 2026-12-25 Why some things must burn to last and others need not: field map (no calculation, no card)
- The author asked for a real question instead of small tests, and chose this one. Map: 03_lanes/persistence/LITERATURE_MAP_WHY_SOME_MUST_BURN_2026-12-25.md. Claude Opus 5.6.
- The field largely answers it: static against dynamic persistence (Wong and others 2023); the least burn is set by the distance from rest and the speed of the own decay (Horowitz and others 2017); a barrier replaces the burn for a time (Pascal 2012; Tanabe 2026, preprint).
- Burning things live on energy held behind barriers; they start by a large enough spark or past a threshold.
- For the author: premise 2 could state its reason instead of being a choice, and its credit should name Wong and others. Theory and paper texts not changed.

## 2026-12-25 The least burn beyond one temperature: whirlpools and the Sun
- The author asked to research the weak point of the new wording of premise 2. Section 8 of LITERATURE_MAP_WHY_SOME_MUST_BURN_2026-12-25.md. Claude Opus 5.6.
- The argument of Horowitz and England (loss along each path is never negative) carries over to bodies with local temperatures [AI derivation]: P >= p = loss rate at the cut, under four conditions. Pipe flow at the cut: ratio 0.99992 at 1 ms.
- The Sun without fusion lasts 9-31 Myr against an age of 4.6 Gyr, so it must be fed: statement 2 in a real case, made first by Kelvin (1862), not evidence for UET.
- Limits found: an open way down is not enough (a ball at rest on a hilltop loses nothing at first); the shape must be named (hovering has no floor of its own). Theory and paper texts not changed.

## 2026-12-25 LB1: the least burn of things with several temperatures; premise 2 reworded in both drafts
- The author said to research first and then update. New: uet_least_burn.py, C_LEAST_BURN_MANY_TEMPERATURES at L1. Claude Opus 5.6.
- P >= p holds for parts at different temperatures and one dump; it follows from the second law, so the premise proper is p > 0. The six stay independent; an earlier remark that they did under the conditional wording was wrong.
- Stops at: a support that closes a leak, a ball at rest on a hilltop, surroundings at two temperatures, an unnamed form.
- Drafts (Thai, English): A2, four conditions, the Sun in R2, credit to Wong and others, Horowitz and England, Kelvin. The author has not read this wording. UET_THEORY.md not touched.

## 2026-12-25 PL1: when each premise of paper 1 holds, and what breaks it
- The author asked for the remaining items; the AI read this as the other premises. New: uet_premise_limits.py, C_WHEN_PREMISES_HOLD at L1, NOTE_WHEN_EACH_PREMISE_HOLDS_2026-12-25.md. Claude Opus 5.6.
- Premise 6 was too wide: things are also seen by the light of others and by their pull. It is now a choice of how things are counted.
- New conditions: a dump that cools gives usable energy; energy on the road is a member; the end can come with energy left (a jam inside one body); dormant p; surroundings that give back. The six stay independent.
- Both drafts updated, not yet read by the author. UET_THEORY.md keeps the old wording of premise 6 in its summary.

## 2026-12-25 UET_THEORY.md draft 22: seeing is not only through burning
- The author allowed the change in chat ("แก้เลย"). Claude Opus 5.6. Two sentences: the one-paragraph summary and the opening of section 4, which made the same claim.
- Equations, results and evidence levels unchanged; the reason is C_WHEN_PREMISES_HOLD.

## 2026-12-25 SM1: how big one thing must be for the premises to hold for it alone
- The author asked to go on with the open questions; the AI chose very small systems. New: uet_small_systems.py, C_ONE_SMALL_THING at L1. Claude Opus 5.6.
- Spread of life squared is at least 2 N kT/F0; the number of packets counts too (the guess that F0/kT decides alone was half right); enough on average can still end; sharing makes a group surer than its members.
- Stops at: inertia (pendulum clock), an outside rhythm, things that adjust to their store. Known pieces, credited; no evidence for UET over the field.
- Both drafts: assumption 12, one line in Section 9, seven references. Not yet read by the author. UET_THEORY.md not touched.

## 2026-12-25 OG1: the energy of gravity itself, counted
- The author said to go on ("ทำต่อเลย"). New: uet_own_gravity.py, C_OWN_GRAVITY_COUNTED at L1. Claude Opus 5.6.
- Two of our own statements corrected: things held by gravity do run out (OS2 result 7 holds for an ideal gas only), and the Sun's gravity could feed it 0.45 to 1.4 billion years, not 10 to 30 million; the conclusion that it was fed stands, by a factor of 3 to 10.
- The store of a pair is one more member of the group; getting hotter is not gaining; left out safely below the size of planets.
- Both drafts: the Sun in R2, assumption 13, three references. Not yet read by the author. UET_THEORY.md not touched. No evidence for UET over the field.

## 2026-12-25 One real system measured on all six premises: not found (search, no calculation, no card)
- The author asked for it. Seven candidates screened; choice and mapping by the AI. SEARCH_ONE_SYSTEM_ALL_SIX_2026-12-25.md. Claude Opus 5.6.
- Closest: the Philae lander, published numbers for A1 to A5 from one object; A6 seen but without a value. No open raw power data found.
- One single thing can never give all six: the exponent of A6 needs many things that burn differently. Gap line in both drafts now says so.
- Philae went dark and woke about 161 days later: A3 does not say whether an end is final. Open question, not in the paper. No Test Card advised; no evidence for UET.

## 2026-12-25 RS1: when what has ended can start again (L1)
- The author said to go on with the question Philae raised. uet_restart.py, 10 tests, C_END_CAN_BE_UNDONE at L1. Claude Opus 5.6.
- Two parts, energy to run on and a form that wears. Starting again needs supply from outside, a form above p/S and a push above a threshold; longest stop ln(S/p)/k.
- The guess that a standing form is enough was half right. A push weaker than p never starts it, whatever its total.
- Premise 3 is the end of the running; it is final when the form ends by the same premise. R2 must use the time running, not the age.
- Assumption 14 and five references in both drafts, not yet read by the author. UET_THEORY.md not touched. No evidence for UET over the field.

## 2026-12-25 Groups measured cell by cell: none with all six premises (search, no calculation, no card)
- The author asked for groups of glowing cells. Five studies of single cells compared; each covers two or three premises. Section added to SEARCH_ONE_SYSTEM_ALL_SIX_2026-12-25.md. Claude Opus 5.6.
- The AI's reason for glowing cells was wrong: light does not follow burn one to one, so burn must be measured separately.
- R8 has a real case now: in the sea the most numerous microbes respire very little (Munson-McGee and others 2022). One paragraph in both drafts, not yet read by the author. The finding is the field's own.
- The six could be measured in one laboratory experiment that joins known methods; we cannot do it. No Test Card advised.

## 2026-12-25 NT1: things without a temperature (L1)
- Last open limit on the list of wave PL1. uet_no_temperature.py, 11 tests, C_NO_TEMPERATURE_NEEDED at L1. Claude Opus 5.6.
- The premises need the temperature of the place where waste goes, not one of the thing. An average temperature gives too little usable energy (wind: 8600 times).
- Several temperatures around: heat from the warmer parts is intake and the balance closes. No dump: less can be got, nothing from a hot thing alone.
- Assumption 15 and three references in both drafts, not yet read by the author. UET_THEORY.md not touched. The field had the answer; no evidence for UET over it.
- Left open: star clusters held by gravity, quantum effects.

## 2026-12-25 Paper 1 read in one pass: Thai draft 6, English draft 4
- The author confirmed assumptions 5-15 from an account in plain words ("ตรงแล้ว"). Claude Opus 5.6 then read both drafts whole and corrected what disagreed.
- R10 had counted sunlight as heat: as light the first user gets 0.941 J, not 0.956, and two users 1.930, not 1.945. The limit itself holds.
- Assumption 15 had said that a hot thing alone can do no work; true only if it cannot expand. Claim narrowed the same way. The burn is said to use the temperature at which waste is dumped.
- R1 and R2 point to the assumptions they need; one reference was listed twice; English references renumbered in order of appearance (45).
- UET_THEORY.md line on sunlight has the same slip; it changes only with the author's leave.

## 2026-12-25 UET_THEORY.md draft 23: one sentence on sunlight
- The 7.7 J per joule is for heat from a place as hot as the Sun's surface, not for sunlight, which gives less. Allowed by the author in chat ("แก้เลย"). Claude Opus 5.6.
- Equations, results and levels unchanged; now agrees with paper 1.

## 2026-12-26 Short version of paper 1 for outside readers
- The author confirmed the remaining parts of paper 1 from plain words ("ตรงแล้ว") and asked for this. PAPER1_FOR_READERS_EN and _TH, two pages each, .md and .pdf. Claude Opus 5.6.
- It states that no physicist has read the paper, and lists seven places to push with what would break each.
- Found while writing: R8 took m = 1 for systems on a single store without saying that the stores must be of equal size. Added to Thai draft 7 and English draft 5; equations unchanged.
- Not sent to anyone. Its links work only after a push.

## 2026-12-26 GC1: star clusters, and where they dump their waste (L1)
- The author said to go on with what is open; the AI chose this one. uet_star_cluster.py, 12 tests, C_CLUSTER_DUMPS_INSIDE at L1. Claude Opus 5.6.
- The middle dumps into the outer part of the same cluster; the premises are said of the middle. Its least burn sets the supply: a source 10^4 times weaker is used at nearly the same rate (known: Henon 1975).
- New for the paper: a form held by gravity also has a highest level of energy; too much ends it.
- Item 13 in both drafts (Thai 8, English 6), three references. Notes under A6, after the author asked how a thing that does not burn can be seen: something must burn somewhere, not always the thing seen; a trace has three layers. Wording not yet read by the author. UET_THEORY.md and the short version not touched. No evidence for UET over the field.

## 2026-12-26 Research design: from using energy to being seen, and back
- The author asked for a plan that covers the latest talks, the gaps, the strongest point and a strict check against the field. core/RESEARCH_DESIGN_TH_2026-12-26.md. Claude Opus 5.6. A plan, not a result; not yet read by the author.
- One chain of five steps; the strongest point is closing it, the weakest is that no gain over existing methods has been measured. The strongest rival is 1/V_max with Little's law, where a tie is expected when all data are there.
- A work we had missed: Balbi and Grimaldi 2024. Added to Section 7 of both drafts.
- The quantum question was already answered in part by C_HEAT_REVERSAL, C_PAIR_STORE and C_QUBIT_DARWINISM; the AI had told the author it was unchecked.

## 2026-12-26 US1: from using energy to being seen, one ledger (L1)
- The author said to start. uet_use_to_sight.py, 13 tests, C_LOST_AT_THE_SOURCE at L1. Claude Opus 5.6. Item 1 of the research design; no premise added.
- Each step is measured by the bits it holds about 'is it still there now'. Most is lost at the source: light tells the burn at best, not the store left nor the age. The guess that most is lost on the way was wrong.
- When hits decide the end, nothing known when the news left helps; a steady intake only stretches the life.
- One paragraph under R6 in both drafts, not yet read by the author. Known mathematics; no comparison with existing methods yet; no evidence for UET over the field.

## 2026-12-26 BL1: things seen by the light of others (L1)
- The author asked for it. uet_borrowed_light.py, 11 tests, C_SEEN_BY_BORROWED_LIGHT at L1. Claude Opus 5.6. Item 2 of the research design; all three guesses held.
- Evidence that a thing is there = usable energy of the light received / kT of the background. If all is at one temperature nothing can be seen (known). A stone sends on part of the Sun's usable energy and burns the rest.
- Such light tells size and whiteness, not burn or store. The seen then lean to the long-lived if bigger things last longer, the opposite of R8.
- Notes under A6 and R8 in both drafts, not yet read by the author. No evidence for UET over the field.

## 2026-12-26 CT1: a contest where the answer is known: FAILED
- Item 3 of the research design. Rules, field, seed and verdict committed (2450721b8) before the single run. Claude Opus 5.6 built field and contestants.
- Which of two kinds lasts longer? The premises put together 0.31, an expert with known methods 0.47 (right less wrong): LOSS. C_PREMISES_RANK_LIVES_BETTER is FAILED.
- Wrong less often (0.1 against 1.5 percent) but silent far more often. At equal shares answered no better than the plain count.
- Both drafts say so in Section 9. The paper may not claim a better method. The planned test on real groups to show a gain has lost its reason.

## 2026-12-26 LC1: what it costs to open a layer (L1)
- The author confirmed that sinking = going forward in time. uet_layer_cost.py, 14 tests, C_BEFORE_AND_AFTER_IS_PAID_ONCE at L1. Claude Opus 5.6. Item 5 of the research design.
- Sinking is free. Telling before from after costs at least 4.50 k T0 for 1 percent error, once, whatever the number of layers (floor: Roldan and others 2015).
- Anyone in the same film may pay; what falls into a black hole pays most per kilogram, and only at a horizon does the payment open area.
- Paper drafts not changed. The mapping to 'opening a layer' is AI. No evidence for UET over the field.

## 2026-12-26 LC1, corrected and joined to the premises
- The author confirmed: "opening the map" = making before and after separable. Claude Opus 5.6.
- Correction: the floor of 4.5 kT holds in a steady state. A viewer who knows the start gains D(end || start) with nothing used up in the film. Two tests added, claim reworded.
- Join: of the three kinds of things under A2, only those that must burn to keep their form have a before and after of their own; the others borrow it.
- Both paper drafts say so under A2 and in Section 9, not yet read by the author. Why the past had more usable energy stays open. No evidence for UET over the field.

## 2026-12-26 UET_THEORY draft 24
- One sentence in Section 7, allowed by the author in chat ("แก้เลย"): why time has one direction is taken from the second law; which things carry a before and after of their own is answered (LC1). Equations, results and levels unchanged. Claude Opus 5.6.

## 2026-12-26 KS1: what stands behind knowing how the film began
- uet_known_start.py, 22 tests, C_KNOWN_START_IS_A_STORE at L1. Claude Opus 5.6. Left open by LC1.
- To tell before from after from a known start, a store of at least kT[ln 2 - h(e)] must be there, 0.64 kT for 1 percent; it is used up only if the thing forgets its start (then at least 3.61 kT).
- A note does not say which end it is about; with its maker in the film and running steadily, LC1's floor of 4.50 k returns.
- Trace and 'opening the map' are counted in the same thing, the store. Paper drafts: Thai 9, English 7, a note under A6, not yet read by the author.
- Why the past had so much stays open, and is sharper: a direction needs 0.64 k, our part of the universe could hold about 1e122 k. No evidence for UET over the field.

## 2026-12-26 A real problem to try: phone masts in a blackout (question brief, L0)
- The author asked whether the equation is of any use and told Claude to pick a real problem. Picked by AI (Claude Opus 5.6): the Iberian blackout of 28 April 2025.
- Usefulness is only claimed if counting dependence and limited paths beats two simple rivals. No data opened, no card; some published figures were seen and are listed in the brief.

## 2026-12-26 FB1: how a form comes to be
- uet_form_birth.py, 10 tests, C_FORM_NEEDS_A_START at L1, page FORM_BIRTH_TH_2026-12-26.md. Claude Opus 5.6. Asked for by the author.
- A thing with a least burn cannot begin from nothing; one whose burn fades with it can. Checked in the full equations of a heated layer.
- Read against the real order (L0): first stars and fire on Earth fit; the first AI reading of the order was wrong and is corrected on the page; the origin of life decides nothing.
- How gravity gathers although disorder grows: known in the field and already in two of our claims; joined on the page, no new claim.
- Theory text and paper unchanged; the author decides. The phone-mast brief is set aside. No evidence for UET over the field.

## 2026-12-26 FB2: what luck can start
- uet_birth_by_chance.py, 7 tests, C_LUCK_STARTS_ONLY_SMALL_THINGS at L1. Claude Opus 5.6. Tests the weak point of FB1 before anything enters the core.
- Luck gathers at most about 254 kT in the whole visible universe; larger things need a push, or stages that stay until the next one comes.
- Lasting is thus also a condition for larger things to begin (AI reading; Simon 1962). No evidence for UET over the field.

## 2026-12-26 FB3: which form stays
- uet_which_form_stays.py, 6 tests, C_FIRST_OR_THRIFTIEST_STAYS at L1. Claude Opus 5.6.
- Self-starters: the one that lives on the least difference stays. With a floor: the first one can keep a better one out, so being there does not mean being best.
- Known in ecology (Tilman, priority effects); joined here to birth. No evidence for UET over the field.

## 2026-12-26 FB4: when small forms become one larger form
- uet_joined_forms.py, 8 tests, C_GROUP_BECOMES_THE_CONDITION at L1. Claude Opus 5.6. Answers point 1 of the author's four (2026-12-23) in one case.
- Joining pays when part of the least burn is shared and holding is cheap; there is a best size; with short supply members cannot go back, with plenty they can.
- A first guess was too broad and is corrected on the page. Known pieces; no evidence for UET over the field.

## 2026-12-26 UET_THEORY draft 25
- Five sentences allowed by the author in chat ("ใส่เลย"), word for word: how a form begins (four, item 1) and small forms joining (one, item 2), from waves FB1 to FB4.
- Main equation, earlier results and levels unchanged. Paper not changed. Claude Opus 5.6.

## 2026-12-27 CO1: conflict and order
- uet_conflict_and_order.py, 8 tests, C_CONFLICT_DOES_NOT_START_ORDER at L1. Claude Opus 5.6. The author's third point of 2026-12-23.
- Order within a group moves the conflict up a level, as the author said. Conflict makes order worth having but does not start it unless most join (8 of 10).
- Correction: the map of 2026-12-23 missed that biology has the second half (Frank 1995, Reeve and Hoelldobler 2007). Core text unchanged. No evidence for UET over the field.

## 2026-12-27 CO2: memory and the beginning of order
- uet_memory_and_order.py, 6 tests, C_TRACE_LETS_A_FEW_BEGIN at L1. Claude Opus 5.6.
- Order between two stands if chance to meet again times chance to remember is at least 2/3; then a few can begin, if the quarrel is local. On one common supply memory does not help.
- Joins the trace to the beginning of order. Known in repeated games; no evidence for UET over the field. Core text unchanged.

## 2026-12-27 The birth of forms read against pipe flow (L0, no claim)
- Fits: turbulence in a pipe needs a push, and the push needed falls as the flow gets faster. The power of that fall decides nothing: definitions differ between works and ours depends on a chosen exponent.
- Correction on the page: three kinds of form, not two; one whose burn fades with it may still need a push because its catch fades faster (already in the FB1 code).
- Open: chance can also end a form (puffs die at random). Claude Opus 5.6. Abstracts only.

## 2026-12-27 EC1: chance as an end
- uet_end_by_chance.py, 8 tests, C_FED_FORM_ENDS_WITHOUT_AGEING at L1. Claude Opus 5.6.
- A fed form of limited size ends for sure but does not age; its life grows exponentially with its size. The kind goes on if each member starts more than one other.
- Size guards against own luck, separate places against blows from outside, neither against what hits all. Premise 3 covers it unchanged.
- Known (Guan and Tao 2025, Avila and others 2011, Lande 1993); no evidence for UET over the field. Core text unchanged.

## 2026-12-27 MC1: what it takes to make another
- uet_making_another.py, 7 tests, C_LIVING_IS_NOT_MAKING_ANOTHER at L1. Claude Opus 5.6.
- A maker must hold at least twice the least size (three times if half is wasted), however slowly it feeds the copy. So some forms live and leave none.
- A kind needs a stronger difference than one member, even if nothing strikes. The flow through a steady kind keeps the living and replaces the dead.
- Parts known (Zwicker and others 2016, Smith and Fretwell 1974); England's heat bound left out as disputed. No evidence for UET over the field. Core text unchanged.

## 2026-12-27 TP1: the trace handed on
- uet_trace_passed_on.py, 8 tests, C_DIFFERENCE_SETS_LENGTH_OF_TRACE at L1. Claude Opus 5.6.
- Some forms are set by their surroundings and need no trace; others by a trace, whose greatest length is set by flaws, fading and the difference above the kind's bare need.
- On one common supply a longer trace leaves a stronger difference standing, so it stays only if it earns more than its flaws take.
- Known (Eigen 1971, Szathmary 2000); no evidence for UET over the field. Core text unchanged.

## 2026-12-27 KC1: how a kind changes
- uet_kind_changes.py, 10 tests, C_CHANGE_NEEDS_COPYING at L1. Claude Opus 5.6.
- A dwindling kind goes on by a flaw that helps, but only while members still make others; some live on where no change can come any more.
- Some error between none and too much is best; two steps pass where one jump does not; on one common supply the way back is shut.
- The field has the general answer (Iwasa, Michor and Nowak 2004; Loverdo and Lloyd-Smith 2013); no evidence for UET over it. Core text unchanged.

## 2026-12-27 UET_THEORY draft 26
- Five sentences on ending, making another, the trace handed on and change of kind, allowed by the author ("ใส่เลย") and applied word for word: three in premise 1, two in premise 6.
- Main equation, earlier results and evidence levels unchanged. The paper is not changed.

## 2026-12-27 FD1: where the first difference comes from
- uet_first_difference.py, 8 tests, C_FIRST_DIFFERENCE_TWO_PARTS at L1. Claude Opus 5.6.
- The fuel of stars opens by itself: matter was at rest when hot, the rest state moved to iron as the surroundings cooled, and matter did not follow. No energy was added; the room for waste grew.
- The smooth start is the larger part on both counts (disorder and energy) and stays an assumption, with the hot expanding start, the excess of matter and the second law.
- R11 corrected: a specially fast expansion is not needed (Sharpe, Barnes and Lewis 2023). No evidence for UET over the field. Core text unchanged.

## 2026-12-27 KL1: what keeps a difference until a form comes
- uet_kept_for_later.py, 8 tests, C_KEPT_UNTIL_A_FORM_COMES at L1. Claude Opus 5.6.
- A form stands apart from plain running down only if the difference would wait many times longer than the form takes to use it: 55 times if opened by heat, 28 if by copies made by twos; by copies one by one there is no line and a trace is enough.
- The form does not add to what is used; it brings the end nearer. A bar that holds the leak must be neither too low nor too high.
- Known in chemistry and in work on the origin of life; joined here. No evidence for UET over the field. Core text unchanged.

## 2026-12-27 LL1: lit by its own loss
- uet_lit_by_loss.py, 7 tests, C_LIT_BY_ITS_OWN_LOSS at L1. Claude Opus 5.6.
- A ball held by its own weight heats when it loses, so it reaches its fuel with no push if it is heavy enough; a flame needs a push. One sign tells them apart.
- Lit, it burns what gets out: stronger fuel does not shorten its life. When a fuel runs out it heats and opens the next. Once crowded it cools, keeps its fuel and waits for a push, as wood does.
- Known astrophysics, joined to KL1. Least mass about a third too large in one zone. No evidence for UET over the field. Core text unchanged.

## 2026-12-27 NR1: too heavy to rest
- uet_no_place_to_rest.py, 8 tests, C_TOO_HEAVY_TO_REST at L1. Claude Opus 5.6.
- The push of crowded matter outgrows the weight only while its particles are slow; so above 1.46 suns a cooling ball has no cold rest and only heats on. A cold body is ended by intake, not by loss.
- The stiffest stuff has a limit too (4.07 suns), rests no nearer than 1.41 horizon radii, and gives at most a quarter of its rest mass.
- Known limits, reproduced and joined to LL1. No evidence for UET over the field. Core text unchanged.

## 2026-12-28 HN1: a hole is a step, not a rest
- uet_hole_no_rest.py, 9 tests, C_HOLE_IS_A_STEP at L1. Claude Opus 5.6.
- In endless surroundings a hole has a hill top and no floor, so premise 1's floor needs surroundings that can run out; shut in with light it rests if the light holds at most a quarter of its energy.
- With dark energy the same mass is ordered stone < hole < empty space by total entropy. Used-up heat gets worth again beside something colder; the total entropy still rises.
- Known results, joined to NR1 and KL1. No evidence for UET over the field. Core text unchanged.

## 2026-12-28 TI1: ties must be counted
- uet_ties_counted.py, 7 tests, C_TIES_COUNTED at L1. Claude Opus 5.6. Asked after the author sent a talk on Tsallis' entropy.
- F_AB = F_A + F_B + W. With the tie W counted, premise 1 holds for the whole at any strength; a part can gain from its tie, and a held part keeps its shape for nothing.
- Tightly tied parts added one by one overcount up to N times. Gravity's tie does not fade with size, only with distance. No single q replaces W.
- Known results, joined to BR1, NL1 and PS1. No evidence for UET over the field. Core text unchanged.

## 2026-12-28 HF1: held or fed
- uet_held_or_fed.py, 7 tests, C_HELD_OR_FED at L1. Claude Opus 5.6.
- A form held by ties is born by loss and ended by intake, the reverse of a fed form.
- Two numbers tell stone, raindrop, body and flame apart: is the tied state the rest, and how high is the hill out of it. Least upkeep times a tie's own life is close to fixed.
- Known parts, joined to TI1, NR1 and HN1. No evidence for UET over the field. Core text unchanged.

## 2026-12-28 WB1: the way back
- uet_way_back.py, 7 tests, C_BACK_NEEDS_ALL_IT_TOUCHED at L1. Claude Opus 5.6.
- Counted in full, usable energy does not change; it goes from the thing into its surroundings and what the two know of each other.
- The direction comes from a start where the two are unrelated. The way back needs all that was touched: the thing alone brings 0, a half about a quarter.
- Known parts, joined to BR1, HR1 and R11. Why the start was so is not explained. No evidence for UET over the field. Core text unchanged.

## 2026-12-28 UET_THEORY draft 27
- Nine sentences from waves FD1 to WB1, shown in chat and allowed by the author ("ใส่เลย"): eight in premise 1, one on ties in premise 2.
- They say where used energy goes, where differences come from, and which things keep their shape by themselves. The start is said to be taken as given.
- Main equation, earlier results and levels unchanged. Paper unchanged.

## 2026-12-28 LM1: the last mirror
- uet_last_turn.py, 6 tests, C_LAST_TURN at L1. Claude Opus 5.6.
- What is out of reach for good from our side is F_L + T I. Last mirror for light leaving now: 11.9 Gyr from now; only dark energy shuts the door.
- Main point is Bousso and Susskind's (2011); dates and the tie to usable energy are ours. Not UET-distinct.

## 2026-12-28 OD1: one direction for all
- uet_one_direction.py, 9 tests, C_ONE_START_ONE_DIRECTION at L1. Claude Opus 5.6.
- Touch alone and counting alone do not give the common direction; opposite pairs are as many as parallel ones. One start for all is needed and is taken as given.
- core/WHOLE_PICTURE_TH_2026-12-28.md joins the core and the birth-of-forms waves into one story; no new claim, core text unchanged, not yet read by the author.

## 2026-12-28 UET_THEORY draft 28
- Two sentences in premise 1 from waves LM1 and OD1, shown in chat and allowed by the author ("ใส่เลย").
- They say when the way back closes for good (as long as dark energy stays constant) and that the start taken as given is one start for all.
- Main equation, earlier results and levels unchanged. Paper unchanged.

## 2026-12-28 Wave GB1: does a black hole give back what fell in
- uet_given_back.py, 11 tests, C_HOLE_GIVES_ENERGY_RECORD_OPEN at L1. Claude Opus 5.6.
- The energy comes back under every answer; only the record is in dispute, and it weighs next to nothing in usable energy. Premise 1 does not hang on it.
- A returned record shows after 54 % of the life (Page). One who did not gather the light from early on does not get it: the early light is past its last mirror.
- Whether the record is returned is not answered. Mixing model, not gravity. No evidence for UET over the field. Core text unchanged.

## 2026-12-30 UET_THEORY draft 29
- One sentence in premise 1 from wave GB1, shown in chat and allowed by the author ("ใส่เลย"): the energy of what falls into a hole comes back; whether the record does is open.
- Main equation, earlier results and levels unchanged. Paper unchanged.

## 2026-12-30 Wave HT1: ties that help each other
- uet_ties_that_help.py, 12 tests, C_FORM_IS_NOT_ITS_PARTS at L1. Claude Opus 5.6.
- Help of neighbours gives one melting point, a seed (the edge has a price) and a form that outlasts its parts with nothing fed to it; parts in a row get none of this for good.
- Ice and flame both need a start, for different reasons; ice keeps itself afterwards. Closes the gap named in HF1.
- Small flat model, real melting not derived. All parts known. No evidence for UET over the field. Core text unchanged.

## 2026-12-30 T056 run: INCONCLUSIVE
- ERA5 850 hPa, 1979-2023: gradient-to-heat-flux lag 2.30 d (+-0.07), peak correlation 0.13. Card ranges 3.7-6.9 (store law) and 8.5-17.7 (field).
- Neither predicted the measured lag. Cause not known. C_SW8_DAMPING_SPLIT_LAG stays L1. Claude Sonnet 5.6.
