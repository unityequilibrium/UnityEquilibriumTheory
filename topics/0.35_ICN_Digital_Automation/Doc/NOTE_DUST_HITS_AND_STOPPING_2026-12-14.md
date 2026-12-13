# What does dust do to a pod at 0.01 c, and how far ahead must it see? (2026-12-14)

Follows `Doc/NOTE_LIGHT_TIME_CONTROL_2026-12-13.md`: light lag rules out Earth control of a 0.01 c pod, so the pod
must navigate itself. This note asks what it meets on the way and how far ahead it must see to stop.
AI work in autonomous mode. Level: none (sandbox, L0).

## Physics in words first

- At 0.01 c (3000 km/s) the pod, not the grain, carries the speed. A grain's impact energy is m v^2 / 2, so each
  gram of dust hits with 4.5 GJ, about one tonne of TNT. Energy grows with v^2: ten times faster, a hundred times
  worse.
- Space between the planets holds dust, mostly tiny. How often the pod meets a grain depends on how many grains
  per cubic metre there are; the field measures this as a flux on a plate (Gruen et al. 1985 model).
- To avoid something you must see it and stop or swerve. Stopping distance is v^2 / (2a): at 3000 km/s it is
  astronomical even at high acceleration.

## Numbers (script `Code/03_Research/dust_hits_and_stopping.py`)

Grain density n = 4 F / v_d from the Gruen 1985 flux at 1 AU (formula as given on the SPENVIS meteoroid
background page, read 2026-12-14), v_d = 20 km/s and a 10 m^2 front [AI choices].

| Grain mass at least | Energy of one hit | TNT equivalent | Hits per AU of path |
| --- | --- | --- | --- |
| 1e-12 g | 4.5e-3 J | 1e-9 kg | 1.0e4 |
| 1e-9 g | 4.5 J | 1e-6 kg | 900 |
| 1e-6 g | 4.5 kJ | 1 g | 14 |
| 1e-3 g | 4.5 MJ | 1 kg | 0.006 |

| Braking | Distance | Time |
| --- | --- | --- |
| 1 g | 3.06 AU | 85 h |
| 10 g | 0.31 AU | 8.5 h |

In a 1 ms onboard reaction the pod moves 3 km.

## What this means

- Each AU at 0.01 c brings about 14 hits of one gram of TNT each and hundreds of joule-size hits on the front:
  a pod needs a sacrificial front shield, like the field's Whipple shields and the dust shield studied for
  Breakthrough Starshot [recall], and the shield erodes with every trip.
- A pod cannot stop for anything it sees late: braking at 10 g takes a third of an AU. Collision avoidance
  between pods must come from assigned lanes and times set before launch, not from onboard reaction; spacing
  must be set by the timing error times v (3 km per ms). This is how the field already schedules spacecraft
  [AI inference].
- Not UET-distinct: kinetic energy, the Gruen model and kinematics. The legacy controller's latency and safety
  figures are typed (`LEGACY_UNREVIEWED`).
