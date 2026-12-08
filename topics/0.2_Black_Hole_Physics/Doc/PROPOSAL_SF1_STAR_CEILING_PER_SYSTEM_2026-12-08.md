# Question brief: per cluster, does star formation stay below the lifted share? (SF1 card, per system, 2026-12-08)

Status: brief only, no card, no data downloaded. Replaces the sample-wide version
`Doc/PROPOSAL_SF1_STAR_CEILING_CARD_2026-12-08.md` (kept; that version used eta_lift <= 1 and expected a PASS with
little information). Author: "หาข้อมูล η_lift ก่อน", then "เขียนใหม่รายระบบ" (chat, 2026-12-08). Question, sample
cut, error rule and criteria are AI proposals for the author to accept or change together with the card.
Sources: [abstract] = abstract read 2026-12-08; [recall] = memory, to be reread.

## A. Question and mapping

- **A1.** In the loop (CV1, LD1, SF1) stars can form only from gas that condenses, and only lifted gas condenses,
  so for each cluster s_i < eps_i - f, where s_i = SFR_i / Mdot_cool,i and eps_i = Mdot_lifted,i / Mdot_cool,i.
  Question: in clusters where both are measured, is the star share below the lifted share? New claim at L0:
  `C_STAR_SHARE_BELOW_LIFTED_SHARE` (from `C_STARS_LOWER_THE_FLOOR`).
- **A2.** Field maps: `Doc/LITERATURE_MAP_UPLIFTED_MASS_2026-12-08.md`, `Doc/LITERATURE_MAP_BH_JETS_2026-12-07.md`.
- **A3.** Mapping AI_FROM_FIELD: s_i is the field's ratio (McDonald et al. 2018); eps_i is the field's hot outflow
  rate over its cooling rate (Kirkpatrick & McNamara 2015, both from their tables, same paper for numerator and
  denominator). f = 2.648e-3 (CF1 median, Rafferty et al. 2006); it is below 3 % of the expected eps, so per-system f
  is not needed. Not UET-distinct: the field's uplift picture (McNamara et al. 2016 [abstract]) also makes stars
  from lifted gas, so it implies the same bound without writing it; UET adds only the ledger that states it.

## B. Should there be a card?

- **B1.** The field has not tested s_i < eps_i per cluster, as far as I know; both numbers exist in separate papers.
- **B2. Rival.** Precipitation without uplift (Voit et al. 2015; Gaspari et al. 2013 [recall]): stars from gas that
  condenses in place, no link to the lifted share, so any s_i is allowed. The rival cannot fail; UET's ledger can.
- **B3. Forecast (disclosed, not blind).** I know: eps = 10-20 % in Kirkpatrick & McNamara's 16 uplift clusters
  [abstract]; s median 1.4 %, scatter 0.52 dex, slope above one [abstract]. Then P(s_i > 0.1) is about 5 % for a
  typical system, more for the strongest cool cores. From memory the strongest (Abell 1835, Phoenix) form stars at
  roughly 0.1-0.3 of their cooling rates [recall]; if such a cluster is in the overlap, FAIL is possible.
  Expected: PASS more likely than FAIL, but not certain. This is a CONSTRAINT card, labelled a consistency check.
- **B4. Data shape (digits not opened).** Kirkpatrick & McNamara 2015: 29 clusters, uplift detected in 16; a
  per-cluster table of iron radius, outflow mass and rate and cooling rate is expected [recall]; arXiv 1507.05973,
  782 KB source. McDonald et al. 2018: 107 systems, 6 tables [abstract]; arXiv 1803.04972, 133 KB source. Overlap
  unknown until opened; both are Chandra cool-core samples, guess 8-16 clusters (AI).
- **B5. Independence.** s_i (star light) and eps_i (X-ray metallicity) are separate measurements; the bound uses no
  fitted parameter. Shared input: both divide by a Chandra cooling rate, computed differently; the card uses each
  paper's own cooling rate for its own ratio, so a cooling-rate error does not cancel and is carried in the errors.

## C. Proposed criteria (frozen only after author approval)

- Sample, fixed before opening: clusters with uplift detected in Kirkpatrick & McNamara 2015 and present in McDonald
  et al. 2018 with Mdot_cool > 30 Msun/yr (the source says SFR below that is fed by old galaxy gas [abstract]).
  Clusters without detected uplift are left out (their eps is not measured).
- Per cluster: d_i = log10(s_i) - log10(eps_i - f); sigma_i from the tables' errors in log; where an outflow rate
  has no error, use 0.3 dex (a factor 2, AI choice stated now, because it depends on the assumed uplift time).
- Statistic: N_over = number of clusters with d_i > 2 sigma_i.
- **PASS**: N_over = 0. **FAIL**: N_over >= 2. **INCONCLUSIVE**: N_over = 1, or fewer than 6 clusters in the overlap.
- Reported, not judged: the largest d_i; the number with eps_i > 0.625 (that would break eta_lift <= 1 in CV1).
- Meaning: PASS = in every measured cluster the stars stay below the gas the cavities lift, as the loop needs.
  FAIL = stars form faster than the measured lifting: it hits the mapping "only lifted gas forms stars" (stars may
  form from gas that condenses without uplift, or from old galaxy gas), not the core equation. It could also come
  from the outflow-rate model (uplift time) or from timescale mismatch (eps over ~1e8 yr, SFR over 1e7-1e8 yr).

## Data intake (ask first)

1. Kirkpatrick & McNamara 2015 table: arXiv 1507.05973 TeX source (782 KB) -> `docs/data/external/clusters/kirkpatrick2015/`.
2. McDonald et al. 2018 table: arXiv 1803.04972 TeX source (133 KB) -> `docs/data/external/clusters/mcdonald2018/`.
Raw files keep only the tables; sha256 in `docs/standard/data_manifest.json`; exposure SEEN_SUMMARY for both.
After download: confirm columns and the overlap count with digits masked, before the card is drafted.
