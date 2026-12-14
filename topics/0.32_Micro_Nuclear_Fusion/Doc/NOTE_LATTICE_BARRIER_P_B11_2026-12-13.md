# Can a solid lattice lower the Coulomb barrier enough for p-B11 fusion? (2026-12-13)

Topic 0.32 is one of the author's future ideas (0.27-0.39). This note checks the physics of the idea in the
README: fusion of proton and boron-11 inside a solid at room temperature, made possible by lowering the Coulomb
barrier. It is AI work in autonomous mode; no author decision is recorded here. Level: none (sandbox, L0).

## Physics in words first

- Two nuclei must come within a few femtometres to fuse. Both are positive, so they repel. At room temperature
  (0.025 eV) they almost never tunnel through the barrier.
- Tunnelling probability goes as exp(-2 pi eta), with eta = Z1 Z2 alpha sqrt(mu c^2 / 2E) (Gamow factor).
  Boron has Z = 5, so p-B11 is five times harder in the exponent than D-D at the same energy.
- A solid can help only through electron screening: the electrons around the nuclei cancel part of the repulsion,
  which acts like extra collision energy U_e. Measured screening energies in metals are a few hundred eV
  [recall: D(d,p) experiments in metal targets, early 2000s; not re-checked].
- Extreme cases: with U_e -> 0 nothing fuses; with U_e of order the plasma temperature (tens of keV) a solid would
  work like a fusion plasma. The question is how large U_e must be.
- Real check: hot-fusion plasmas need about 10 keV (D-T) and 100-300 keV (p-B11). That sets the scale.

## Numbers (generous upper bound)

Assumption, chosen to favour the idea: every proton in the solid (1e22 cm^-3) collides with boron (1e23 cm^-3)
at the full effective energy E = U_e all the time. Astrophysical S-factor of p-B11 taken as 2e5 keV b
[recall], D-D as 55 keV b [recall]. Energy per reaction 8.68 MeV (p-B11), about 3.65 MeV (D-D, branch average).
Script: `Code/03_Research/gamow_lattice_bound.py`, formulas as above (sigma = S/E exp(-2 pi eta), rate = n sigma v).

| E = U_e | 2 pi eta (p-B11) | power p-B11 (W/cm^3) | power D-D (W/cm^3) |
|---|---|---|---|
| 0.3 keV | 274 | 4e-97 | 4e-7 |
| 1 keV | 150 | 1e-43 | 4e4 |
| 3 keV | 87 | 2e-16 | 1e10 |
| 10 keV | 47 | 1e1 | 2e13 |
| 100 keV | 15 | 4e14 | 6e15 |

- For p-B11 to give 1 W/cm^3 even under this generous assumption the effective energy must reach **9.0 keV**.
- That is about 30 times the screening measured in metals, and at the measured scale (0.3 keV) the rate is
  about 1e97 times too small.
- The D-D column is not a prediction for lattice D-D: real collisions are not all at E = U_e. It only shows the
  same screening buys far more for Z = 1 than for Z = 5.

## What this means

- The README's statement "topologically reducing the Coulomb barrier via informational resonance" is
  `LEGACY_UNREVIEWED` AI text. It names no mechanism that gives screening of order 10 keV. Electron screening in
  ordinary matter is bounded by the electron energy scale (atomic: tens to hundreds of eV; at metallic or
  compressed densities at most about keV).
- Whatever made an effective 9 keV per pair would have to supply that energy; a lattice at rest does not.
- The author's goal (small, clean fusion power) stays open, but not by barrier lowering in a solid at rest.
  The field's routes are beam-target and plasma p-B11 (energies of order 100 keV), and muon-catalysed fusion
  (a heavier screening particle, which shrinks the molecule about 200 times) [AI observation].
- Not UET-distinct: Gamow tunnelling and screening are standard physics. UET adds nothing here unless the core
  equation gives a new screening term, and none is derived.

## Open

- Check the recalled S-factor and screening values against sources before any card.
- Does the parent action's portal shift nuclear rates at all? Route B (T051) bounds any such shift to about 1e-5
  of a scale, far below what barrier lowering would need.

## Source check of the [recall] values (2026-12-14, search excerpts, no download)

| Value used | Source found | Result |
| --- | --- | --- |
| p-B11 S-factor 2e5 keV b | Nevins and Swain 2000 parameterisation, C0 = 197 MeV b, as quoted in "Revisiting p-11B fusion: updated cross-sections, reactivity, and energy balance" (arXiv 2601.00241) and Nucl. Fusion 63 086001 (2023) | confirmed (1.97e5 keV b) |
| Screening in metals "a few hundred eV" | Raiola et al. (Bochum, d(d,p)t in deuterated metals, 2004): U_e up to about 800 eV, as quoted by later papers; Yuki et al. (Ti): 19 +- 12 eV; Vesic 2024 review lists values from about 15 eV upward | range is about 15-800 eV; the upper end is higher than "a few hundred" |
| D-D S-factor 55 keV b | Bosch-Hale reactivity tables found, but not the S-factor value itself | not confirmed; stays [recall] |

Using the largest measured screening, 0.8 keV, the generous bound gives 2.6e-51 W/cm^3 for p-B11 (D-D: 1e3 W/cm^3
under the same all-pairs-at-E assumption, which is not a real D-D rate). The 9.0 keV needed is still 11 times the
largest measured screening. The conclusion does not change.
