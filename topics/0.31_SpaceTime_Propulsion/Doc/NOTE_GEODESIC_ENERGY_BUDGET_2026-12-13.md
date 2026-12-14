# What can a gravity well give a spacecraft without propellant? (2026-12-13)

Topic 0.31 is one of the author's future ideas (0.27-0.39). Its README says "Geodesic Surfing" lets a craft
"move without traditional fuel by riding the informational slope of gravity wells", and
`Code/Research_Pluto_to_Sun_Dive_Sim.py` falls from Pluto to the Sun and applies a "perihelion kick (Axiom 3)".
This note computes the energy budget. AI work in autonomous mode. Level: none (sandbox, L0).

## Physics in words first

- A craft in free fall follows a geodesic. In a well that does not move, its energy per mass (kinetic plus
  potential) stays the same, so whatever speed it gains falling in it loses climbing out. A static well is a
  slope down and the same slope up.
- A well that moves (a planet orbiting the Sun) can give speed: in the planet's frame the craft leaves as fast
  as it came, only turned; in the Sun's frame the turn adds part of the planet's velocity. The planet loses the
  same momentum (gravity assist).
- Deep in a well a craft moves fast, so a burn there adds more kinetic energy per kilogram of propellant
  (Oberth effect). That is the "perihelion kick", and it uses propellant.
- Extreme cases: a heavy planet passed very close turns the path most, but the turn is limited by the planet's
  radius; a well with no motion gives nothing.

## Numbers (script `Code/03_Research/geodesic_energy_budget.py`, planet values [recall])

- Static solar well, radial fall from 1e7 km at 5 km/s down to 7e5 km (peak 594 km/s) and back: returns at
  5.000000 km/s. Net gain zero, as energy conservation requires.
- Largest speed change one flyby can give equals the circular speed at the planet's surface:

| Planet | Max dv per flyby |
|---|---|
| Venus | 7.3 km/s |
| Earth | 7.9 km/s |
| Saturn | 25.5 km/s |
| Jupiter | 42.6 km/s |

- Oberth: after a fall from far out, a 1 km/s burn at 3 solar radii gives 26.7 km/s at infinity (5.6 au/yr); at
  10 solar radii it gives 19.8 km/s (4.2 au/yr). To fall to the Sun from Pluto the craft must first cancel
  Pluto's orbital speed of about 4.7 km/s [recall], which also needs propellant or a Jupiter flyby.

## What this means

- "Fuel-less propulsion by riding the slope of gravity wells" is not possible in a static well: the
  slope gives back nothing net. The README's wording is `LEGACY_UNREVIEWED`.
- What the field does is real and close to the author's aim: gravity assists from moving planets (tens of km/s,
  paid by the planet's momentum) and Oberth burns near the Sun (small propellant for large exit speed). The
  author's goal of cheap interplanetary transit stays open on those routes [AI observation].
- Not UET-distinct: Newtonian energy conservation and the patched-conic flyby. A UET difference would need the
  core equation to change geodesic motion; T001 (binary pulsars) and the T051 route-B bound keep any such change
  below about 1e-5.

## Open

- A full Pluto-to-Sun-to-interstellar budget with a Jupiter flyby would replace the recalled 4.7 km/s step.
- Heat shielding at 3 solar radii sets the real perihelion limit; not computed here.
