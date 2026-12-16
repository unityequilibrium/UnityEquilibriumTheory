# Topic 0.37 summary: the limits, and how close the field is to them (2026-12-14)

Closes the 0.37 series of 2026-12-14. The question behind the topic was whether a one-layer "solar paint" can reach
45-48 %, the figure typed into the legacy engine (LEGACY_UNREVIEWED).

## The series
| wave | question | result |
|---|---|---|
| 2026-12-13 | one layer | 30.5 % at 1.26 eV; a 1.55 eV perovskite 29.0 % |
| tandem_detailed_balance | two layers | 41.9 % series, 42.2 % separately wired; perovskite on silicon loses 4.2 points to series current matching |
| tandem_three_and_concentration | three layers, concentration | 47.8-48.5 %; two layers reach 45 % at 15 suns, 48 % at 205 |
| tandem_temperature | real temperature | every stack loses 0.13 % of its own output per K, all of it voltage |
| passive_cooling_balance | how cool it can be kept | airflow buys 15 K and 1 point, an emitter coating 3 K and 0.2 points |
| limits_vs_records | against measured records | records sit at 78-95 % of their own limit |

## Answer to the topic's question
- One layer cannot reach 45-48 %. Its ceiling is 30.5 %, and no amount of cooling or coating moves that.
- Three layers can: 47.6 % unconcentrated at 25 C, and still 46.9 % on a ventilated panel in real sunlight.
- Two layers can, but only with concentration: 15 suns for 45 %, which means tracking optics, not paint.
- So the legacy number is not impossible; it belongs to a different device from the one the legacy text describes.

## Limits at the conditions the records were measured under (cell 25 C, series wiring)
| record | limit here | record | share of the limit | source |
|---|---|---|---|---|
| one junction, 1 sun | 30.6 % (1.24 eV) | 29.1 % GaAs | 95.2 % | [recall, unverified] |
| one junction, 1 sun | 30.6 % | 26.2 % silicon module | 85.7 % | Fraunhofer CalLab 2026 release, LONGi 2025 |
| two junctions, 1 sun | 41.9 % (1.60/0.88 eV) | 35.5 % silicon-perovskite | 84.8 % | LONGi, pv-tech July 2026 [one trade source] |
| four junctions, 665 suns | 60.9 % (2.02/1.42/1.00/0.58 eV) | 47.6 % | 78.1 % | Fraunhofer ISE 2022, tables v61 |

Unconcentrated limits at 25 C for reference: 30.6 / 41.9 / 47.6 / 51.5 % for one to four junctions.
Three junctions at 665 suns: 56.5 %.

## What it means
- The field is closest to the limit where the material is cleanest: GaAs at about 95 %, silicon modules and
  silicon-perovskite tandems at about 85 %, the four-junction concentrator at 78 %. The share falls as the device
  gets more complicated, which is where non-radiative recombination, optical losses, resistive losses and current
  matching across four junctions accumulate.
- A coincidence worth noting: the field's best cell, 47.6 % with four junctions under 665 suns, equals the
  unconcentrated three-junction limit computed here, 47.6 %. The engineering cost of the real world is roughly one
  extra junction plus 665 suns of concentration.
- That also sets the honest expectation for the legacy band: reaching 45-48 % in a real device, rather than in the
  limit, is at or beyond today's world record. It is not a paint-on-a-wall figure.

## Status and caveats
- Sandbox, no claim. Not UET-distinct: Shockley and Queisser 1961 throughout, De Vos 1980 for stacks [recall]; no UET
  equation enters any wave of this series.
- Every number uses a 5778 K blackbody sun instead of AM1.5G, so a point or so of difference is expected; redoing the
  series with the real spectrum needs a download and so the author's permission.
- The gap search in limits_vs_records.py uses a 0.06 eV grid, which is why it reads 47.4 % where the finer search of
  the earlier wave read 47.8 %.
- Record values were read from search results, not downloaded; one is a single trade source and two are [recall,
  unverified].
