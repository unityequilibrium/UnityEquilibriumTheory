# What energy gain does the record laser-driven p-B11 shot reach? (2026-12-14)

Author decision in chat, 2026-12-14: the goal of topic 0.32 is small, clean fusion (answer "ขนาดเล็กที่สะอาด"),
not fusion at room temperature. Small hot or beam-driven devices are therefore in scope. This note starts that
line with the field's record small-device p-B11 result. AI work in autonomous mode. Level: none (sandbox, L0).

## Physics in words first

- A short, intense laser pulse on a target tears protons off its surface and drives them into the target at MeV
  energies; the boron there is heated to a warm, dense plasma. So a laser shot is a beam-into-target device with a
  hotter target, and the beam-target note (gain about 1e-3 per unit of proton energy) should set its scale.
- The laser's energy becomes proton energy only in part. Guess before computing: gain of order 1e-4.

## Numbers (script `Code/03_Research/laser_pb11_shot_gain.py`)

Record shot: 1e11 alpha particles from a sub-nanosecond 600 J laser at PALS, Prague (Giuffrida et al.,
Phys. Rev. E 101, 013204 (2020), as reported on the ELI Beamlines news page, read 2026-12-14, no download).

| Quantity | Value |
| --- | --- |
| Reactions (3 alphas each) | 3.3e10 |
| Fusion energy per shot | 46 mJ |
| Gain (fusion energy / laser energy) | 7.7e-5 |
| With the 10-fold target improvement ELI names as possible | 7.7e-4 (1300 times short of G = 1) |
| Laser-to-proton conversion that the beam-target bound (1e-3) would need to explain it | about 8 % |

## What this means

- The record shot fits the beam-target picture: it needs about 8 % of the laser energy in fast protons, a
  plausible figure for such lasers [AI inference; not checked against a source here]. So laser p-B11 inherits the
  beam-target limit: electrons in the target take the protons' energy about a thousand times faster than fusion
  returns it.
- To pass that limit the target must stop draining the protons: a hotter target (electrons near the proton
  energy) or a denser one that burns before it cools. That is the ignition question the field now asks; the ELI
  text itself calls for a systematic study of ignition schemes.
- For the author's goal, the honest state: small, clean p-B11 devices exist and make alphas, at a gain of about
  1e-4. A useful neutron-free alpha source (for medicine or materials) is reachable sooner than power.
  Not UET-distinct.
