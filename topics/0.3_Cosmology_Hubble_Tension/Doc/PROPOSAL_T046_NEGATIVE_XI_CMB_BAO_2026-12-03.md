# Question brief: negative xi_c against CMB + BAO (T046, not drafted)

Date: 2026-12-03. Drafted by Claude. Status: the brief stops at B1/B3; no Test Card drafted (STANDARD §16.2).
The author asked for the card ("Card: ξ<0 vs CMB+BAO", chat, 2026-12-03). The number T045 was the unrun QH1 card, so this is T046.

**A1 Question.** Does psi with a negative curvature coupling (C_QH3_NEGATIVE_XI_EARLY_GRAVITY, L1) fit Planck + ACT DR6 CMB
spectra and DESI DR2 BAO better than LambdaCDM, inside Cassini and lunar laser ranging?

**A2 Field map.** `LITERATURE_MAP_HUBBLE_TENSION_2026-12-03.md`, plus Ye 2026 read in full today (below).

**A3 Mapping.** psi is UET's phi, with F = 1 + xi_c psi^2 from the parent action; m_psi = lambda_psi = 0 in QH3. Chosen by the AI
from the field (AI_FROM_FIELD): with xi_c < 0 the model is Ye's Thawing Gravity without its potential.

**B1 Has the field answered it? Mostly yes.** Ye 2026 (PRD 114 L061301, arXiv:2411.11743v3 [ตอน]), "Thawing Gravity":
- Action M_p^2/2 [1 - xi (phi/M_p)^2] R + X - Lambda e^(-lambda phi/M_p). That is UET's F with xi_c = -xi, a different potential, no matter portal.
- Fit: Planck PR4 CamSpec TTTEEE, Planck 2018 low-l, PR4 lensing, DESI DR2, Pantheon+ with and without SH0ES. hEFTCAMB with modified BBN and N_eff.
- Results: log10 xi = -2.8 +0.4 -0.3; G_early/G_N - 1 = 5 +- 1 percent. Delta chi2 against LambdaCDM is -12.2 without SH0ES and -36.5 with SH0ES (ln B = +12.1).
- Ye states that the percent-level change in G may violate solar-system bounds. Ye adds a kinetic term X^2/(M_p^2 mu^2) to screen it (appendix, Fig. 4).
- Earlier work: early-only nonminimal coupling cannot resolve the H0 tension without the late thawing (Ye's refs 38-40, 52, 54; Ballardini et al. 2020 [บทคัดย่อ]).

**B2 Rival.** LambdaCDM, and TG at Ye's published best fit. TG needs screening.

**B3 Discrimination forecast (no data opened).**
- QH3 gives h <= 0.707 when psi passes Cassini/LLR and BBN 2 sigma. In that region G_rec/G0 - 1 <= 0.009.
- Ye's region (xi ~ 1.6e-3, s ~ -0.05) needs psi_i ~ 5.6 and slow decay. By QH3's formula, |gamma - 1| ~ 3e-4 there, 15 times the Cassini bound.
- UET's parent action has a canonical kinetic term only: there is no X^2 term to screen.
- Without screening, the allowed UET region is a small step away from LambdaCDM. The expected Delta chi2 against LambdaCDM is a few units, not the -12 to -36 TG gets. This is below the §16.2 threshold for a "difference" card.
- What remains is a CONSTRAINT card (a bound on xi_c and s from CMB + BAO), labelled a consistency check.

**B4 Data shape.** These sets are registered: DESI DR2 13 means plus a 13x13 covariance. Not yet in the repo (they are in WSL only): Planck 2018 low-l TT
native (14 MB), plik-lite (3 MB) and ACT DR6 CMB-only SACC (9 MB). The Planck files came from CobayaSampler/planck_native_data.

**B5 Independence.** xi_c and s were not fitted to any data. Cassini and LLR are bounds, not calibration.

**C What outcomes would mean.**
- A CONSTRAINT PASS would only say UET's psi is allowed near LambdaCDM.
- A FAIL would hit the added assumption (m = lambda = 0, rest start), not the core equation.
- Neither tests UET against TG.
- The open theory question is whether the parent action screens psi in the solar system. Candidates: the matter portal h delta |chi|^2, or the potential U. If it does, Ye's region opens and a difference card against TG makes sense.
