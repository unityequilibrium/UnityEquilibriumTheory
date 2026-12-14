# How hot must the boron target be before electrons stop draining a fast proton? (2026-12-14)

Follows the beam-target note (cold boron, gain about 1e-3) and the laser-shot note (the record PALS shot fits that
limit). Goal set by the author: small, clean fusion. AI work in autonomous mode. Level: none (sandbox, L0).

## Physics in words first

- A fast proton slows mainly by kicking electrons. If the electrons are already moving faster than the proton,
  they no longer take its energy efficiently: the drag falls from 1/v^2 to proportional to v.
- A 675 keV proton moves as fast as an electron with about 0.37 keV of energy, so the turnover should start when
  the target is near 1 keV. Above that the proton slows mainly on boron nuclei, which is much weaker.
- But heating costs energy too: every electron and ion of the target must be raised to that temperature.

## Numbers (script `Code/03_Research/hot_target_beam_gain.py`)

Solid-density fully ionised 11B, T_e = T_i = T, classical plasma stopping with lnL = 10, proton at 675 keV, Gamow
cross-section with S = 197 MeV b [AI choices; heating and radiation not counted].

| Target temperature | Electron speed vs proton (x_e) | Stopping at 675 keV | Beam gain |
| --- | --- | --- | --- |
| 0.01 keV (cold) | 37 | 2.3e6 keV/cm | 8.7e-5 |
| 0.3 keV | 1.2 | 1.2e6 keV/cm | 2.1e-4 |
| 1 keV | 0.37 | 3.1e5 keV/cm | 8.8e-4 |
| 10 keV | 0.037 | 1.2e4 keV/cm | 2.2e-2 |
| 100 keV | 0.004 | 9.4e2 keV/cm | 0.23 |

Cold-limit check: the lnL = 10 drag is about 3 times the Bethe value of the beam-target note (Bethe's logarithm
there is about 3), so the cold gain here is 3 times lower; the trend, not the factor, is the result.
Grid doubled at 10 keV: change 4e-8.

Heat needed to bring solid-density boron plasma to temperature: 1.8e8 J/cm^3 at 1 keV, 1.8e9 at 10 keV,
1.8e10 at 100 keV. The 600 J record laser shot could heat only about 3e-6 cm^3 to 1 keV.

## What this means

- Hot electrons do lift the beam's own gain, by about 250 times from cold to 10 keV and 2700 times to 100 keV,
  but even at 100 keV, before paying for the heat and the X-rays hot electrons radiate, the gain is only 0.23.
- Heating is the larger cost: at 10 keV each cubic centimetre takes 1.8 GJ. A small device can only win if it
  heats a tiny volume and the burn spreads from there: this is the field's ignition question for p-B11, where
  radiation from hot electrons is known to compete with fusion [recall].
- So for small, clean p-B11 the deciding numbers are now the bremsstrahlung loss against fusion power at the
  temperatures above, and the smallest hot spot that can spread its burn. Not UET-distinct.
