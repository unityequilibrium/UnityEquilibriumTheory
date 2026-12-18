# Field map: L-H hysteresis versus dithering (for SW6 and SW7), 2026-12-18

Owner chose "Map hysteresis data". Written by Claude Opus 5.5. Two paper searches; full text read for Ball,
Dewar and Sugama 2002 and Andrew et al. 2023 (passages). No data downloaded. No card.

## 1. Question

SW7 (C_SW7_ZONAL_HYSTERESIS) says: hysteresis needs a steady turbulent state near the transition; where the
turbulence dithers, the swing falls into the quiet state and the hysteresis is lost. Does the field already
know this, and are there paired measurements (dithering or not, hysteresis width) to test it?

## 2. The field already has the result (B1: yes)

| Source | What it says |
|---|---|
| Ball, Dewar and Sugama 2002 (Phys. Rev. E; arXiv physics/0206078) | A turbulence-shear-flow "governor" model has two kinds of discontinuous transition: one with classical hysteresis, controlled by the damping rates; one "intrinsically oscillatory and non-hysteretic", their model of dithering, where hysteresis is locally forbidden. Their guide: "if your transition is oscillatory and non-hysteretic then perhaps you should look for a strong shear flow source, if it is strongly hysteretic perhaps you should look at dissipation mechanisms." |
| Kim and Thiruthummal 2024 (Entropy 26, 17) | Stochastic prey-predator L-H model: near Q_c, H-mode and dithering coexist; a bimodal PDF and a gradual transition. |
| Leconte, Diamond and Xu 2013 (arXiv 1302.0611) | 0D model: resonant magnetic perturbations decrease the hysteresis between forward and back transitions. |
| Shaa et al. 2026 (arXiv 2611.22251) | Reduced Hasegawa-Wakatani models underestimate hysteresis unless a closure for discarded modes is added. |

So SW7's qualitative statement, oscillatory transitions are not hysteretic, is the field's. Recorded as:
**the store law reproduces Ball-Dewar-Sugama's classification at L1**; no "difference" card is possible.
What SW7 adds is only the store-law wording and the explicit band condition c tau E* > P_plus - P_hi in the
SW4 form (not UET-distinct).

## 3. Data

| Source | Data | Shape |
|---|---|---|
| Ball et al. 2002 (citing) | Hysteresis observed in DIII-D, ASDEX Upgrade, JET, Alcator C-Mod | references only, no table in the paper |
| Andrew et al. 2023 (ST40) | Forward and back threshold powers defined at first and last dithering transitions; up to 10 percent difference reported earlier (LITERATURE_MAP_LH_DITHERING_2026-12-17.md); "experiments are planned ... to carefully study and evaluate hysteresis" | two plasmas; dithering machine |
| Hillesheim et al. 2016 (JET, PRL 116, 065002) | Zonal flows present in L-mode above the density minimum of P_LH, absent below | qualitative |

No source found pairs, machine by machine or shot by shot, "dithering present or not" with a measured
hysteresis width. ST40 dithers and still reports some difference between forward and back powers (up to 10
percent), which SW7 would read as a steady stretch near the back transition or as stochastic coexistence
(Kim and Thiruthummal); with two plasmas this decides nothing.

## 4. Decision

- No Test Card: the qualitative claim is already the field's (B1), and no paired data exist to test a
  quantitative form (B4).
- What would make a card possible: an ST40 (or other) hysteresis campaign that reports, per shot, whether the
  back transition comes out of a dithering or a steady phase, with P_LH and P_HL. ST40 says such experiments
  are planned; none found published by 2026-12-18.
- SW5-SW7 stay at L1 as store-law derivations that reproduce the field (Hadas 2026 for storms; S-curve and
  Ball-Dewar-Sugama for tokamaks).
