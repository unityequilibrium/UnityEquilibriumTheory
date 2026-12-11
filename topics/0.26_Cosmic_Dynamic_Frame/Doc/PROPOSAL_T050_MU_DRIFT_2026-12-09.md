# Question brief: does m_p/m_e stay put when one psi is both dark energy and the nucleon portal? (T050, 2026-12-09)

Status: brief only, no card, no data downloaded. Author asked "Draft the brief" (chat, 2026-12-09) after wave MR1
(`C_MASS_RATIOS_PORTAL_ONLY`). The question, the data choice and the criteria are AI proposals. The author accepts
or changes them together with the card. The id is T050 because T049 is already reserved for the DESI w = -1 card
in `LAMBDA_LINE_PLAN_2026-12-09.md`, which has not been drafted.
Source tags: [abstract] = an abstract or search snippet read 2026-12-09; [recall] = from memory, to be reread.

## Author-frame warning (read first)

On 2026-11-17 the author said that the structure of space must **not** be a fifth force: it is "something that has
already happened" and does not push matter back. In the parent action that reading is g_c = 0
(`core/AUTHOR_PROPOSITION.md` section 4). With g_c = 0, m_p/m_e does not move at all, which is exactly what the field
predicts. This card tests the opposite lane: g_c at its largest allowed value (MICROSCOPE, T016). It does **not**
test the author's reading. Its outcome can only:
- leave that lane open (PASS), or
- push g_c further toward the author's g_c = 0 (FAIL).
No outcome can separate the author's UET from the field.

## A. Question and mapping

- **A1. The question.** With one psi serving as both the T040 dark energy and the nucleon portal, and g_c at the
  T016 bound (c = g_c M_Pl / m_N^2 = 3.21e-6), MR1 gives
  Delta ln mu(z) = (1/2) ln[(1 - c psi(z)) / (1 - c psi(0))]. Is this consistent with the measured mu at
  z = 0.886 and with today's clock drift? Claim: `C_MASS_RATIOS_PORTAL_ONLY` (L1). At the card step this becomes a
  new L0 claim `C_MU_DRIFT_ONE_PSI`.
- **A2. Field map.** See section D.
- **A3. Mapping, and who chose each part:**
  - chi = ordinary matter is the author's (2026-11-10);
  - chi = nucleon (the nucleon-number lane) comes from T016, which the author approved;
  - one psi for both roles is the parent action's own content (it has a single psi);
  - "g_c at its upper bound" is an AI choice, and it runs against the author's lean (see the warning above);
  - the psi history at T040's best point (Omega_m = 0.30, psi_i = 0.6, m = 2 H0, xi = -0.003) is AI_FROM_FIELD
    (fitted to DESI DR2 BAO + Pantheon+).

## B. Should there be a card?

- **B1. Has the field answered this?** Partly. The field already uses mu to constrain rolling scalar dark energy:
  - Thompson 2013 (arXiv 1302.5706) [abstract]: methanol at z = 0.88582 requires w + 1 <= 0.001 for the expected
    coupling zeta_mu;
  - Uzan's reviews [recall].
  In those analyses zeta_mu is a free parameter. In UET it is not free: the same g_c sets both the
  equivalence-principle force (MICROSCOPE) and the drift of mu. That link is the only new element here.
- **B2. The rival.** LambdaCDM + Standard Model + GR, with no published parameters to refit: Delta mu / mu = 0 at
  every z, and dmu/dt = 0.
- **B3. Discrimination forecast (disclosed, not blind).**
  - At T040's best point, UET (g_c at the bound) gives Delta mu/mu = -3.3e-7 at z = 0.89 and +4.8e-17 per yr today.
    The rival gives 0.
  - The data values I have already seen:
    - methanol at z = 0.88582: (0.0 +- 1.0) x 1e-7, quoted in Thompson 2013 [abstract];
    - clocks, Lange et al. 2021 (arXiv 2010.06620): -8(36) x 1e-18 per yr [abstract].
  - Expected result: about 3.3 sigma against methanol (FAIL) and about 1.6 sigma against clocks (PASS). The
    UET-minus-rival difference is above 2 sigma for methanol, but the author's own reading (g_c = 0) agrees with the
    rival. So the card is labelled a CONSTRAINT card on g_c (a consistency check), not a "difference" card.
