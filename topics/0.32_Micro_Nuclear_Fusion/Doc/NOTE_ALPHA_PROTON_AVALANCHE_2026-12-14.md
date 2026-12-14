# Can alphas kick protons hard enough to start a p-B11 chain (avalanche)? (topic 0.32, 2026-12-14)

Question: does one p-B11 fusion, through its alphas knocking protons to high energy, cause at least one more
fusion (multiplication k >= 1), so the burn feeds itself without a hot thermal plasma?

## Physics in words
- Each fusion makes three alphas of about 2.9 MeV.
- While an alpha slows down it sometimes hits a proton almost head-on. The proton can get up to 0.64 of the alpha
  energy (1.86 MeV), around the energies where p-B11 fuses best.
- That proton may fuse before it slows down, making three new alphas. If this happens often enough the chain grows:
  the "avalanche" idea (Eliezer, Hora et al. 2016 [recall]).
- Two things work against it. Most of the alpha's energy goes to electrons and to many soft collisions. And a fast
  proton loses almost all its energy to drag before it fuses.

## Method
Script: `Code/03_Research/alpha_proton_avalanche.py`.
- Drag on alphas and protons in an electron + proton + boron plasma: Sivukhin / NRL form, lnL = 10 [AI choice].
- Coulomb (Rutherford) knock-on protons along the alpha's path. The count above 50 keV agrees with the closed form
  to 1e-4.
- Fusion probability of each knocked proton while it slows to the plasma temperature. Cross-section two ways:
  Gamow form capped at 1.2 b, and a flat 1.2 b (upper bound, the 675 keV resonance peak [recall]).
- k = 3 x the fusions caused by one alpha (2.9 MeV start [AI choice]).
- k does not depend on density: every rate and every drag scales with it.
- Not included: nuclear (non-Rutherford) alpha-proton scattering, which the avalanche papers rely on [recall].
  Two ways around that gap:
  - the factor by which the true knock-on rate would have to exceed Rutherford for k = 1;
  - a bound for any scattering law. Knocked protons cannot carry more energy than the alpha had, so
    k <= 3 E_alpha max_E [P(E)/E], which is about the best beam gain of a single proton.

## Numbers
Rutherford knock-ons (flat 1.2 b, the generous case):

| T (keV) | p:B | knocked protons above 50 keV per alpha | k | factor needed for k = 1 |
|---|---|---|---|---|
| 1 | 1 | 0.009 | 3e-6 | 3e5 |
| 10 | 1 | 0.14 | 5e-4 | 1.9e3 |
| 100 | 1 | 0.66 | 8e-3 | 130 |
| 100 | 5 | 1.8 | 1.1e-2 | 92 |

Bound for any scattering law (every alpha's energy into protons at the best energy):

| T (keV) | p:B 0.2 | p:B 1 | p:B 5 |
|---|---|---|---|
| 1 | 0.013 | 0.011 | 0.006 |
| 10 | 0.13 | 0.11 | 0.06 |
| 100 | 1.2 | 1.0 | 0.54 |
| 300 | 2.2 | 1.8 | 0.96 |

## What it means
- With Coulomb knock-ons, k is at most about 1e-2: one fusion leads to about one hundredth of a further fusion.
- Even if nuclear scattering were arbitrarily strong, energy alone forbids k >= 1 below a plasma temperature of
  about 100 keV. At 100 keV or more the bound allows it only if every alpha passed all its energy to protons at
  1.86 MeV and none to electrons.
- A plasma at 100 keV or more is the thermal regime that the bremsstrahlung waves already closed. The avalanche does
  not open a cold or small route; at best it adds a little to a hot plasma.
- The same identity links this to hot_target_beam_gain.py: k is at most the best beam gain of one proton.
- This agrees with Belloni et al. 2018 and Putvinski 2019, who found the avalanche effect small [recall].

## Status
Sandbox, no claim. Not UET-distinct: Rutherford scattering, plasma drag and energy conservation.
