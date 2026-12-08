# Question brief: are the nuclei of MS 0735.6+7421 and Zw 3146 too faint for an accretion-fed jet? (DE1, 2026-12-07)

Status: brief only, no card, no data opened. Author: "ร่างการ์ดทดสอบ" (chat, 2026-12-07) after wave DE1. The question,
the mapping and the data set are AI choices for the author to accept or not. Sources read: [abstract] = abstract read
2026-12-07; [full text] = read; [recall] = from memory, must be reread before the card.

## A. Question and mapping

- **A1.** PB1 found that two systems, MS 0735.6+7421 and Zw 3146, cannot pay their jets with cold gas through a disc
  even at MAD efficiency, so it sent them to the spin store; that came from disc capacity, not from their nuclei.
  DE1 (`C_NUCLEUS_LIGHT_FORECAST`) says an accretion-fed MAD jet would make these nuclei shine at
  L_bol >= 1.2e44 (MS 0735) and >= 3.1e43 erg/s (Zw 3146), while the spin store gives <= 2e37 and <= 4e39.
  Question: is each measured nucleus too faint for the accretion-fed MAD jet? A second, independent line (nuclear
  light) checked against the first (disc capacity). New claim, to be registered at L0: `C_SPIN_PAIR_NUCLEI_FAINT`.
