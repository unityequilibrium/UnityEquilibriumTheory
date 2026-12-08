# Question brief: can rising bubbles alone balance cooling in real clusters? (EH1, 2026-12-07)

Status: brief only, no card, no data opened. Author: "Test on real clusters" (chat, 2026-12-07). The question, the
mapping and the data sets are AI choices for the author to accept or not.

## A. Question and mapping

- **A1.** If cluster gas is heated only by rising bubbles (wave EH1, `C_BUBBLE_HEATING_PROFILE`), then a bubble at
  projected distance R gives the gas inside the cooling radius only the fraction f = 1 - (p(r_cool)/p(R))^(1/4) of
  its enthalpy. To balance cooling the cavity power must be P_cav = L_cool / f. Does the measured P_cav / L_cool,
  system by system, reach 1/f? New claim, to be registered at L0: `C_BUBBLE_ONLY_BALANCE`.
- **A2.** Field map: `Doc/LITERATURE_MAP_BH_JETS_2026-12-07.md` (rows "jet power measured", "heating balances cooling").
- **A3.** Mapping: AI_FROM_FIELD. Bubble enthalpy 4pV and its adiabatic release are the field's effervescent model
  (Begelman 2001 [recall]); EH1 reproduces it. Nothing here is an AI_GUESS mapping, and nothing is UET-distinct.

## B. Checks

- **B1. Has the field answered it?** Partly. Rafferty et al. 2006 (astro-ph/0605323 [abstract]) and Olivares et al.
  2023 (2306.09829 [abstract]) compare P_cav with L_cool and find balance on average, which assumes all 4pV is
  deposited inside r_cool. I have not found a paper that applies the release fraction f per system; this is
  [recall + one search], not a full literature check, and must be rechecked before the card.
- **B2. Rival.** The field's assumption: P_cav / L_cool = 1 in balance (no free parameter).
- **B3. Forecast before data.** For bubbles at ~0.1-0.3 r_cool and a pressure drop of 2-5 between R and r_cool
  (AI rough range, not data), f = 0.16-0.33, so bubble-only balance needs P_cav / L_cool = 3-6, i.e. +0.5 to +0.8
  dex above the rival. With ~30 systems and a per-system scatter near 0.5-1 dex the mean is known to ~0.1-0.2 dex,
  so the separation would be ~3-5 sigma. **But** the systematic errors on P_cav (bubble age by buoyancy or sound
  speed, 4pV vs larger, shocks adding up to several times, Ubertosi et al. 2023 [abstract]) are about a factor 2-3,
  the same size as the effect. So this can only be a CONSTRAINT card, labelled a consistency check, with the
  systematics stated in the criterion.
- **B4. Data shape (digits not opened).** Rafferty et al. 2006: 33 systems; Table 2 gives P_cav, L_cool per system;
  a per-cavity table (sizes, positions, pV) is described but its columns are not confirmed; r_cool is defined in the
  text (t_cool < 7.7 Gyr) and may not be tabulated. Pressure at r_cool needs a measured profile: ACCEPT (Cavagnolo
  et al. 2009, 239 Chandra clusters) is the candidate; overlap with the 33 not yet checked.
- **B5. Independence.** No parameter is fitted; the exponent 1/4 is fixed by relativistic gas (gamma = 4/3).
- **Exposure.** SEEN_SUMMARY: I know from abstracts that P_cav ~ L_cool on average with large scatter. No table
  digits seen.

## C. What each outcome would mean

- **PASS** (median P_cav / L_cool consistent with 1/f within the stated systematics): bubble release alone can carry
  the heating; the store-to-heat ledger of BH2, JL1, EH1 holds in real systems at L1-L2 level.
- **FAIL** (median well below 1/f, near the rival's 1): one channel is not enough; most heat inside r_cool must come
  from another channel (sound, shocks, cosmic rays, mixing) or the systems are not in balance now. This hits the
  added assumption (one channel), not UET's core equation or the mapping.
- **INCONCLUSIVE**: the two are within the P_cav systematics; this is the likely outcome given B3.

## Before a card

1. Author: accept this question, or not (B3 says the systematics are as large as the effect).
2. Downloads (ask first): Rafferty 2006 tables (VizieR or journal), ACCEPT profiles. Then confirm columns and overlap.
3. Then register `C_BUBBLE_ONLY_BALANCE` at L0 and draft the card with numeric pass/fail.

## Intake (2026-12-07, after the author accepted the brief and the downloads)

- Rafferty et al. 2006 tables kept as `docs/data/external/clusters/rafferty2006/rafferty2006_tables_2_a1_a2.txt`
  (manifest `RAFFERTY2006_CAVITY_TABLES`). Columns confirmed with digits masked: Table 2 has P_cav,tot, L_cool and
  r_cool per system; Table A1 has each cavity's a, b, projected R and pV, so the pressure at each cavity is pV / V;
  Table A2 has the central kT and n_e. Footnotes say P_cav is a lower limit (shocks, buoyancy age).
- ACCEPT refused automated access (bot protection); it was not bypassed. So p(r_cool) has no measured profile here.
  Proposed route for the card: the gas at r_cool has t_cool = 7.7 Gyr by the paper's definition, which fixes its
  pressure from its temperature and the cooling function: p ~ (kT)^2 / Lambda(T). T(r_cool) is taken as 1x and 2x the
  central kT (cool-core range, AI choice) and both must agree for PASS or FAIL. Because f uses p^(1/4), a factor 2 in
  p moves the result by ~19%. If the author can download ACCEPT profiles by hand, they would replace this route.
