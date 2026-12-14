# Electrons cooler than ions in burning p-B11 (topic 0.32, 2026-12-14)

Question: how much cooler than the ions can the electrons stay in a burning p-B11 plasma, and does that rescue ignition?

## Physics in words
The previous wave found that fusion power only just matches the X-ray loss (ratio 1.04) when electrons are as hot as
the ions, and reaches 1.47 if the electrons are half as hot. Electrons cannot be held cool for free. Hot ions keep
passing energy to them through collisions, and some of the alpha energy goes straight to the electrons. Electrons
lose energy only by radiating. T_e therefore settles where
heat from ions + alpha share = bremsstrahlung(T_e).
All three terms scale with density squared, so T_e/T_i again does not depend on density or size.

## Method
Script: `Code/03_Research/hot_ion_electron_balance.py`.
- Ion-electron exchange: NRL formulary rate [recall].
- Alpha share between ions and electrons: Stix critical-energy formula [recall]. The 8.68 MeV is split equally over
  3 alphas [AI choice].
- T_e is solved by bisection with the ions held at T_i.
- Checks: f_ion tends to 1 in the slow-electron limit; doubling the integration grid changes f_ion by 1.5e-9.
- The other assumptions favour fusion as before: non-relativistic bremsstrahlung, no cyclotron loss, no conduction,
  p:B = 11.2.

## Numbers (lnL = 15; lnL = 20 in brackets)
| T_i (keV) | T_e (keV) | T_e/T_i | alpha share to ions | M = P_fus/P_brems(T_e) |
|---|---|---|---|---|
| 81 | 65 (68) | 0.81 (0.84) | 0.79 | 0.25 (0.25) |
| 148 | 108 (114) | 0.73 (0.77) | 0.88 | 0.83 (0.81) |
| 272 | 170 (183) | 0.62 (0.67) | 0.93 | 1.31 (1.27) |
| 500 | 257 (281) | 0.52 (0.56) | 0.96 | 1.45 (1.39) |

## Reading
- The electrons do stay cooler without any outside help: hot alphas give more than 90 % of their energy to the
  ions, and the electrons radiate. At T_i = 272-500 keV, T_e settles at 0.5-0.7 T_i and the margin M rises to 1.3-1.45.
- That margin is small. The electrons sit at 170-280 keV, where relativistic and electron-electron bremsstrahlung
  are no longer small; both were left out here. If they add more than about 30-45 % to the loss, the margin is gone.
  The size of that correction is not given here: it needs a sourced formula.
- Size still drops out. A "small and clean" device faces the same margin as a large one. Size enters only through
  confinement time and how far the alphas travel.

## Status
Sandbox, no claim. Not UET-distinct: this is the field's two-temperature power balance.
