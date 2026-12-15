# Jupiter flyby against the solar dive, same 1 km/s (2026-12-15)

Question: for a craft arriving at Jupiter on a minimum-energy transfer from Earth, what solar escape speed does a plain Jupiter flyby give, and a flyby with the 1 km/s burn spent at Jupiter's periapsis, against the 11.0 km/s of the route that dives to 7.2 R_sun first?

Script: `Code/03_Research/jupiter_flyby_vs_dive.py`, which imports the previous waves' constants. This is sandbox work and registers no claim. Not UET-distinct: patched conics. Jupiter values are [recall]; the 1.1 R_J closest pass is an AI choice. Orbits are taken as circular and coplanar.

## Results
| Route | Solar escape speed |
|---|---|
| Plain flyby (turn 157.4 deg) | none: 18.39 km/s against 18.46 escape |
| 1 km/s at Jupiter periapsis | 13.84 km/s (turn from outgoing leg), 15.36 km/s (turn split in/out) |
| Dive to 7.2 R_sun, 1 km/s there (previous wave) | 11.01 km/s after a 2.12-year fall |

## Reading
- The 1 km/s burn at Jupiter's periapsis raises the speed relative to Jupiter from 5.6 to 12.1 km/s. The passage near Jupiter then turns that velocity forwards. The result beats the solar dive, with no heat shield and no two-year fall.
- The solar Oberth effect wins only when the craft starts far out and nearly at rest relative to the Sun, the Pluto case (20.4 km/s, previous wave). Starting from Jupiter, the dive spends the flyby on cancelling speed instead of adding it.
- This is the field's practice. Voyager and New Horizons used Jupiter to gain speed. Parker and Ulysses used flybys to lose speed or change inclination, not to escape.
- The AI guess before the run was WRONG both ways. It expected a plain flyby to give about 6 km/s and the dive to win.

## Checks
- The flyby keeps the relative speed (energy) to 1e-6 km/s.
- The turn angle tends to 180 deg as the relative speed goes to zero.

## Limits
- The powered-flyby turn is bracketed between two simple estimates. Gravity losses and the actual burn geometry are not modelled.
- A faster launch than minimum energy changes all three routes.
