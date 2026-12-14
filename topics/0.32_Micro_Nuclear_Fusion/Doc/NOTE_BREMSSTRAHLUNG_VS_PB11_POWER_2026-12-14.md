# Bremsstrahlung against p-B11 fusion power (topic 0.32, 2026-12-14)

Question: can a hot p-B11 plasma make fusion power faster than its electrons radiate it away as X-rays?

## Physics in words
Every electron that swerves past a nucleus in a hot plasma radiates an X-ray (bremsstrahlung). Boron carries charge 5:
each boron ion brings 5 electrons, and each of them is deflected 25 times more strongly (Z^2) than by a proton.
Fusion power and X-ray loss both grow as density squared, so their ratio R does not depend on density or on the size
of the plasma. R depends only on the fuel mix and the temperature. If R < 1, no hot p-B11 plasma, large or small,
can keep itself hot on its own alphas.

## Method
Script: `Code/03_Research/bremsstrahlung_vs_pb11_power.py`.
- P_fus = n_p n_B <sigma v> E_f with E_f = 8.68 MeV [recall]; thermal bare <sigma v> from arXiv 2606.01551 Table 1.
- P_brems = C_B n_e sqrt(T_e) sum(Z^2 n_i), C_B = 5.35e-37 W m^3 keV^-1/2 (NRL formulary, non-relativistic) [recall].
- Best mix [AI derivation]: R is proportional to x/((x+5)(x+25)) with x = n_p/n_B, largest at x = sqrt(125) = 11.2.
  The numeric search gives the same value.
- AI choices that favour fusion: T_e = T_i, no relativistic or electron-electron brems, no cyclotron loss, no conduction.

## Numbers
| T_i (keV) | R (x = 11.2, T_e = T_i) | R (x = 1) | R (T_e = T_i/2) |
|---|---|---|---|
| 44 | 0.034 | 0.011 | 0.048 |
| 81 | 0.23 | 0.077 | 0.32 |
| 148 | 0.71 | 0.24 | 1.00 |
| 272 | 1.04 | 0.35 | 1.47 |
| 500 | 1.04 | 0.35 | 1.48 |

## Reading
- Even with every choice in its favour, the best R is 1.04, reached at 270-500 keV. Burning p-B11 only breaks even
  against X-ray loss, with no margin for any other loss.
- The relativistic corrections left out here add loss at these temperatures, so the true R with T_e = T_i is likely
  below 1. This agrees with the field's known result (Rider 1995; Putvinski et al. 2019, Nucl. Fusion 59 076018)
  [recall, not reread].
- The only lever in this balance is T_e < T_i (hot ions, cooler electrons). The electrons are heated by the ions,
  though, so how far T_e can stay below T_i is a separate question: ion-electron energy exchange.
- For the goal of "small and clean": density and size drop out of R. A small device does not change this balance.
  Size enters only through how long the plasma is held and how far the alphas travel.

## Status
Sandbox, no claim. Not UET-distinct: this is the field's standard power balance.
