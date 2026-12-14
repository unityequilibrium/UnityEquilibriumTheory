# How far apart must the sheets of a Whipple-type front be at 0.01 c? (2026-12-14)

Follows `Doc/NOTE_SHIELD_EROSION_PER_AU_2026-12-14.md`: average wear is about 0.5 um per AU, so the shield is set
by the rare large grain. AI work in autonomous mode. Level: none (sandbox, L0).

## Physics in words first

- A Whipple shield puts a thin sheet in front of the hull with a gap. The sheet does not stop the grain; it breaks
  it up so that its energy reaches the hull spread over a wide area instead of one point.
- At 0.01 c each carbon atom of the grain carries 560 keV, a hundred thousand times any chemical bond. Grain and
  sheet plug become a hot plasma. Much of that energy will leave as X-rays [AI inference].
- Momentum says the cloud moves on at about half the speed; the energy lost in the collision makes it expand
  sideways at about the same speed, so it spreads in a cone of about 45 degrees, the same shape as at 7 km/s.
  What changes with speed is only the energy the cone carries, so the gap must grow as the square root of energy.

## Numbers (script `Code/03_Research/whipple_spacing_at_001c.py`)

Cloud: plug mass equal to the grain [AI choice] gives 1500 km/s forward, 1500 km/s sideways, 45 degrees
(plug half or twice the grain: 35 or 55 degrees). Rear wall: at most 1 mm of graphite vaporised per hit
(1.3e8 J/m^2) [AI choice; graphite values recall].

| Grain | Energy | Gap, cone spread | Gap, isotropic radiation |
| --- | --- | --- | --- |
| 1e-6 g (14 per AU on 10 m^2) | 4.5 kJ | 3 mm | 2 mm |
| 1e-3 g (once per ~170 AU) | 4.5 MJ | 10 cm | 5 cm |
| 0.1 g | 450 MJ | 1.0 m | 0.5 m |

## What this means

- A front with a sheet and a rear wall about 10 cm apart handles the 1e-3 g grains a pod meets about once per
  170 AU, losing about 1 mm of rear wall locally per such hit; the gram-TNT hits every AU need only millimetres.
  A dust shield for a 0.01 c pod is therefore within ordinary engineering sizes [AI inference].
- Grains above about 0.1 g need a metre-scale gap; how often they come is the Gruen model's least certain end.
- Open: the X-ray share of the energy, and repeated hits on the same patch of the first sheet. The field's
  hypervelocity work tops out near 10-15 km/s [recall], so there is no measurement at 3000 km/s to compare with.
- Not UET-distinct: momentum and energy conservation.
