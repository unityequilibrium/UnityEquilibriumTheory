# Question brief: does any cool core form stars faster than the loop's ceiling allows? (SF1 card, 2026-12-08)

Status: brief only, no card, no data downloaded. Author: "ร่างบันทึกคำถามการ์ด" (chat, 2026-12-08) after wave SF1.
The question, the scope cut and the criteria are AI proposals for the author to accept or change with the card.
Sources: [abstract] = arXiv abstract read 2026-12-08 (1803.04972); [recall] = from memory, reread before the card.

## A. Question and mapping

- **A1.** Wave SF1 (`C_STARS_LOWER_THE_FLOOR`, L1) gives a ceiling: the gas that forms stars must first condense,
  and only lifted gas condenses, so s < eps - f = 5/8 eta_lift - f. With eta_lift <= 1 (lifted mass at most the
  mass the cavities displace) the ceiling is s < 0.625 - f. Question: does any cooling-fed central galaxy form
  stars at a larger share of its cooling rate? New claim at L0: `C_STAR_SHARE_BELOW_CEILING`.
- **A2.** Field map: `Doc/LITERATURE_MAP_BH_JETS_2026-12-07.md`. Data: McDonald, Gaspari, McNamara & Tremblay 2018
  (ApJ 858, 45; arXiv 1803.04972): 107 systems, cooling rate from Chandra, SFR combined from >330 literature
  estimates with a systematic error per system [abstract].
- **A3.** Mapping: s = SFR / (dM/dt) is the field's own ratio (AI_FROM_FIELD). The ceiling uses CV1's displaced
  share 5/8 (cavity enthalpy 4pV replacing the cooling enthalpy 5/2 kT, gamma = 4/3) and f = 2.648e-3 (CF1 median,
  Rafferty et al. 2006 data, eta_jet = 0.1). Added assumption (AI): eta_lift <= 1. Note: eta_lift (lifted /
  displaced mass, CV1) is not eta_jet (jet efficiency, CF1). Not UET-distinct.

## B. Should there be a card?

- **B1. Has the field answered it?** No ceiling of this kind is quoted, as far as I know. The field measures s
  (1.4 +/- 0.4 % for dM/dt > 30 Msun/yr, intrinsic scatter 0.52 dex [abstract]) but does not bound it.
- **B2. Rival.** Precipitation / chaotic cold accretion (Voit et al. 2015; Gaspari et al. 2013 [recall]) gives no
  upper bound on s from the cavities; in the rival any s up to 1 is allowed. So the rival cannot fail this test.
- **B3. Discrimination forecast (disclosed, not blind).** I know the median (1.4 %) and the scatter (0.52 dex).
  A log-normal at 1.4 % with 0.52 dex puts the ceiling 0.625 at +3.2 sigma: about 0.1 % of systems, so with
  roughly 50-70 systems above 30 Msun/yr I expect 0 above the ceiling. The source finds a slope above unity, so the
  strongest cool cores sit higher than the median and the real tail is fatter than this estimate. Expected outcome PASS; information gain small.
  Below 2 sigma separation from the rival on any single number: this is at most a **CONSTRAINT card labelled a
  consistency check**. It can fail only if a strong cool core forms stars at > 62 % of its cooling rate.
- **B4. Data shape (digits not opened).** 107 systems; the paper has 6 tables [abstract]; I recall one table with
  SFR and dM/dt per system with errors, to be confirmed in the source before the card. Systems above 30 Msun/yr:
  count unknown until opened (my guess 50-70, AI).
- **B5. Independence.** The ceiling uses CV1 (no data), CF1's f (Rafferty et al. 2006, a different measurement) and
  no star data. Scope cut decided now, before opening: only systems with dM/dt > 30 Msun/yr, because the source
  itself says star formation below that is fed by recycled galaxy gas, not by cooling [abstract].

## C. Proposed criteria (frozen only after author approval)

- Statistic: N_over = number of systems with dM/dt > 30 Msun/yr whose s_i minus 2 sigma_i exceeds 0.625 - f
  (sigma_i from the table's SFR systematic error and dM/dt error combined in log).
- **PASS**: N_over = 0. **FAIL**: N_over >= 2. **INCONCLUSIVE**: N_over = 1, or fewer than 20 systems in the
  subset, or no per-system errors in the table.
- Reported, not judged: the smallest eta_lift the data allow, eta_min = 8/5 (max_i s_i + f).
- Meaning: PASS = the cavity ceiling is consistent with every cooling-fed system (weak, expected). FAIL = more stars
  form than the cavities can lift: it hits the added assumption eta_lift <= 1 or CV1's displaced share (cavity
  enthalpy balance), not the core equation. A FAIL could also come from SFR estimates that count gas not from
  cooling (data).

## Data intake (ask first)

McDonald et al. 2018 per-system table, from the arXiv TeX source (1803.04972, tarball, size unknown, probably a
few MB) or the journal's machine-readable table. Saved under `docs/data/external/clusters/mcdonald2018/`, sha256 in
`docs/standard/data_manifest.json`, exposure SEEN_SUMMARY (median and scatter known from the abstract).

## Honest view

This card is cheap and almost sure to pass; it adds little. A sharper test needs eta_lift itself: uplifted cold
gas mass against the gas the cavities displace, system by system (ALMA molecular gas behind bubbles, McNamara et
al. 2016; Russell et al. 2019 [recall]). With eta_lift measured, the ceiling becomes s < 5/8 eta_lift - f per
system, which could fail.
