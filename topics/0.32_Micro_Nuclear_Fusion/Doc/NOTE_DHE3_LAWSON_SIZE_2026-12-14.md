# How small can an igniting D-He3 plasma be? (topic 0.32, 2026-12-14)

Author decision, 2026-12-14, in chat ("นับ ไปต่อ D-He3"): D-He3, with 1-6 % of its energy in D-D neutrons,
counts as clean for 0.32.

Question: what heat confinement and radius does a D-He3 plasma need to ignite, and how small can it be?

## Physics in words
- Beating the X-rays is necessary but not enough. The plasma also leaks heat across the magnetic field to the wall.
- It ignites when the charged fusion power left after the X-rays replaces that leak. This sets n tau_E, the
  Lawson condition.
- A stronger field holds a denser plasma (pressure limit beta), so tau_E can be shorter.
- Heat spreads across the field a distance of about sqrt(chi tau_E); that sets one floor on the radius.
- The fusion products must also stay inside to heat the plasma. Their orbit size sets a second floor.

## Method
Script: `Code/03_Research/dhe3_lawson_size.py`.
- One temperature, He3 fraction 0.5. Neutrons leave without heating.
- Ignition: n_i tau_E = 1.5 (n_e + n_i) T n_i / (P_charged - P_x), with the relativistic X-rays.
- Density from beta = 0.1 or 0.5 at B = 5, 10, 20 T [AI choices].
- Heat diffusivity, two bounds [AI choice]:
  - Bohm, T/(16 e B): pessimistic;
  - classical ion collisions, rho_D^2 nu_D with lnL 20: optimistic.
- Orbit floor: 3 gyroradii of the 14.7 MeV proton [AI: 3].
- Not included: cyclotron radiation (likely large at these T and B), slowing time of the products, heating, and
  device scaling laws.

## Numbers
Needed n_i tau_E: 1.2e21 at 50 keV, 7.0e20 at 70 keV, 6.0e20 m^-3 s at 100 keV.

At 70 keV:

| B (T) | beta | n_i (m^-3) | tau_E (s) | radius, Bohm (m) | radius, classical (m) | 3 proton orbits (m) |
|---|---|---|---|---|---|---|
| 5 | 0.5 | 1.8e20 | 4.0 | 59 | 0.061 | 0.33 |
| 10 | 0.5 | 7.1e20 | 0.99 | 21 | 0.031 | 0.17 |
| 20 | 0.5 | 2.8e21 | 0.25 | 7.4 | 0.015 | 0.083 |

The classical radius does not depend on beta: the diffusivity grows with density exactly as tau_E falls.

Floor device: radius = max(classical, orbit floor) at beta 0.5.
- At 10 T: radius 17 cm, plasma energy 0.57 MJ.
- At 20 T: radius 8 cm, plasma energy 0.29 MJ.
- Both need a heat diffusivity no larger than 0.028 m^2/s. That is 30 times the classical floor, but 8,000-16,000
  times below Bohm.

## What it means
- The size of an igniting D-He3 plasma is set almost entirely by how well heat is held.
  - With Bohm-like leakage it is 7-130 m.
  - With near-classical leakage it is as small as the fusion products' orbits, 8-33 cm.
- A palm-to-desk sized D-He3 device therefore needs chi of about 0.03 m^2/s at 10-20 T and beta 0.5. For scale,
  today's best tokamak ion confinement is about 0.5-1 m^2/s [recall], so this is roughly 20-40 times better.
- That is the single number the author's goal now hangs on. It is a confinement question, not a nuclear one.
- Cyclotron loss is not counted yet and will raise the required n tau_E, especially at 20 T.

## Status
Sandbox, no claim. Not UET-distinct: Lawson balance, Bohm and classical transport. The required n T tau_E of
about 5e22 keV m^-3 s is in line with the field's quoted D-He3 requirement [recall].
