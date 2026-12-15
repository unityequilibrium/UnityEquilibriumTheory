# The cost of diving to 7.2 solar radii, and the route out (2026-12-15)

Question: starting on Earth's, Jupiter's or Pluto's orbit, how much speed must be cancelled to dive to the heat-shield limit of 7.2 R_sun, how long does the fall take, and what does a 1 km/s burn there then give on the way out?

Script: `Code/03_Research/solar_dive_budget.py`. Sandbox, no claim. Not UET-distinct: two-body Kepler orbits.

## Results (circular starting orbits, 1 km/s burn at perihelion)
| Start | Orbital speed | Speed to cancel | Fall time | Perihelion speed (escape 230.2) | Exit speed |
|---|---|---|---|---|---|
| Earth, 1 au | 29.78 km/s | 22.20 km/s | 0.19 y | 226.4 | does not escape |
| Jupiter, 5.2 au | 13.06 km/s | 11.58 km/s | 2.12 y | 229.5 | 11.01 km/s (2.32 AU/yr) |
| Pluto, 39.5 au | 4.74 km/s | 4.55 km/s | 43.9 y | 230.1 | 20.40 km/s (4.30 AU/yr) |

## Reading
- **Correction to the earlier waves' framing.** The 21.5 km/s (and the 26.7 km/s at 3 R_sun before it) assumed a fall from rest at infinity. A craft bound to the Sun arrives short of escape speed, and the burn must first make up that deficit. The Oberth effect does not shrink the deficit.
  - From Earth's orbit, a 1 km/s burn does not escape at all.
  - From Jupiter's orbit, it gives half the earlier figure.
  - Only a start from far out, Pluto's orbit, comes close to the from-infinity figure, at 20.4 km/s, after a 44-year fall.
- The legacy "Pluto-Sun route" idea is therefore internally consistent in one way: only from far out does the solar Oberth burn pay. But it costs a 4.55 km/s cancellation and about 44 years of falling first.
- A Jupiter flyby can do the cancellation from Jupiter's orbit without propellant (one flyby can turn up to about 42.6 km/s, earlier wave). After that the exit is 11 km/s, not 21.
- The AI guess before the run got the cancellation speeds and fall times right, but the exit speeds WRONG. It expected "a little below 21.5" for every start.

## Checks
- The perihelion speed from angular momentum equals vis-viva to 9 digits.
- Kepler's period at a = 1 au is 1.000021 y. The small excess comes from the recalled constants.
- A start at 1e6 au reproduces the from-infinity exit speed (21.4799 km/s).

## Limits
- Orbits are circular and coplanar.
- Planetary distances are [recall].
