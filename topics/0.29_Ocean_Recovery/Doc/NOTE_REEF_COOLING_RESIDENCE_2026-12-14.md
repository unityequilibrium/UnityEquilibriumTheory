# Can a cooled reef stay cool while the tide flushes it? (topic 0.29, 2026-12-14)

Follows the 2026-12-13 cooling budget, whose next step was to try the calculation on a real reef with area, depth and
tides.

## Physics in words
- A reef lagoon is not a bucket. The tide swaps its water with the open ocean, so a cooling panel does not keep
  working on the same parcel of water. Cooling only accumulates while the water stays.
- The lagoon settles where the heat removed per square metre equals the heat carried in by the exchange, so the
  steady drop is dT = q tau / (rho c h): proportional to residence time, inversely proportional to depth.
- Flushing is not the only way heat returns. Once the water is colder than the air, sensible heat and reduced
  evaporation push back at roughly 30 W/m^2 per kelvin [recall], which caps the drop at q / 30 whatever the residence
  time. The first run of the script gave 10.6 K for a 10-day residence, which this cap cuts to 3.3 K.
- A floating cover does two things, and shading is the larger: it removes the sunlight that would have entered (about
  200 W/m^2 averaged over the day [recall]) and adds its own radiated output (at most 148 W/m^2, previous wave).

## Sourced reef numbers (web search 2026-12-14, read not downloaded)
- Dongsha Atoll: residence time 3.6 h near the reef crest, 8.6 h near the lagoon.
- Lizard Island, Great Barrier Reef: lagoon flushing from a few hours to 10 days, longer when wind is low, and about
  22 h during the 2016 bleaching event (after about 8 degree heating weeks); the authors judged flushing had little
  influence on bleaching there.
- The field notes heat builds up where high air temperature meets long residence time.

## Checks
- 1 m of water for a day at 100 W/m^2 gives 2.11 K, in the range the previous wave quoted for its still case;
- cooling 2 m by the steady drop takes exactly the 8.6 h residence time, so the two routes agree;
- the legacy numbers reconcile: 12 degC in 24 h needs 18 cm of water, and the previous wave's 0.8 K/h rate needs
  11 cm, which is what it quoted;
- the air-exchange cap bites as it should at long residence times.

## Numbers: steady drop from radiative cooling alone (K)
| site | residence | 0.5 m | 1 m | 2 m | 5 m |
|---|---|---|---|---|---|
| Dongsha reef crest | 3.6 h | 0.63 | 0.32 | 0.16 | 0.06 |
| Dongsha lagoon | 8.6 h | 1.51 | 0.76 | 0.38 | 0.15 |
| Lizard Island, 2016 bleaching | 22 h | 3.33 | 1.94 | 0.97 | 0.39 |
| Lizard Island, calm | 240 h | 3.33 | 3.33 | 3.33 | 3.33 |

Shading against radiating at 2 m depth: 0.16 against 0.32 K at the reef crest, 0.38 against 0.76 in the lagoon,
0.97 against 1.94 at 22 h. Both together give 0.55, 1.32 and 3.37 K.

To hold 1 degC at 2 m depth: 631 W/m^2 at the reef crest (beyond anything passive), 264 W/m^2 in the lagoon
(borderline), 103 W/m^2 at a 22 h residence (within reach).

## What it means
- The AI expectation was half right. Radiative cooling alone gives 0.16-0.97 K at realistic reef depths and flushing
  times, short of the roughly 1 degC that matters for bleaching [recall]. But shading, which the legacy concept does
  not count, is worth twice as much, and the two together clear 1 degC in lagoon-like settings.
- Residence time decides where this can work at all. A reef crest flushing every 3.6 h cannot be cooled passively;
  a lagoon at 8.6 h is borderline; a calm-weather lagoon is easy, and those are exactly the places the field says
  overheat in the first place.
- The lever in the legacy "Ocean Shield" is therefore mislabelled. A plain shade cloth does twice the work of the
  radiative coating it specifies, for a fraction of the complexity.
- The hard limit is not thermal. Corals live by the light their symbiotic algae use, so shading a reef for the weeks
  a heat event lasts trades heat stress for starvation. Nothing in this calculation addresses that, and it would
  decide whether the idea is usable at all [AI observation; no source consulted].

## Status
Sandbox, no claim. Not UET-distinct: a heat budget; no UET equation enters. Seawater properties, the solar average,
the air-exchange coefficient and the bleaching margin are [recall]; only the residence times are sourced. Area never
entered: every result here is per square metre, so covering a larger reef costs proportionally more and changes
nothing per unit area.