- **A2.** Field maps: `Doc/LITERATURE_MAP_BH_JETS_2026-12-07.md` (rows "jet power measured", "where the hole gets its
  fuel"); radiative efficiency from Xie & Yuan 2012 (1207.3113 [full text]), in `uet_nucleus_light.py`.
- **A3.** Mapping: AI_FROM_FIELD. The minimum accretion rate for an accretion-fed jet, Mdot = P_cav / (1.4 c^2), uses the
  field's largest MAD efficiency (Tchekhovskoy et al. 2011 [abstract]); the light per accreted mass is Xie & Yuan's
  fit. The card uses only these, not PB1's class rules (those were AI thresholds). Not UET-distinct: it tests the
  store / income ledger that UET shares with the field.

## B. Checks

- **B1. Has the field answered it?** Partly. Russell et al. 2013 (1211.5604 [abstract]) compare nuclear X-ray light
  with the cavity accretion rate for 57 central galaxies and find a correlation with large scatter. McNamara et al. 2009
  [recall] read the faint nucleus of MS 0735.6+7421 as a sign the jet may draw on spin. What is new here: the
  per-system lower bound from a named efficiency model, and the cross-check against PB1's disc-capacity result. For
  MS 0735 the outcome may be "UET reproduces the field's reading"; that is stated now, before the data.
- **B2. Rival.** The same field model with no refit: an accretion-fed MAD jet at eta = 1.4 with Xie & Yuan efficiency
  (delta 1e-3 to 0.5). The card asks whether data exclude it; there is no separate UET prediction to compare.
- **B3. Forecast before data.** Bolometric to 2-10 keV: L_bol = kappa_X L_X, kappa_X ~ 16 for low-luminosity nuclei
  (Ho 2009 [recall], to be reread), range 5-50 used in the criteria. So the MAD floor in 2-10 keV is
  ~2.4e42-2.4e43 (MS 0735) and ~6e41-6e42 erg/s (Zw 3146). Nuclear light varies by 2-10 over months to years
  (Russell et al. 2013 [abstract]); a factor 10 is allowed. The MAD and spin bands are ~6.7 and ~3.9 dex apart in
  bolometric light, more than kappa_X (1 dex) and variability (1 dex) together, so the data can decide if the nucleus is
  detected or its upper limit is deep enough. How deep the limits are is not known before opening the table.
- **B4. Data shape (digits not opened).** Russell et al. 2013: 57 galaxies, about half detected, the rest upper limits
  [abstract]; a table of nuclear X-ray flux or luminosity per galaxy is expected but its columns, energy band and
  whether MS 0735.6+7421 and Zw 3146 are in it are not confirmed. Cavity powers there may differ from Rafferty et
  al. 2006; the card uses Rafferty's P_cav (already in the manifest) so the forecast stays fixed.
- **B5. Independence.** No parameter is fitted. The two systems were picked by PB1 from disc capacity and cold-gas
  fraction (CF1, LS1), which never used nuclear light.
- **Exposure.** SEEN_SUMMARY: Russell's abstract (correlation, half detected, variability) and McNamara 2009 [recall]
  (MS 0735 nucleus faint). No table digits seen.

## C. What each outcome would mean (criteria to fix in the card)

- **PASS** for a system: measured L_X (or its upper limit) times kappa_X = 50 times variability 10 stays below the DE1
  MAD floor. An accretion-fed jet cannot pay this system's jet; the nucleus agrees with PB1. It supports the spin
  store as the payer, but does not prove it (a lower P_cav or another fuel route was not ruled out).
- **FAIL** for a system: measured L_X times kappa_X = 5, divided by variability 10, reaches the MAD floor. The nucleus
  is bright enough for accretion feeding, so the nucleus gives no support for the spin store and PB1's spin-store
  assignment is contradicted by a second line. This hits the added assumption (disc capacity, CF1/LS1 inputs), not
  UET's core equation. A bright nucleus could also be jet light (Russell 2013 [abstract]), so FAIL cannot rule out the
  spin store; it removes the nucleus evidence for it.
- **INCONCLUSIVE**: between the two, or the system is not in the table, or the upper limit is too shallow.
- The card's verdict: PASS if both systems PASS; FAIL if either FAILs; otherwise INCONCLUSIVE.

## Before a card

1. Author: accept this question and the two-system scope (or ask for all 20 as a descriptive table, not a verdict).
2. Downloads (ask first): Russell et al. 2013 table (arXiv 1211.5604 PDF, about 1.2 MB, or its TeX source). Then confirm
   columns, band and overlap with digits masked, and reread Ho 2009 for kappa_X.
3. Then register `C_SPIN_PAIR_NUCLEI_FAINT` at L0 and draft the card with these numbers.

## Search for deeper limits after T046 (2026-12-07, INCONCLUSIVE)

Author: "หาค่าขีดบนที่ลึกกว่า". No values read: the two papers below were fetched as HTML to a scratch folder and searched
with all digits masked. Any deeper limit can only feed a new card on data T046 did not use; T046 itself stays as run.

- MS 0735.6+7421: Vantyghem et al. 2014 (1405.6208, ~450 ks Chandra [search excerpt]) excludes point sources from its
  maps and gives no nuclear X-ray limit in the text; it cites a far-UV non-detection of a nuclear source (McNamara et
  al.). Russell et al. 2013 already used an exposure above 100 ks for this system (digits masked), probably the same
  deep data, so a much deeper published limit is unlikely.
- Zw 3146: Vantyghem et al. 2021 (2102.02300, ALMA CO and archival Chandra) gives no nuclear X-ray limit. Two facts from
  it matter for T046 and PB1 [abstract + masked text]: (1) the title reports a displaced AGN, a radio continuum source
  off the gas peak, so a limit taken at the galaxy centre may not sit on the hole; (2) the abstract gives a molecular
  gas supply of 5e10 M_sun confined to the centre, so cold gas is plentiful; PB1's problem for this system was the disc
  inflow ceiling, not the gas supply.
- One more search for later BCG nuclear samples found nothing that names these two systems.
- Remaining route: the Chandra Source Catalog 2.1 stacks all archival observations and gives source fluxes or limiting
  sensitivity at a position. Querying it is a data download (needs the author's permission) and must be done before
  any new card, with the AGN position for Zw 3146 taken from the radio source, not the galaxy centre.

## Chandra Source Catalog search (2026-12-07, author: "อนุญาตให้ค้น CSC")

The CXC TAP service timed out from this machine and the CDS resolver returned an "unavailable" page; neither was
bypassed. HEASARC's copy of the catalogue (CSC v2.2, table `csc`) and its observation list (`chanmaster`) answered.
Positions: MS 0735.6+7421 from the radio source 4C +74.13 (NED lookup, RA 115.43494, Dec 74.24457); Zw 3146 from the
ALMA continuum source (Vantyghem et al. 2021, 10:23:39.5948 +04:11:11.03, about 0.7 arcsec from the galaxy centre, so
the displacement is smaller than a Chandra point source and does not move the T046 limit). Fluxes were printed with
digits masked; no values were read and nothing was saved to the repository.

- MS 0735.6+7421: archive holds about 480 ks of ACIS-I imaging (9 observations). Within 5 arcsec the catalogue has one
  source 1.3 arcsec from the radio core, flagged extended, with a measured flux, so it is mostly the cool-core gas peak,
  not a nuclear point source, and a second extended source 4.7 arcsec away with no flux. No point-source detection.
- Zw 3146: archive holds about 87 ks of ACIS-I imaging (2 observations) plus a 168 ks HETG grating observation. Within
  5 arcsec the catalogue has only one extended source, 3.1 arcsec away, with no flux. No point-source detection.
- The catalogue gives detections, not upper limits; limiting-sensitivity maps are served only by the CXC service that
  timed out.
- What this means for a new card (AI estimate, no values read): Zw 3146 would need a limit about 400 times deeper than
  Russell et al. 2013's (T046 margin -2.6 dex). The archive has about twice the exposure Russell used, which can deepen
  a limit by a factor of about 1.4-2, so no Chandra archive analysis can decide Zw 3146. MS 0735.6+7421 needed a factor
  2 (margin -0.30 dex); a full stack of all 480 ks might reach it, but that needs raw-data reduction (CIAO, several GB),
  which is outside this repository's tools and disk.
