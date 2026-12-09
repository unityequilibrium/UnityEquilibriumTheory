# Question brief: does the one-slot seed survive the measured spectral index? (T048, 2026-12-09)

Status: brief only, no card, no data downloaded. Author: "Draft T048" (chat, 2026-12-09) after waves HE1 and RH1.
Question, data choice and criteria are AI proposals for the author to accept or change together with the card.
Sources: [abstract] = abstract or search snippet read 2026-12-09; [recall] = memory, to be reread.

## A. Question and mapping

- **A1.** With one slot per Planck area (mu = 1, the 4 pi seed; HE1: one classical degree of freedom per Planck
  area), Padmanabhan's count fixes the e-folds between pivot exit and the end of inflation, N_* = 53.68 for any
  reheating (RH1). In the slow-roll attractor class (Starobinsky R^2, Higgs inflation, alpha-attractors),
  n_s = 1 - 2/N_*. Question: is that n_s consistent with the measured n_s? New claim at L0: `C_SEED_SPECTRAL_INDEX`
  (from `C_SEED_REHEATING` and `C_SLOT_ONE_PLANCK`).
- **A2.** Field map: no inflation literature map exists. Short map in section D below (AI, from memory, to be checked
  against the papers when they are opened).
- **A3.** Mapping: mu = 1 is the author's (one Planck sphere, 2026-12-04) with HE1's reading; the count is
  Padmanabhan's (AI_FROM_FIELD); the attractor class is an AI choice of inflation class, declared now, before data.
  The card tests only this class. Other classes (for example n_s = 1 - 3/N_* hilltop) are not covered, and a FAIL may
  not be rescued by switching class after the fact (STANDARD 16.4).

## B. Should there be a card?

- **B1.** The field has answered a nearby question: ACT DR6 papers compare Starobinsky-type models with n_s, using
  N_* = 50-60 as a reheating-dependent range [recall]. The field does not fix N_*; the 4 pi count does. So the
  question "attractor class with N_* = 53.7" is not answered by the field, but the answer can be read almost
  directly from its n_s.
- **B2. Rival.** The field's attractor class with N_* left free in 50-60: n_s = 0.960-0.967.
- **B3. Forecast (disclosed, not blind).** UET predicts n_s = 0.9627-0.9635 (N_* = 53.68-54.83: the upper end allows
  H at pivot exit to differ from H at the end, V_*/rho_end up to 10, AI choice). I already know the n_s values:
  ACT DR6 P-ACT-LB 0.974 +- 0.003 [abstract snippet], Planck 2018 0.9649 +- 0.0042 [recall]. So the expected outcome
  is FAIL against ACT DR6 (about 3.4 sigma) and PASS against Planck 2018. The UET-minus-rival difference is below
  2 sigma, so this is a CONSTRAINT card, labelled a consistency check, not a "difference" card.
- **B4. Data shape (values not opened beyond the abstract).** ACT DR6 Louis et al. 2025, arXiv 2503.14452: a
  parameter table with n_s for P-ACT, P-ACT-L, P-ACT-LB [recall]; source archive 7.6 MB. Planck 2018 X (inflation),
  arXiv 1807.06211: n_s in its abstract and tables; source archive 32.6 MB. One number with error per data set.
- **B5. Independence.** n_s was not used to fit anything in the Lambda line (mu came from the author, the count from
  Padmanabhan). P-ACT-LB includes DESI DR1 BAO; DESI DR2 fitted psi in T040/T041. To keep the comparison clean the
  primary data set is P-ACT (CMB spectra only, no BAO); P-ACT-LB and Planck 2018 are reported, not judged.

## C. Proposed criteria (frozen only after author approval)

- Prediction band: n_s in [0.9627, 0.9635]. Pull z = (n_s,pred - n_s,data) / sigma_data, using the end of the band
  closest to the data.
- **PASS:** |z| <= 2 for P-ACT.
- **FAIL:** |z| > 3 for P-ACT.
- **INCONCLUSIVE:** 2 < |z| <= 3.
- Reported, not judged: z for P-ACT-LB and Planck 2018 (TT,TE,EE+lowE+lensing).
- What each outcome means:
  - PASS: the 4 pi seed with one classical degree of freedom per Planck area is consistent with the CMB in the
    attractor class.
  - FAIL: in the attractor class the seed needs more e-folds than mu = 1 gives. The cause would be one of: the
    count of 1/2 k T per Planck area (HE1, theory), Padmanabhan's identification of the mode count with N_sur
    (mapping), or the attractor class (added assumption). It does not touch VD1/UM1 (only differences of vacuum
    energy act) or DC1.
  - INCONCLUSIVE: data not precise enough; wait for Simons Observatory.

## D. Field map (short, [recall])

| Model | n_s | r | N_* |
|---|---|---|---|
| Starobinsky R^2, Higgs inflation | 1 - 2/N | 12/N^2 | 50-60 by reheating |
| alpha-attractors | 1 - 2/N | 12 alpha/N^2 | same |
| quartic hilltop | about 1 - 3/N | very small | same |
| quadratic, natural | ruled out by r and n_s (Planck 2018) | | |

## E. Downloads needed (author permission)

1. ACT DR6 Louis et al. 2025, arXiv 2503.14452 source archive, 7.6 MB (keep only the parameter table with n_s).
2. Planck 2018 X, arXiv 1807.06211 source archive, 32.6 MB (keep only the table or line with n_s).

Each is to be stored as an extract under `docs/data/external/cosmology/cmb_ns/` and hash-locked in the manifest.
The full archives are not kept.
