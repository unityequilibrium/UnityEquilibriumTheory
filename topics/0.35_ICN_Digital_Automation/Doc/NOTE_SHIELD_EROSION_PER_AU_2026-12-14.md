# How thick a front shield does a 0.01 c pod burn through per AU of dust? (2026-12-14)

Follows `Doc/NOTE_DUST_HITS_AND_STOPPING_2026-12-14.md` (Gruen 1985 dust flux; about 14 one-gram-TNT hits per AU
on a 10 m^2 front). AI work in autonomous mode. Level: none (sandbox, L0).

## Physics in words first

- The shield wears in two ways: the steady rain of tiny grains that each blast off a little surface, and the
  rare large grain whose single blast can punch through.
- The steady wear is set by the total dust mass met per square metre: the zodiacal dust is very thin, so the
  mass is tiny, but each kilogram arrives with 4.5e13 J at 0.01 c.
- At this speed every grain carries about 75 000 times the energy needed to vaporise its own mass of carbon, so
  each impact is a small explosion, not a puncture. Guess before computing: micrometres per AU, not millimetres.

## Numbers (script `Code/03_Research/shield_erosion_per_au.py`)

| Quantity | Value |
| --- | --- |
| Dust mass density at 1 AU (Gruen 1985 integrated, 1e-18 to 1 g) | 9.5e-20 kg/m^3 |
| Dust swept per m^2 per AU | 14 ug |
| Impact energy per m^2 per AU at 0.01 c | 6.4e4 J |
| Graphite vaporised if all energy goes to sublimation (59.7 MJ/kg) | 1.1 g/m^2 = 0.49 um |
| Mars distance (1.5 AU) / Jupiter (5.2 AU) / Pluto (39.5 AU) | 0.7 / 2.5 / 19 um |

The density agrees with the usual zodiacal-cloud figure of about 1e-19 kg/m^3 [recall].
The energy route is an order-of-magnitude estimate: radiation and fast vapour carry energy away (less wear),
spalled solid fragments carry mass away cheaply (more wear) [AI choice].

## What this means

- Average wear is not the problem: even a Pluto trip removes about 20 um of graphite, within a factor of ten
  either way. Breakthrough Starshot studies reached the same kind of conclusion for its gram-scale sail at 0.2 c,
  where the dust load is far higher [recall].
- The danger is the rare large grain: grains of 1e-3 g or more (1 kg TNT each) come about 0.006 times per AU per
  10 m^2, so roughly once per 170 AU per pod, and grains of 1e-6 g or more (1 g TNT) 14 times per AU. A pod needs a
  spaced (Whipple-type) front where the first sheet turns each grain into a spreading cloud before it reaches the
  hull [AI inference]; how far apart the sheets must be at 3000 km/s is not settled by this note.
- Not UET-distinct: the Gruen model, kinetic energy and an energy balance.
