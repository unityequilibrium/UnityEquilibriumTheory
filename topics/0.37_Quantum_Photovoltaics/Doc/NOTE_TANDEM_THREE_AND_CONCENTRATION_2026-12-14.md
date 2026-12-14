# Three layers, and the concentration two layers need for 45-48 % (topic 0.37, 2026-12-14)

Question: the previous wave found two layers reach about 42 %, below the engine's legacy 45-48 %
(LEGACY_UNREVIEWED). Two ways remain: more layers, or concentrating the sunlight. How far does each go?

## Physics in words
- More layers split the spectrum into more bands, so each band wastes less of the photon's excess energy. The gain
  shrinks with each added layer, because the next one divides an already narrower waste.
- Concentration works differently. A mirror or lens multiplies the photons arriving by X without changing the cell's
  own glow outward, so each layer's voltage rises by kT ln(X). It buys efficiency with no extra layer. The ceiling is
  X = 46,200, where the cell sees the sun filling the whole sky [recall].

## Method
Script: `Code/tandem_three_and_concentration.py`, same assumptions as the one- and two-layer waves so all the numbers
compare: blackbody sun at 5778 K, cell at 300 K, one electron per absorbed photon, radiative recombination only, each
layer opaque above its gap, no re-absorption between layers, Boltzmann dark current. Concentration multiplies the
sun's dilution factor and the incident power by X and leaves the dark current alone.

Checks:
- X = 1 returns the previous wave's 41.9 % (series) and 42.2 % (separate);
- a third layer whose gap equals the layer above it (so it receives no light) leaves the separate-wiring result
  unchanged at 42.24 %;
- independent check against the field: one junction at full-sky concentration gives 40.7 % at 1.06 eV, against the
  roughly 40 % the field quotes [recall].

## Numbers
How many layers, unconcentrated:

| layers | series (2-terminal) | separate (4-terminal) | best gaps, separate (eV) |
|---|---|---|---|
| one | 30.5 % | 30.5 % | 1.26 |
| two | 41.9 % | 42.2 % | 1.80 / 0.94 |
| three | 47.8 % | 48.5 % | 2.18 / 1.38 / 0.78 |

Concentration for the best two-layer series pair (1.64 / 0.94 eV):

| X (suns) | efficiency |
|---|---|
| 1 | 41.9 % |
| 10 | 44.5 % |
| 100 | 47.2 % |
| 1000 | 49.8 % |
| 46,200 (full sky) | 54.2 % |

- 45 % is reached at X = 15 suns; 48 % at X = 205 suns.

## What it means
- The legacy 45-48 % is reachable, but only two ways, and the legacy "one-layer solar paint" description has neither:
  - three layers, which give 47.8-48.5 % and so cover the whole legacy band without any concentration;
  - or two layers under modest concentration, 15 suns for 45 % and 205 suns for 48 %.
- 15 suns is not exotic (it is low-concentration optics with cooling), but it means a tracking concentrator, not paint
  on a wall.
- The gain per added layer falls as expected: +11.7 points from one to two layers, +6.3 from two to three. A fourth
  layer would add less again, so the legacy band is the natural stopping point for layer-stacking at this sun.
- Concentration is the cheaper physics per point gained near the band: going from 42 to 48 % costs 205 suns, while the
  same gain by stacking costs a whole extra junction with its own material and interface problems.

## Status
Sandbox, no claim. Not UET-distinct: Shockley and Queisser 1961, De Vos 1980 [recall]; no UET equation enters.
Still a blackbody sun standing in for AM1.5G, and X_max = 46,200 is [recall].
