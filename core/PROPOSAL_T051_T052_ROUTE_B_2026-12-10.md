# Question brief: route B against MICROSCOPE and against m_p/m_e (T051, T052, 2026-12-10)

Status: brief and draft cards. The author asked "Draft route-B cards" (chat, 2026-12-10) after waves NP1-NP3. The data
choice and the criteria are AI proposals, copied from T016 and T050 so that only the physics changes. The author
approves or changes them with the cards.

## Author-frame warning

The author's lean is g_c = 0: space structure is not a fifth force (2026-11-17, `core/AUTHOR_PROPOSITION.md` section 4).
With g_c = 0 route B gives eta = 0 and Delta mu = 0, like the field. T051 only bounds g_c. T052 tests the opposite lane
(one psi as both dark energy and portal, with g_c at its largest allowed value), as T050 did. No outcome separates the
author's UET from the field.

## A. Question and mapping

- **A1.**
  - T051: in route B, how large may g_c be given MICROSCOPE's eta(Ti, Pt)? Claim `C_T051_ROUTE_B_MICROSCOPE_G_C` (new, L0), built on `C_MATERIAL_PSI_CHARGE`.
  - T052: with g_c at that bound and T040's psi history, does route B's mu drift stay within methanol (z = 0.886) and clock data? Claim `C_T052_ROUTE_B_MU_DRIFT` (new, L0), built on `C_MU_ROUTE_B`.
- **A2. Field map.** Damour and Donoghue 2010 (dilaton charges); varying-mu constraints on rolling scalars (Thompson 2013, Uzan's review) as in the T050 brief; MICROSCOPE 2022 as in T016.
- **A3. Mapping, and who chose it:**
  - route B and "gauge as given" are the author's (2026-12-10);
  - holding the gauge couplings at a high scale (so Lambda_3 and alpha move with fermion masses) is an AI reading of "as given";
  - the binding sensitivity is AI_FROM_FIELD (Damour-Donoghue eq. 58);
  - m_chi = m_N normalisation, Earth's charge = Q(TA6V), and g_c at its bound in T052 are AI choices;
  - the psi history is AI_FROM_FIELD (T040, fitted to DESI DR2 + Pantheon+, no mu data).

## B. Should there be cards?

- **B1.** The field already bounds dilaton couplings with MICROSCOPE and with mu, with the couplings free. In route B the couplings are not free: one g_c fixes both, with charges from the action and published inputs. That link is the only new element.
- **B2. Rival.** LambdaCDM + Standard Model + GR: eta = 0, Delta mu = 0.
- **B3. Discrimination forecast (disclosed, not blind).** All the data were read in full for T016 and T050.
  - T051: route B gives eta <= 0, and MICROSCOPE's eta = (-1.5 +- 2.7)e-15 leans to that side. So the bound comes from eta >= -7.0e-15 (T016 used eta <= +4.0e-15). Hand estimate: alpha_max about 1.4e-11 and g_c_max about 1.9e-15 eV at long range, about 1.65 times T016's g_c. Expected PASS (a constraint: g_c = 0 is allowed).
  - T052: c grows by 1.65 and mu moves with -0.696 Delta ln s. Hand estimate: Delta mu/mu about +3.7e-7 at z = 0.886, against the methanol three-line fit (-3.5 +- 2.0)e-7. That is a pull of about +3.6 sigma: **expected FAIL**. Clock pull about -1.3 sigma.
  - So the T050 PASS turns into an expected FAIL under route B, because the sign flips. I disclose this before approval. It is the reason the card matters.
- **B4. Data shape.** The same files as T016 (`MICROSCOPE22_ETA_COMPOSITION`, one eta value plus alloy rows) and T050 (`KANEKAR2015_METHANOL_MU`, `LANGE2021_CLOCK_MU_DRIFT`, one number each). No new downloads.
- **B5. Independence.**
  - None of these data were used to fit or calibrate the route-B charges (sigma terms and binding come from QCD and nuclear papers).
  - T052 uses T051's bound, from other data.
  - The psi history was fitted to BAO and supernovae, not to mu.

## C. What each outcome would mean

- **T051.**
  - PASS (expected): a route-B bound on g_c; T016 stays as the old-lane record.
  - FAIL: only if MICROSCOPE required eta > 0 at more than 2 sigma, which route B cannot give. That would hit route B's binding charges (mapping or input).
  - INCONCLUSIVE: if the composition rows are wrong by more than 20 percent in dQ.
- **T052.**
  - PASS: route B with one psi at the bound survives.
  - FAIL (expected): the added assumptions are refuted together (one psi as both dark energy and portal, g_c at its bound, T040 history). This is not a failure of the core equation or of route B itself, and it pushes toward the author's g_c = 0. It also means the T050 PASS was a property of the old lane.
  - INCONCLUSIVE: between 2 and 3 sigma.
- **Alternative form for T052 (author's choice).** Turn T052 into a constraint: the largest c that methanol allows in route B. The expected answer is about 7 times tighter than MICROSCOPE. The present draft keeps T050's form, so the two cards compare directly.
