# Can one controller steer pods across the solar system with 5-15 ms latency? (2026-12-13)

Topic 0.35 is one of the author's future ideas (0.27-0.39). `Code/Engine_UTN_Traffic_Controller.py` describes a
central "Solar Metro" controller that watches 5000-10000 pods moving at 0.01-0.1 c with 5-15 ms latency and keeps
solar-system transit "uninterrupted". The script draws random numbers and counts draws above 0.08 as "collisions
avoided"; it does not model orbits or signals. This note checks the signal-delay budget. AI work in autonomous
mode. Level: none (sandbox, L0).

## Physics in words first

- A command cannot travel faster than light. A controller on Earth learns where a pod is only after the pod's signal
  arrives, and the pod gets the correction only after the reply arrives: one round trip.
- During that round trip the pod keeps moving. If it moves far compared with the gap it must keep from other
  objects, central control cannot avoid collisions; the pod must decide for itself.
- Extreme cases: in low Earth orbit the delay is milliseconds and ground control works; at Mars it is minutes, which
  is why rovers and landers steer themselves [recall].

## Numbers (script `Code/03_Research/light_time_control.py`)

| Quantity | Value |
| --- | --- |
| Earth-Moon one-way light time | 1.28 s (85 to 256 times the legacy latency) |
| Earth-Mars one-way | 4.4-21.0 min |
| Earth-Jupiter one-way | 35.0-51.6 min |
| Distance a 0.01 c pod covers in one Mars round trip | 1.6-7.6 million km |
| Kinetic energy at 0.01 c / 0.1 c | 1.1 / 108 kt TNT per kg |

Orbital radii and the Earth-Moon distance are mean values marked [recall].

## What this means

- A 5-15 ms latency is possible only within about 1500-4500 km of the controller (light covers 1500 km in 5 ms).
  Across the solar system, the latency is minutes to hours, and a pod at 0.01 c travels millions of kilometres
  before a command reaches it. The legacy latency and "uninterrupted" status are typed values (`LEGACY_UNREVIEWED`).
- At those speeds each kilogram carries the energy of a kilotonne-class explosion, so a collision with dust or
  another pod is catastrophic. Safety has to be built into each pod and into the traffic rules.
- The author's goal (coordinated solar-system logistics) stays open by the routes the field uses: onboard
  autonomous navigation, pre-planned and deconflicted trajectories, and local relays (the field calls these
  delay-tolerant networks [recall]). Not UET-distinct: the speed of light and special relativity.
