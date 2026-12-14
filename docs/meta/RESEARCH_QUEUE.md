# Research queue (autopilot)

> Started by Claude 2026-12-14 from `topics/RESEARCH_AGENDA.md`, `docs/meta/FIELD_MAPS_2026-11-30.md` and the last `Next:` lines in `WORK_LEDGER/`.
> The questions are the author's; order and playbooks are AI choices. The owner can reorder, add or strike rows at any time.
> `uet-autopilot` takes the first runnable `todo` row, updates its status, and adds new rows for questions the work raises.
> Evidence levels live in `docs/standard/claims.json`, not here. Owner-only steps (approve a card, L2/L3) are listed in `REVIEW_DIGEST.md`, never here as blockers.

Playbooks: `field-map`, `question-brief`, `wave`, `formula-check`, `card-draft`, `card-run`, `wording` (see `.claude/skills/uet-autopilot/SKILL.md`).

| id | topic | question | playbook | status | note |
|---|---|---|---|---|---|
| Q01 | 0.1/0.15 | Galaxy rotation and cluster mass: can the psi field (candidate A) reproduce the RAR with published a0, without refitting? | question-brief | done | brief: topics/0.1_Galaxy_Rotation_Problem/Doc/PROPOSAL_Q01_PSI_RAR_2026-12-14.md; uncoupled psi = FDM, no distinct prediction |
| Q02 | 0.3 | Hubble tension: sign and size of the UET late-time correction against SH0ES - Planck | question-brief | done | brief: topics/0.3_Cosmology_Hubble_Tension/Doc/PROPOSAL_Q02_LATE_TIME_SIGN_2026-12-14.md; late-time route closed |
| Q03 | 0.2 | Black holes: spin bookkeeping (BH2) against jet power - spin relation | question-brief | done | brief: topics/0.2_Black_Hole_Physics/Doc/PROPOSAL_Q03_JET_POWER_SPIN_2026-12-14.md; same P(a) as Blandford-Znajek |
| Q04 | 0.10 | Turbulence: m = 3/2 + 1/s against Saffman decay data | question-brief | done | brief: topics/0.10_Fluid_Dynamics_Chaos/Doc/PROPOSAL_Q04_SAFFMAN_DECAY_2026-12-14.md; AG1 = Saffman/Loitsyansky |
| Q05 | 0.14 | One equilibrium measure for many systems: distance vs maintenance cost (EQ1) | question-brief | done | brief: topics/0.14_Complex_Systems/Doc/PROPOSAL_Q05_DISTANCE_AND_UPKEEP_2026-12-14.md; = housekeeping/excess split |
| Q06 | 0.25 | R* = P/c outside biology (firms, cities): map the field first | field-map | done | map: topics/0.25_Strategy_Power_Economics/Doc/LITERATURE_MAP_RSTAR_FIRMS_CITIES_2026-12-14.md; cities have the threshold (Bettencourt 2007), firms die at constant rate |
| Q07 | 0.24 | AI as a resource-using system: energy per training run paired with loss | question-brief | done | brief: topics/0.24_Artificial_Intelligence/Doc/PROPOSAL_Q07_TRAINING_ENERGY_LOSS_2026-12-14.md; energy = compute x hardware, no learning content |
| Q08 | 0.9 | Bell correlations: what NL1 can and cannot say | question-brief | done | brief: topics/0.9_Quantum_Nonlocality/Doc/PROPOSAL_Q08_NL1_BELL_LIMITS_2026-12-14.md; NL1 does not fix 2 sqrt 2; Q30 added |
| Q09 | 0.11 | Phase transitions: matter-space pilot from the core equations | question-brief | done | brief: topics/0.11_Phase_Transitions/Doc/PROPOSAL_Q09_MATTER_SPACE_PILOT_2026-12-14.md; old pilot on retired equation, no new exponent |
| Q10 | 0.22 | Origin of life: plant light share f2 (layer 3) | wave | done | already done 2026-12-11: C_PF1_PLANT_SHARE L1 (PF1), then LA1, DW1; plant card line closed by the author |
| Q11 | core SC2 | Supply chain: shares f_k for a real chain | wave | blocked: plant line paused by the author 2026-12-11 | SC2 frame done; links f2 (PF1) and f3 (field maps 2026-12-11) done; ledger 2026-12-11 says layer 3 reproduces the field at every link |
| Q12 | core NP | Nucleon psi: NP3 (mu under route B) | wave | done | already done 2026-12-10: C_MU_ROUTE_B L1 (NP3); route-B cards T051, T052 drafted |
| Q13 | core NP | NP1/NP2 with published sigma terms and Damour-Donoghue K_B | wave | done | already done 2026-12-10: NP1 and NP2 with SIGMA_TERMS_2015_2024 and Damour-Donoghue 2010 excerpts registered |
| Q14 | 0.4 | Superconductivity: O(2) chi and high-Tc mechanism | field-map | done | map: topics/0.4_Superconductivity_Superfluids/Doc/LITERATURE_MAP_HIGH_TC_2026-12-14.md; chi O(2) = Ginzburg-Landau, pairing mechanism not in the action |
| Q15 | 0.5/0.16 | Nuclear binding, hadron mass, heavy nuclei: Lambda_QCD mass condition of Card v2 | field-map | done | brief: topics/0.17_Mass_Generation/Doc/PROPOSAL_Q15_Q16_Q20_SM_AS_GIVEN_2026-12-14.md; SM values are inputs under GS1 (C_GAUGE_SECTOR_AS_GIVEN) |
| Q16 | 0.6 | Electroweak: Weinberg angle, m_W, m_H from UET? | field-map | done | brief: topics/0.17_Mass_Generation/Doc/PROPOSAL_Q15_Q16_Q20_SM_AS_GIVEN_2026-12-14.md; SM values are inputs under GS1 (C_GAUGE_SECTOR_AS_GIVEN) |
| Q17 | 0.7 | Neutrino masses and mixing | field-map | blocked: needs the owner | neutrino masses lie outside the SM taken as given (GS1); UET would need a new choice for the neutrino sector, see REVIEW_DIGEST waiting table |
| Q18 | 0.8 | Muon g-2: use as a bound only (anomaly largely gone, 2025) | field-map | done | brief: topics/0.8_Muon_g2_Anomaly/Doc/PROPOSAL_Q18_G2_AS_BOUND_2026-12-14.md; g-2 is a bound only; Q31 added |
| Q19 | 0.12 | Vacuum energy and Casimir: candidate C item 9 | field-map | blocked: Lambda line closed by the author 2026-12-04 | Casimir is QED, which is SM as given under GS1; vacuum-energy part is the closed Lambda line (core/MAIN_LOGIC_DRAFT.md section 3 item 4) |
| Q20 | 0.17 | Mass generation: masses as coupling ratios (Card v2) | field-map | done | brief: topics/0.17_Mass_Generation/Doc/PROPOSAL_Q15_Q16_Q20_SM_AS_GIVEN_2026-12-14.md; SM values are inputs under GS1 (C_GAUGE_SECTOR_AS_GIVEN) |
| Q21 | 0.19 | Gravity and GR: where UET differs measurably (T001, T005, T031, T032) | field-map | done | already run: T001 binary pulsar, T005 fifth force, T031 GP-B, T032 SB9 (results in docs/standard/results, L2) |
| Q22 | 0.20 | Atomic physics as a portal bound | field-map | done | already run as route-B bounds: T052 (methanol mu) and T053 (clocks, L2), results in docs/standard/results |
| Q23 | 0.21 | Yang-Mills mass gap | field-map | blocked: topic 0.21 paused by the author 2026-12-11 | ledger 2026-12-11 Topic 0.21 paused |
| Q24 | 0.23 | Stress tests STRESS_01-14: rerun any that core changes touched | formula-check | done | report: topics/0.23_Unity_Scale_Link/Doc/STRESS_RECHECK_Q24_2026-12-14.md; name clash 'route kho' vs route B, 7 papers may need rereading |
| Q25 | 0.26 | Cosmic dynamic frame: drag bound | question-brief | blocked: paused by owner (Lambda line) |  |
| Q26 | 0.0 | Grand unification: one parameter set across scales | question-brief | todo | last, after the others report their mappings |
| Q27 | 0.1/0.15 | Can a psi-matter coupling other than a direct portal force tie a0 to core values, given the MICROSCOPE bound? | field-map | todo | raised by Q01 brief section C; psi is archived in core/MAIN_LOGIC_DRAFT.md section 2 (2026-11-30), see REVIEW_DIGEST waiting table |
| Q28 | 0.10 | H1 of the author-ordered redesign: does Navier-Stokes with force f = (1/2) eps h n grad psi follow from the parent action at long scales? | wave | todo | topics/0.10_Fluid_Dynamics_Chaos/Doc/RESEARCH_DESIGN_2026-12-10.md section 4; raised by Q04 |
| Q29 | 0.25 | Write the Bettencourt 2007 city growth equation as a layer-3 case: what does beta > 1 mean for store and burn? | wave | todo | low priority; raised by Q06 map section 5 |
| Q30 | 0.9 | Does the NL1 shared-store bookkeeping, in a no-signalling box, force Information Causality (Pawlowski et al. 2009)? | wave | todo | theory only; raised by Q08 brief section C |
| Q31 | 0.8 | Bound on the psi-muon coupling y_mu from the final g-2 values, compared with fifth-force bounds through C_FERMION_MATTER_PORTAL | wave | todo | low priority; open the final measured and theory a_mu first; raised by Q18 |
