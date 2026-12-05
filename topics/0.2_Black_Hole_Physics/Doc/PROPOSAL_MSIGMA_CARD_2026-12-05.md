# Question brief (STANDARD §16.2): M-sigma to data (2026-12-05)

> Topic 0.2 · drafted by Claude after the author chose "M-sigma Test Card" · no data opened or downloaded · **verdict: no difference card**

**A1 question.** Does the hole-mass threshold of `C_HOLE_FEEDBACK_MSIGMA` (MS1), M_sigma = f_g kappa sigma^4 / (pi G^2) ~ 3.1e8 M_sun at 200 km/s, agree with measured hole masses and bulge dispersions?
**A2 field map.** `Doc/LITERATURE_MAP_M_SIGMA_2026-12-04.md` (rivals A momentum, A' energy, B merger averaging, C two modes).
**A3 mapping.** "Wind = energy flowing through; cooled wind burns, push passes" to King's shell: `AI_FROM_FIELD` (MS1 reduces exactly to King 2003 / King & Nealon 2020 eq. 2). f_g = 0.16, kappa, eta are borrowed from the field, not derived from UET.

**B1 already answered? Yes.** King & Nealon 2020 (passages read) already set this same formula against the Kormendy & Ho 2013 sample and state it matches without fitting. MS1 reproduces their eq. 2 to 4 %. By §16.2 B1 this is recorded as L1 "UET reproduces King" (done: MS1), with no card.
**B2 rival.** King's M_sigma with published f_g: identical to MS1. Rival B (merger averaging) gives no normalization at all.
**B3 discrimination forecast.** UET minus King = 0 by construction, far below 2 sigma for any data set. **No difference card is allowed.** At most a `CONSTRAINT` consistency check.
**B4 data shape (digits not opened).** KH13 Tables 2-3, ~85 galaxies, tables with per-object errors (from the map); dwarfs 15 points; JWST AGN ~20-30.
**Disclosure.** The data are not blind: from AI memory, KH13's fitted normalization is close to 3e8 M_sun at 200 km/s. A consistency check would therefore have a result known in outline before running. That is a further reason not to spend a card on it.
**B5 independence.** f_g = 0.16 is a field value tied to bulge gas fractions; using it for dwarfs or z = 4-7 hosts would extend a calibrated value to cases the field knows differ.

**C what outcomes would mean (if a consistency card were run anyway).** PASS: the borrowed King normalization fits; says nothing for UET over King. FAIL: hits the added assumptions (f_g, kappa, isothermal bulge), not the core equation or the mapping. INCONCLUSIVE: scatter 0.3 dex vs a fixed-slope line.

**What would make a card worth drafting.** A number the chain gives that King does not, fixed before the data. The one in reach: ZR1 says the shocked wind is mostly burned only inside ~23-25 pc and mostly kept beyond ~100 pc (q = 0.09-0.17). King's threshold assumes the cooled regime out to where the shell escapes. Deriving the threshold (slope and normalization) with ZR1's burned share instead of the one-temperature Compton assumption would give such a number. The field has related work (Zubovas & King 2012, Faucher-Giguere & Quataert 2012, recalled only); a wave must read them first and show what differs.

Big picture: this brief closes "M-sigma to data now" honestly; the store/burn/pass chain (BH2 -> MS1 -> WC1...ZR1) must first produce its own threshold before data can judge it.
