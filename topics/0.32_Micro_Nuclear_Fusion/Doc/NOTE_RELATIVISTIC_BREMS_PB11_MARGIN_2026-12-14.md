# Does the p-B11 margin survive relativistic bremsstrahlung? (topic 0.32, 2026-12-14)

Question: once the X-ray loss is computed correctly for fast electrons, is fusion power still larger than the loss?

## Physics in words
At T_e = 150-280 keV the electrons move at a large fraction of the speed of light. Two things then add X-ray loss:
- each swerve past an ion radiates more;
- collisions between two electrons start to radiate. At low temperature they radiate almost nothing, because two
  equal charges have no changing dipole. At high temperature they radiate about a third as much as electron-ion
  collisions.
The previous two waves used the slow-electron formula, so they undercounted the loss.

## Method
Script: `Code/03_Research/relativistic_brems_pb11_margin.py`. It reuses hot_ion_electron_balance.py.
- Gaunt factor fits for e-i and e-e: Xie 2024, Plasma Phys. Control. Fusion 66 125005 (arXiv 2404.11540v2,
  Eqs. 61-68). The paper states a fit error below 1 %. Read from the arXiv HTML page, no download.
- c0 is not printed in the scraped text. c0 = 2 sqrt(3)/pi [AI inference], checked three ways:
  - g_ei(t -> 0) = 1.005, against 1 in the paper;
  - K c0 equals the NRL coefficient 5.355e-37;
  - g_ee/t at small t = 2.29, against 2.34 in Eq. 58 (the small gap is the Elwert factor).
- Everything else is as before: NRL ion-electron exchange, Stix alpha share, p:B = 11.2, no cyclotron loss, no conduction.

## Numbers
X-ray loss with the relativistic correction, relative to the slow-electron formula:

| T_e (keV) | ratio of the two losses | e-e share of loss |
|---|---|---|
| 50 | 1.24 | 0.08 |
| 100 | 1.45 | 0.15 |
| 170 | 1.86 | 0.23 |
| 280 | 2.64 | 0.31 |

Margin with electrons settling at their own balance (lnL = 15; lnL = 20 in brackets):

| T_i (keV) | T_e (keV) | M = P_fus/P_brems |
|---|---|---|
| 81 | 62 (65) | 0.20 (0.20) |
| 148 | 98 (105) | 0.60 (0.57) |
| 272 | 144 (155) | 0.84 (0.78) |
| 500 | 199 (216) | 0.81 (0.73) |

## Reading
- The margin of 1.3-1.45 from the last wave is gone. The X-ray loss at 170-280 keV is 1.9-2.6 times the
  slow-electron estimate, and the best margin is now 0.84, at T_i about 270 keV.
- With the reactivity of arXiv 2606.01551 Table 1, a thermal p-B11 plasma cannot heat itself on its own alphas, at
  any size. This holds even with no cyclotron loss, no conduction, and the best fuel mix.
- This agrees with the field's conclusion: thermal p-B11 ignition fails on bremsstrahlung unless something else is
  added (Rider 1995; Putvinski 2019) [recall]. Xie notes that Rider's total fit happens to be close for p-B11.
- For the goal of "small and clean", the open routes are those that leave thermal equilibrium: a non-Maxwellian ion
  population, recirculating X-ray power, or a fast-ion avalanche. Each is a separate question.

## Status
Sandbox, no claim. Not UET-distinct.
