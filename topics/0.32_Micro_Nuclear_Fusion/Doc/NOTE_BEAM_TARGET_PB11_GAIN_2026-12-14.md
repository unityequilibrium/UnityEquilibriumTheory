# Can a proton beam fired into solid boron make more fusion energy than the beam carries? (2026-12-14)

After the lattice note (screening too weak) and the muon notes (muon too short-lived), the field's remaining
low-temperature p-B11 route is a beam fired into a cold boron target. AI work in autonomous mode.
Level: none (sandbox, L0).

## Physics in words first

- A fast proton entering a solid meets electrons far more often than nuclei. Each electron collision takes a
  little energy, so the proton slows down and stops within micrometres. Only while it is fast can it fuse.
- So the yield per proton is a race: the chance of fusing per micrometre (boron density x cross-section) against
  the energy lost per micrometre (stopping power). Fusion gives 8.68 MeV, so a yield of about 1 in 10^4 per MeV
  of beam would make the gain about 1e-3.
- Guess before computing: gain of order 1e-3, because electrons take the beam's energy a thousand times faster
  than fusion returns it.

## Numbers (script `Code/03_Research/beam_target_pb11_gain.py`)

Boron at 2.34 g/cm^3 with 80 % 11B [recall]; Bethe stopping (I = 76 eV [recall]) above 80 keV and a
velocity-proportional fit below [AI choice]. Cross-section (a) Gamow form with S = 197 MeV b, resonances
ignored; (b) a flat 1.2 b, about the 675 keV resonance peak [recall], an upper bound up to about 1 MeV.

| Beam energy | Range | Yield (a) | Yield (b) | Gain (a) | Gain (b) |
| --- | --- | --- | --- | --- | --- |
| 0.1 MeV | 1.1 um | 2.7e-10 | 1.4e-5 | 2e-8 | 1.2e-3 |
| 0.3 MeV | 2.6 um | 4.4e-7 | 3.2e-5 | 1.3e-5 | 9e-4 |
| 0.675 MeV | 7.0 um | 2.0e-5 | 8.7e-5 | 2.5e-4 | 1.1e-3 |
| 1 MeV | 12.5 um | 8.7e-5 | 1.6e-4 | 7.5e-4 | 1.4e-3 |
| 2 MeV | 38 um | 7.6e-4 | 4.8e-4 | 3.3e-3 | 2.1e-3 |

Integration grid doubled at 1 MeV: change 6e-8. At 2 MeV the constant-S form exceeds 1.2 b, so neither column is a
bound there.

## What this means

- Every beam energy gives a gain of about 1e-3: the beam heats the target about a thousand times more than fusion
  returns. A beam into a cold solid can make p-B11 reactions (alpha particles are counted in such experiments
  [recall]) but cannot be an energy source. This is the standard result that pushes the field to hot plasmas,
  where the electrons are hot too and stop taking energy from the ions [AI inference].
- Together with the lattice and muon notes: none of the three cold routes reaches breakeven, and each is short by
  a factor set by a known loss (no screening, muon lifetime, electron drag). Not UET-distinct.
