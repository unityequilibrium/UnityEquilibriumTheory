# Does cyclotron radiation stop a small igniting D-He3 plasma? (topic 0.32, 2026-12-14)

Question: how much does cyclotron (synchrotron) radiation raise the n tau_E needed by the floor device in
NOTE_DHE3_LAWSON_SIZE_2026-12-14.md, and what wall reflectivity does it need?

## Physics in words
- Hot electrons gyrate around field lines and radiate at the cyclotron frequency and its harmonics.
- Low harmonics are re-absorbed inside the plasma; high harmonics escape. A reflecting wall sends part of the
  escaping radiation back, so the net loss falls as sqrt(1 - R).
- The loss rises steeply with temperature (T^2.5) and field (B^2.5). A thinner plasma is more transparent, so the
  loss per volume rises as the plasma shrinks (a^-1/2).
- Fusion heating grows as n^2, cyclotron loss only as n^1/2. A dense plasma (high beta) beats it.

## Source and method
Script: `Code/03_Research/dhe3_cyclotron.py`.
- Formula: Cai, Xie et al. 2022 (arXiv:2201.12818) eq. (30), a generalised Trubnikov formula after Kukushkin and
  Minashin 2009: P = 4.14e-7 n^0.5 T^2.5 B^2.5 (1-R)^0.5 a^-0.5 (1 + 2.5 T/511) V.
- Units (MW, 1e20 m^-3, keV, T, m) are an AI inference. Check: ITER-like inputs give 2.9 MW, the size the field
  reports [recall].
- Opacity Lambda = 602 n_e(1e20) L(m) / B(10 T) from Mlodik et al. 2023 (arXiv:2212.14455). It matches Albajar's
  p_a0 = 6.04e3 a n / B (604) [recall]. The formula assumes Lambda >> 1; every case here has Lambda 213-12,800.
- Heating = charged fusion power minus relativistic X-rays, as in the earlier waves; one temperature; He3 0.5.
- Check: as R -> 1, n_i tau_E returns exactly to the earlier 7.04e20.
- Extrapolation: the fit was made for tokamaks at T_e up to about 30-40 keV. Not included: T_e < T_i, and electron
  tails cut short (both lower the loss).

## Numbers (70 keV)
| B (T) | beta | radius (m) | cyclotron / heating at R = 0, 0.9, 0.99 | R needed | n_i tau_E at R = 0.9 |
|---|---|---|---|---|---|
| 10 | 0.1 | 0.17 | 21, 6.8, 2.1 | 0.998 | none |
| 10 | 0.1 | 1.0 | 8.7, 2.8, 0.87 | 0.987 | none |
| 10 | 0.5 | 0.17 | 1.9, 0.61, 0.19 | 0.73 | 1.8e21 |
| 10 | 0.5 | 1.0 | 0.78, 0.25, 0.08 | 0 | 9.4e20 |
| 20 | 0.5 | 0.083 | 1.9, 0.61, 0.19 | 0.73 | 1.8e21 |
| 20 | 0.5 | 1.0 | 0.55, 0.17, 0.06 | 0 | 8.5e20 |

Floor device (radius 3 proton orbits), beta 0.5, R 0.9:
- Best temperature 60 keV, n_i tau_E 1.5e21 (2.2 times the no-cyclotron 7.0e20).
- Allowed heat diffusivity falls from 0.028 to 0.015 m^2/s (0.011 at 70 keV); the classical value is 0.001.
- At the floor device the results do not depend on B: the radius scales as 1/B, and the loss ratio as
  (B a)^-1/2.

## What it means
- At beta 0.1 (tokamak-like) a small D-He3 plasma cannot ignite: the wall would have to reflect 97-99.8 %.
- At beta 0.5 it can, with a wall reflecting 73 % or more. It then needs about twice the n tau_E and about half the
  heat diffusivity of the earlier estimate: roughly 40-80 times better than today's best tokamak [recall].
- So high beta is not optional for a small clean device. Of the known device types, that points to field-reversed
  or mirror-type plasmas [field knowledge, recall], not tokamaks.

## Status
Sandbox, no claim. Not UET-distinct: a field formula applied outside its fitted range.
