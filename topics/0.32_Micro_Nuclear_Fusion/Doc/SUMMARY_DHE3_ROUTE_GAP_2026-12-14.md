# The small clean D-He3 route, and how far the field is from it (topic 0.32, 2026-12-14)

Goal (author, 2026-12-14): small, clean fusion; D-He3 with 1-6 % neutron energy counts as clean.
This summary collects the D-He3 waves of 2026-12-14 and sets them beside measured values from the field.
Script: `Code/03_Research/dhe3_route_gap.py`.

## What the route needs (one temperature unless noted)
| Step (wave) | What it adds | Result |
|---|---|---|
| X-rays (dhe3_vs_pb11_margin) | D-He3 vs p-B11 | fusion 2.6-4.6x the X-rays; p-B11 0.41 |
| Lawson and size (dhe3_lawson_size) | heat leak, orbit floor | n_i tau_E 7.0e20 at 70 keV; radius 8 cm-130 m depending on chi |
| Cyclotron (dhe3_cyclotron) | sourced loss, wall reflectivity R | beta 0.1 fails (R 0.97-0.998); beta 0.5 needs R >= 0.73; n_i tau_E x2.2 |
| Two temperatures (dhe3_two_temperature) | slowing-down split | products give ions 20-26 %; gain only 14 % |
| Channeling (channeling_share_dhe3, field map) | wave-driven ion heating eta | eta 0.5 cancels the cyclotron penalty; predicted, not yet shown |
| Proton orbits (proton_orbit_channeling_dhe3) | first-orbit loss, wave scales | 3 orbits loses 17 %; chi allowed rises steeply with radius |

## Candidate operating points (10 T, beta 0.5, R 0.9; halve the radius at 20 T)
| radius | eta | T_i (keV) | n_i tau_E (m^-3 s) | tau_E (s) | chi = a^2/tau_E (m^2/s) |
|---|---|---|---|---|---|
| 0.33 m (6 orbits) | 0 | 70 | 1.2e21 | 1.6 | 0.07 |
| 0.33 m (6 orbits) | 0.5 | 90 | 6.4e20 | 0.97 | 0.11 |
| 0.66 m (12 orbits) | 0 | 80 | 9.8e20 | 1.5 | 0.29 |
| 0.66 m (12 orbits) | 0.5 | 100 | 5.7e20 | 0.94 | 0.47 |

## What the field has achieved (measured; sources as read)
| device | T_i (keV) | n tau_E (m^-3 s) | a^2/tau_E (m^2/s) | beta | B (T) |
|---|---|---|---|---|---|
| JT-60U 1998, tokamak | 16.8 | 3.3e19 | 1.2 (a about 0.9 m [recall]) | low | - |
| TFTR 1995, tokamak | 43 | 1.8e19 | - | low | - |
| C-2W 2021, FRC | 3.5 | 6.5e16 | 32 (a about 0.4 m [recall]) | high | - |
| GDT, mirror | 10 (mean fast-ion energy; thermal 0.45) | 6.6e15 | 33 | 0.6 | 0.34 |

Sources: Wurzel and Hsu 2022 (arXiv:2105.10954) table; Anikeev et al. 2015 (Materials 8, 8452) for GDT beta, radius
and field.

## Gap for the 66 cm, eta 0.5 point (needed / achieved)
- Against the best tokamak (JT-60U): T_i x6, n tau_E x17, chi x2.5 better, and beta from a few % to 50 %.
- Against the FRC (C-2W): T_i x29, n tau_E x8,800, chi x68 better.
- Against the mirror (GDT): T_i x10, n tau_E x87,000, chi x70 better, B x29. Beta is already reached (0.6).

## What it means
- No device type has the whole set. Tokamaks hold heat within a factor of 2.5 of what is needed, but run at low
  beta, and the cyclotron wave showed low beta fails for D-He3. FRCs and mirrors have the beta, but hold heat
  about 70 times worse and run at fields 30 times lower.
- The route's single hardest step is therefore high-beta plasma with tokamak-class heat confinement at 10-20 T.
  Hot ions, wall reflectivity and channeling are secondary multipliers on top.
- In size: a plasma 0.3-0.7 m across at 10-20 T is the smallest that needs only tokamak-class confinement. Smaller
  needs confinement no device has shown.
- This also answers "small" against the author's goal in numbers: palm-sized (under 10 cm) is ruled out by proton
  orbits and confinement together; desk-to-room sized (0.3-0.7 m plasma) is the realistic floor for D-He3.

## Status and caveats
- Sandbox, no claim. Not UET-distinct: every step is field physics.
- AI choices: beta 0.5, R 0.9, the cylinder, the profile, the vacuum field, chi as a^2/tau_E, and the recalled
  radii.
- Next for UET: the waves found where the field's own limits sit. Whether UET's core equation says anything about
  high-beta confinement (the hardest step) is the open question for the theory.