- **B4. Data shape** (values not opened beyond the abstracts):
  - methanol: one absorber (PKS 1830-211, z = 0.886) and one number with its error per paper. Primary source:
    Kanekar 2015, MNRAS, arXiv 1412.7757 (4 lines, PDF 0.20 MB). Later analysis to report but not judge on:
    Muller et al. 2021 (submm methanol) [abstract title only].
  - clocks: one number with its error, Lange et al. 2021, arXiv 2010.06620 (PDF 0.47 MB).
  - H2 at z = 2-4 (about 10 absorbers, a table in Ubachs et al. 2016, arXiv 1511.04476): reported only, since the
    sensitivity there is about 1e-6 [recall].
- **B5. Independence.** mu data were not used to set anything:
  - g_c comes from MICROSCOPE (T016);
  - the psi history comes from BAO + SN (T040);
  - c comes from T016's alpha (MR1 test).
  - No parameter is carried from one system into another that the field knows to differ.

## C. Proposed criteria (frozen only after author approval)

- **Prediction.** T040's best-point history (uet_mass_ratio_drift.report(), g_c = 1.16e-15 eV), evaluated at the
  paper's own redshift and sign convention (Delta mu/mu = (mu_z - mu_0)/mu_0; the convention is to be checked at
  intake). The pull is z = (pred - data) / sigma_data, with statistical and systematic errors added in quadrature
  if both are quoted.
- **PASS:** |z| <= 2 for both the primary methanol value (Kanekar 2015) and the clocks (Lange 2021).
- **FAIL:** |z| > 3 for either one.
- **INCONCLUSIVE:** anything else.
- **Reported, not judged:**
  - the largest g_c that each data set allows on the best-point history;
  - the share of the 200 allowed grid runs that each data set cuts;
  - Muller 2021 and the H2 table.
- **What each outcome would mean:**
  - PASS: the one-psi lane, with g_c as large as MICROSCOPE allows, survives quasar and clock data.
  - FAIL: in the one-psi lane, mu data bound g_c more tightly than MICROSCOPE does. The cause is the added
    assumption (g_c at its upper bound), not the core equation or the frame decision. It moves g_c toward the
    author's own g_c = 0. A rescue that adds a term (for example a separate electron coupling) would be a new L0
    claim that must predict something else first (STANDARD 16.4).
  - INCONCLUSIVE: the data cannot settle it, and we wait for newer methanol or clock results.

## D. Field map (short)

| Source | What it measures | Size | Tag |
|---|---|---|---|
| Lange et al. 2021, PRL 126, 011102 | dmu/dt / mu from Yb+ (E3, E2) vs Cs | -8(36) e-18 per yr | [abstract] |
| Bagdonaite et al. 2013, Science; Kanekar 2015, MNRAS | Delta mu/mu at z = 0.886, methanol, PKS 1830-211 | about 1e-7 | [abstract] / [recall] |
| Muller et al. 2021, A&A | submm methanol toward PKS 1830-211, systematics | to read | [abstract title] |
| Ubachs et al. 2016, RMP colloquium | H2 in about 10 absorbers, z = 2-4.2 | about 1e-6 | [recall] |
| Thompson 2013, MNRAS | mu as a constraint on rolling scalar dark energy (free zeta_mu) | w + 1 <= 0.001 at z = 0.886 | [abstract] |
| Damour & Polyakov 1994; Dvali & Zaldarriaga 2002 | a light scalar links equivalence-principle violation to varying constants | link | [recall] |

Open in the field: whether the methanol line set's systematics (chemistry, excitation) can be trusted at 1e-7;
that is the subject of Muller 2021.

## Downloads to approve (none made)

- arXiv 1412.7757 (Kanekar 2015), PDF, 0.20 MB.
- arXiv 2010.06620 (Lange et al. 2021), PDF, 0.47 MB.
- They go under `docs/data/external/varying_mu/` and are registered in `docs/standard/data_manifest.json`. The
  numbers are then entered by hand into a small CSV, with page and table references.
