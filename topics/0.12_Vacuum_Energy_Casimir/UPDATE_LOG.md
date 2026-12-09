# Topic 0.12 update log

## 2026-12-09 - Wave UM1: the parent action in unimodular form (C_UNIMODULAR_PARENT, L1)

- Code `core/03_lanes/scalar_tensor/uet_unimodular_parent.py`, 42 physics tests. Henneaux-Teitelboim pair added to the C1 minisuperspace.
- Lambda is constant by its own equation and equals VD1's C; the Lagrangian history matches VD1 to 1e-9; a constant in W only shifts Lambda.
- Rest of the Lambda line (HE1, BT1, RH1) in topic 0.26. Not UET-distinct.

## 2026-12-09 - Wave DC1: vacuum drops do not move the 4 pi count (C_DROP_COUNT, L1)

- Code `core/03_lanes/observation/uet_drop_count.py`, 45 physics tests, result `R_DC1_DROP_COUNT`.
- In a plasma the vacuum term cancels from T ~ 1/a: an adiabatic drop changes the clock, not a_end, so the 4 pi Lambda shifts by exactly zero. SM transitions are crossovers.
- Only entropy made at a transition moves it: rho_L ~ Delta^-2; hypothetical first-order QCD at 100-150 MeV gives x 0.94-0.25.
- Joins VD1 and SC1: 'only differences' + 'set after the last drop' + 4 pi seed fit together with no tuning in the Standard Model.
- Not UET-distinct. Open root: why the seed is 4 pi; inflation scale 1.2-1.5e15 GeV (r about 1e-6) is the test.

## 2026-12-09 - Author answer: Lambda is set after the last vacuum drop

- After VD1 (drops at the electroweak and QCD transitions are differences and curve space) the author chose 'set after the last drop' (other option: read the field first).
- Recorded in core/AUTHOR_PROPOSITION.md section 4.
- Consequence (AI, words only): the law that fixes Lambda must use the post-drop value; the pre-drop vacuum energy is real and needs no tuning against it.
- Next: does the extra vacuum energy before the drops shift the 4 pi mode count of SC1, and by how much; waits for the author's go-ahead.

## 2026-12-09 - Wave VD1: only differences of vacuum energy curve space (C_VACUUM_DIFFERENCES, L1)

- Code `core/03_lanes/scalar_tensor/uet_vacuum_differences.py`, 40 physics tests, result `R_VD1_VACUUM_DIFFERENCES`. Trace-free (unimodular) form of wave C1.
- Constant vacuum energy drops out exactly; Lambda returns as one integration constant (dC/dt = 0 identically); C = 0 gives wave C1.
- The 10^120 zero-point gap is not a question. A drop at a phase transition is a difference and still curves space.
- Drops over rho_Lambda (AI-recalled inputs): electroweak 4.7e54, QCD 1.8e43-1.2e44: the tuning moves to the drops (Padilla & Saltas 2015).
- Not UET-distinct. Next: does the 4 pi seed (SC1) fix the value after the last drop, and what would make the drops not shift it.

## 2026-12-09 - Author answer: only differences of vacuum energy gravitate

- Author asked to take on vacuum energy vs Lambda; AI traced it to four premises (QFT zero-point sum, GR 'all energy gravitates', naturalness, measured Lambda).
- Unsecured premise: tested gravity of vacuum energy is for bound differences (equivalence-principle tests), never the constant part.
- Author chose 'only the differences' (options: whole block / differences only / whole block fixed once with space). Recorded in core/AUTHOR_PROPOSITION.md section 4.
- Consequence (AI, not yet derived): the 10^120 gap is no longer a question; Lambda needs its own origin (4 pi seed, SC1). Covariant form is likely trace-free Einstein (unimodular).
- Next: check the parent action in that form; no code yet.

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
