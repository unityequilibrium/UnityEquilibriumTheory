# Can a 432 MHz sound wave lock bilayer graphene at the 1.1 degree magic angle? (2026-12-13)

Topic 0.28 is one of the author's future ideas (0.27-0.39). `Code/01_Engine/Engine_Acoustic_Alignment.py` says a
432 MHz acoustic drive locks two graphene layers at the 1.1 degree magic angle during growth. This note checks the
length and energy scales. AI work in autonomous mode. Level: none (sandbox, L0).

## Physics in words first

- A sound wave pushes atoms back and forth over one wavelength. It can order a pattern only on a length close to
  its own wavelength, and only if the work it does per atom is not lost in thermal shaking.
- A twist between two layers makes a moire pattern; at 1.1 degrees its period is about 13 nm. To prefer one angle,
  a drive must act on that 13 nm pattern and beat the energy differences between nearby angles.
- At a CVD temperature near 1300 K, every atom already carries kT of about 0.11 eV of thermal energy.
- Extreme cases: a drive at THz (wavelength near 13 nm) could in principle couple to the moire pattern; a drive at
  MHz is a nearly uniform slow stretch over the whole pattern.

## Where 432 MHz and 1.1 degrees come from

- The engine computes 432 MHz as 21000 m/s divided by a `lambda_coherence` parameter, and the angle as
  `degrees(beta * 0.04)`. Neither follows from the bilayer's mechanics; both are set by the parameter file
  (`LEGACY_UNREVIEWED`). The twist error formula `exp(-(f - 432)^2 / width)` is a chosen bell curve.

## Numbers (script `Code/03_Research/acoustic_scale_check.py`)

| Quantity | Value |
| --- | --- |
| 432 MHz wavelength in graphene (21 km/s) | 48.6 um |
| Moire period at 1.1 degrees | 12.8 nm (ratio 3794) |
| Frequency whose wavelength equals the moire period | 1.64 THz |
| Elastic energy per atom at strain 1e-4 / 1e-3 | 2.7e-7 / 2.7e-5 eV (2.4e-6 / 2.4e-4 of kT at 1300 K) |
| Strain whose energy per atom equals kT at 1300 K | 6.4 % |

Material constants (sound speed, lattice constant, Young's modulus, layer spacing) are textbook values marked
[recall] and should be checked against sources.

## What this means

- The 432 MHz drive is about 3800 times too long to see the moire pattern, and at usual acoustic strains its energy
  per atom is a millionth of the thermal energy. As written, the engine's mechanism cannot set the twist angle.
- The field makes magic-angle samples by tear-and-stack: cutting one flake and placing half on the other at a set
  rotation [recall]. Surface acoustic waves are used on graphene, but to move charge or excite it, not to set the
  twist [recall]. Checking this is the next step.
- The author's goal (cheap, ordered graphene and perovskite) stays open by the routes the field uses: substrate
  epitaxy, single-crystal copper foils, and controlled stacking. Not UET-distinct: elasticity and lattice geometry.
