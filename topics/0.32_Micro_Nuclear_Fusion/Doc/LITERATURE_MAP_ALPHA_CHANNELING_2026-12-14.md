# Field map: alpha channeling (sending fusion-product energy to fuel ions) (topic 0.32, 2026-12-14)

Why: dhe3_two_temperature.py showed that D-He3 products give ions only 20-26 % of their energy by collisions. Sending
more to the ions directly is the largest lever found for a small clean device. This map records what the field has
shown, and what it has only predicted. Sources were read on the web (search and paper text); nothing was downloaded.

## The idea
- A wave tuned to the fast products' gyration and drift takes energy from them while moving them outward, so they
  leave as cold ash. If the wave is damped on fuel ions, that energy heats the ions instead of the electrons.
- The field's power split: ion heating = P_products [f_i + eta (1 - f_i)], where f_i is the collisional share and eta
  the channeled share (Parisi, Diallo and Cook 2026, arXiv:2607.25313, eq. 14).
- Origin: Fisch and Rax 1992, PRL 69, 612 (lower hybrid waves). Ion Bernstein waves: Valeo and Fisch 1994, PRL 73,
  3536; Fisch 1995, Phys. Plasmas 2, 2375. Two waves: Herrmann and Fisch 1997, PRL 79, 1495.

## Predicted channeled share eta (calculations, not experiments)
| Scheme | eta | Source (as read) |
|---|---|---|
| One perpendicular-resonant wave, D-T tokamak, velocity-space solver | about 0.09 | Parisi 2026 |
| Two waves, or mirror geometry | 0.5-0.7 | Herrmann and Fisch 1997; Fisch and Herrmann 1994; Ochs et al. 2022 (PRE 106, 055215), as cited by Parisi 2026 |
| Delivery efficiency per wave at moderate drive | 0.1-0.5 (0.625 only when wave drive exceeds collisions about 10x) | Parisi 2026, appendix E |
| Minority-ion catalysis (wave heats a minority, which heats fuel by collisions) | widens the range where T_i > T_e | Zhmoginov and Fisch 2011, PRL 107, 175001 (abstract) |
| Ion Bernstein wave driven by product-ion rings | 99.96 % of alpha power loss went to protons in one linear example | Qin and Fisch 2026, arXiv:2609.07732 |
| Beam-driven ion Bernstein waves in p-B11 (simulation) | dominant transfer to protons in the nonlinear stage | Liu et al. 2026, arXiv:2603.02728 |

Parisi 2026 calls its adopted values "heuristic rather than rigorously derived".

## Geometry
- Mirror machines: Fisch 2006, PRL 97, 225001. Rotating mirrors, where the extracted energy can drive rotation:
  Fetterman and Fisch 2008, PRL 101, 205003. Small high-beta devices are mirror- or FRC-like (previous wave), so the
  mirror schemes are the nearest.
- Tokamaks: lower hybrid launched from the high-field side (Ochs, Bertelli and Fisch 2015); edge fast Alfvén waves
  (Cook, Dendy and Chapman 2017).
- Caveat: nonresonant ions can cancel the radial current of the resonant alphas (Ochs and Fisch 2021, PRL 127,
  025003). That removes the rotation drive, not the heating.

## Experiments
- TFTR mode conversion (Majeski et al. 1996, PRL 76, 764) showed the wave physics but heated electrons. It was not
  channeling of fusion-product power.
- JET D-T: products heat electrons, as predicted (Kiptily et al. 2023, PRL 131, 075101). Efficient ion heating was
  seen with MeV ions and Alfvénic activity, explained by less turbulence rather than channeling (Mazzi et al. 2022,
  arXiv:2010.07977).
- None of the papers read reports an experiment that channels fusion-product power into fuel ions. Status:
  predicted, not shown.

## For D-He3
- Every study found treats D-T or p-B11 alphas (3.5 MeV or about 3 MeV). The 14.7 MeV D-He3 proton carries 80 % of
  the charged energy; its orbit is twice as large and its speed twice as high. No channeling study of it was found.
  Using the alpha eta values for it is an AI extrapolation.

## Effect on the floor device
Script: `Code/03_Research/channeling_share_dhe3.py`. Device: 10 T, beta 0.5, wall reflectivity 0.9, radius 0.166 m.

| eta | best T_i (keV) | T_e (keV) | ion share | n_i tau_E (m^-3 s) | chi allowed (m^2/s) |
|---|---|---|---|---|---|
| 0 | 70 | 66 | 0.21 | 1.32e21 | 0.015 |
| 0.09 | 75 | 67 | 0.28 | 1.13e21 | 0.017 |
| 0.3 | 85 | 66 | 0.45 | 8.3e20 | 0.023 |
| 0.5 | 90 | 63 | 0.60 | 6.6e20 | 0.028 |
| 0.7 | 95 | 59 | 0.76 | 5.6e20 | 0.033 |
| 1 | 100 | 54 | 1.00 | 4.7e20 | 0.040 |

- At eta 0.5 the device is back to the n_i tau_E and chi it needed before cyclotron radiation was counted
  (7.0e20, 0.028). Channeling at the field's two-wave level would cancel the cyclotron penalty.
- One wave (0.09) gains only 15 %.

## Status
Sandbox, no claim. Not UET-distinct.
