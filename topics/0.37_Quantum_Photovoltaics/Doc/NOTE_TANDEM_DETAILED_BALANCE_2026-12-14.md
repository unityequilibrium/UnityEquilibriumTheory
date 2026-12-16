# What can a two-layer tandem reach? (topic 0.37, 2026-12-14)

Question: the one-junction wave (2026-12-13) found 30.5 % at best and 29.0 % for a 1.55 eV perovskite, against the
engine's legacy 45-48 % (LEGACY_UNREVIEWED). What do two layers give under the same assumptions?

## Physics in words
- One layer wastes light twice: photons below its gap pass through, and photons far above it lose the excess as heat.
- A wide-gap layer over a narrow-gap one cuts both losses: the top takes the blue light at high voltage, the bottom
  takes the red light the top passes.
- Wiring matters. In series (two terminals) the same current must cross both layers, so the weaker throttles the
  stronger. With separate wiring (four terminals) neither throttles the other, so it can never do worse.

## Method
Script: `Code/tandem_detailed_balance.py`, same assumptions as the one-junction wave so the two compare directly:
blackbody sun at 5778 K diluted to 1367 W/m^2 (no concentration), cell at 300 K, one electron per absorbed photon,
radiative recombination only. AI simplifications: the top layer is opaque above its gap, the layers do not re-absorb
each other's emission, and each emits from one face. The dark current uses the Boltzmann form, which makes the
voltage analytic and the series current match solvable.

Checks:
- the Boltzmann form reproduces the earlier wave's full Bose-Einstein integral to 4 digits (30.51 % at 1.26 eV,
  29.04 % at 1.55 eV);
- with both gaps equal and separate wiring the stack returns the single-junction 30.51 %;
- with both gaps equal in series it gives 0.00 %, the throttling limit: a layer receiving no light passes no current.

## Numbers
| case | top gap (eV) | bottom gap (eV) | efficiency |
|---|---|---|---|
| one layer, best (previous wave) | 1.26 | - | 30.5 % |
| two layers in series, best | 1.64 | 0.94 | 41.9 % |
| two layers separately wired, best | 1.80 | 0.94 | 42.2 % |
| perovskite on silicon, series | 1.68 [recall] | 1.12 | 36.5 % |
| perovskite on silicon, separate | 1.68 [recall] | 1.12 | 40.7 % |

## What it means
- Two layers raise the ceiling from 30.5 % to about 42 %, so the legacy 45-48 % is still above what two layers allow
  under this sun. Reaching it needs three or more layers, or concentrated sunlight, neither of which the legacy
  single-layer "solar paint" description includes.
- Series and separate wiring differ by only 0.3 points at their own best gaps, because the best series pair is chosen
  to match currents in the first place. The cost of series wiring appears when the gaps are fixed by the materials:
  perovskite on silicon loses 4.2 points (36.5 against 40.7 %) because 1.68 eV over 1.12 eV is not current-matched.
- That is the practical message: for a fixed material pair the wiring choice is worth more than the last tenth of a
  point in gap optimisation.
- The 42 % here is close to the field's quoted ideal two-junction limit of 42-46 % [recall]; the remaining difference
  is the blackbody sun standing in for AM1.5G.

## Status
Sandbox, no claim. Not UET-distinct: Shockley and Queisser 1961 for one junction, De Vos 1980 for tandems [recall];
no UET equation enters.
