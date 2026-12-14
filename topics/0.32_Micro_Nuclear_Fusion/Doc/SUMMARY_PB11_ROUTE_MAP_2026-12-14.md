# Topic 0.32 route map: every p-B11 route, how far it is from the line, and what closes it (2026-12-14)

For the author. This joins all twelve 0.32 notes of 2026-12-13 and 2026-12-14, cold and hot, into one table, using
the author's goal of 2026-12-14: small, clean (aneutronic) fusion. AI work in autonomous mode; no claim is
registered (sandbox). It extends SUMMARY_COLD_PB11_ROUTES_2026-12-14.md, which covered the cold routes only.

## Method
Script: `Code/03_Research/pb11_route_map.py`.
- For each route, the one number that must reach a line: gain 1, multiplication 1, fusion power equal to X-ray loss,
  or a needed count.
- Recomputed with the route's own script at its most favourable setting where that is cheap ("computed").
  Otherwise quoted from the route's note ("note").
- Shortfall = needed / best, so 1 means on the line. Each shortfall is in its route's own unit, so the factors
  rank routes only roughly. For example, the lattice factor of 11 is in energy; in reaction rate it is enormous.

## The map

| Route | Figure of merit | Best | Needed | Shortfall | Closed by | Source |
|---|---|---|---|---|---|---|
| Colliding beams, 100 keV electrons | gain (1.2 b, lnL 10) | 0.88 | 1 | 1.14 | Coulomb scattering + electron drag | computed |
| Thermal plasma, X-rays escape | fusion / X-ray power | 0.84 | 1 | 1.19 | electron bremsstrahlung (relativistic) | computed |
| Proton beam into 100 keV boron plasma | beam gain, heating not paid | 0.23 | 1 | 4.3 | drag on boron + heating cost | computed |
| Alpha-proton avalanche, 10 keV | k for any scattering law | 0.13 | 1 | 7.5 | electron drag | computed |
| Muon-bound proton | reactions per muon | 83 | 691 | 8.3 | muon lifetime and cost | note |
| Lattice screening in a solid | effective energy per pair (keV) | 0.8 | 9 | 11 (energy) | screening too weak | note |
| Thermal plasma, X-rays trapped | density for lab-scale heating (g/cm^3) | 1e3 achieved [recall] | 2.4e5 | 240 | radiation field energy | note |
| Laser record shot (+10x) | shot gain | 7.7e-4 | 1 | 1.3e3 | electron drag | note |
| Proton beam into cold boron | beam gain (Gamow, 675 keV) | 2.5e-4 | 1 | 4e3 | electron drag | computed |

## What the map shows
- Electrons close 6 of the 9 routes, either by dragging fast ions or by radiating X-rays.
- The two routes nearest the line (shortfall 1.14 and 1.19) both need electrons at about 100 keV or more, so they
  are hot-plasma routes. Both numbers rest on favourable assumptions that are not yet checked:
  - the colliding-beam figure uses a flat 1.2 b and ignores X-rays from those hot electrons;
  - the thermal figure ignores cyclotron loss and heat conduction.
  Each correction lowers them.
- The routes that suit a small, cool device (beam into cold boron, laser shot, lattice) are 10 to 4000 times short.
  The muon route (8x) is short for a different reason, the muon's lifetime and cost.
- So, under the author's goal "small and clean", no route studied reaches the line. The gap is smallest where the
  device is hot, not where it is small. AI reading.

## Where a real change would have to come from
- A way to keep electrons cool and few near fast ions without losing neutrality. Every electron-closed route moves
  if electron drag or radiation falls. This is the common lever. AI inference, not a computed route.
- A larger p-B11 cross-section above 1 MeV than assumed, which would help colliding beams. This needs the measured
  cross-section; a download would need permission.
- UET adds nothing to these numbers today: all are standard physics. Not UET-distinct. UET would matter only if the
  core equation changed a nuclear, screening or radiation rate, and no such derivation exists in the repository.
