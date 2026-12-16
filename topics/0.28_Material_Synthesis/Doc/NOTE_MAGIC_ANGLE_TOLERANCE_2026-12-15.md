# How exact the magic-angle twist must be (2026-12-15)

Question: in the Bistritzer-MacDonald model, how fast does the flat band's Dirac velocity grow back as the twist moves away from the magic angle, and does the field's measured 0.1 degree disorder sit at the edge of that window?

Script: `Code/03_Research/magic_angle_tolerance.py`. Sandbox, no claim. Not UET-distinct: the Bistritzer-MacDonald continuum model (PNAS 2011), with w = 110 meV and v = 1e6 m/s [recall].

## Results
- First magic angle with w = 110 meV: 0.974 deg, moire period 14.47 nm. The commonly quoted 1.1 deg corresponds to a slightly larger w.
- Near the magic angle the velocity grows back linearly, at 0.684 of bare graphene per degree:

| Miss | v*/v | Kinetic energy per moire cell | Coulomb energy (eps_r 10 to 4 [recall]) |
|---|---|---|---|
| 0.02 deg | 0.014 | 2.7 meV | 10.2-25.4 meV |
| 0.05 deg | 0.034 | 6.8 meV | 10.5-26.2 meV |
| 0.10 deg | 0.067 | 14.1 meV | 11.0-27.4 meV |
| 0.20 deg | 0.131 | 30.1 meV | 12.0-30.0 meV |

## Reading
- The band stays interaction-dominated, with kinetic energy below Coulomb energy, only within about +-0.1 deg.
- At the field's measured local disorder of up to 0.1 deg (Uri et al. 2020, Nature) the two energies are equal. That fits Uri et al.'s finding that more twist disorder means worse transport.
- So the real target for any alignment method is local uniformity better than about 0.05 deg across the device. Merely reaching 1.1 deg globally is not enough. The legacy acoustic route (earlier wave: a wavelength 3800 times too long and 2.4e-6 kT per atom) addresses neither.
- The AI guess before the run said a 0.1 deg miss brings the velocity back to about a fifth of bare graphene. That was WRONG: it is 0.067. The conclusion that 0.1 deg is the edge still holds, because of the energy comparison.

## Checks
- alpha equals 1/sqrt(3) at the magic angle to 12 digits.
- At 10 deg v*/v = 0.972, tending to 1 as the layers decouple.
- The small-angle period a/theta matches the exact formula to 1e-4 nm.

## Limits
- This is the lowest-order continuum model, with equal AA and AB hopping. Lattice relaxation and a smaller AA hopping move the magic angle and widen the window somewhat.
