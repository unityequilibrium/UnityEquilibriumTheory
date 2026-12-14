# Can a one-layer solar paint reach 45-48 %? Detailed-balance limit (2026-12-13)

Topic 0.37 is one of the author's future ideas (0.27-0.39). `Code/Engine_Solar_Paint.py` uses efficiency 0.45 and
0.48 ("Quantum-Enhanced") for a perovskite-graphene paint, and `VERIFICATION_SPEC.md` sets a threshold of
28.5 %. This note computes the ceiling for one absorbing layer. AI work in autonomous mode. Level: none (sandbox, L0).

## Physics in words first

- A solar cell turns each absorbed photon into one electron at the voltage of its band gap or less.
- A photon below the gap passes through unused. A photon above the gap gives its excess energy to the lattice as
  heat. So one gap wastes both ends of the solar spectrum.
- A warm cell also glows: it emits photons back, and that sets how high the voltage can go (detailed balance,
  Shockley and Queisser 1961).
- Extreme cases: gap 0 gives large current at no voltage; a very large gap gives high voltage but almost no
  current. The best gap lies in between, near 1.3 eV.
- Real check: the best single-junction silicon and perovskite cells report about 26-27 % [recall].

## Numbers (script `Code/detailed_balance_limit.py`)

Blackbody sun at 5778 K, unconcentrated (1367 W/m^2 outside the atmosphere), cell at 300 K, one electron per photon,
radiative loss only. The blackbody stands in for the AM1.5G spectrum, which was not downloaded; the AM1.5G
limit is about 33.7 % at 1.34 eV [recall].

| Gap | Limit |
|---|---|
| best, 1.26 eV | 30.5 % |
| 1.12 eV (silicon) | 30.0 % |
| 1.34 eV | 30.4 % |
| 1.55 eV (MAPbI3 perovskite) | 29.0 % |
| 1.73 eV (wide-gap perovskite) | 27.0 % |

## What this means

- 45-48 % is above the limit of any single absorbing layer by about 15 percentage points. Reaching it needs
  several layers with different gaps stacked in series (tandem or multi-junction): about 45 % for two
  junctions and about 68 % for infinitely many at one sun [recall]. "Quantum-enhanced" in the engine names no
  mechanism that removes the detailed-balance loss.
- The 28.5 % threshold is 98 % of the limit for a 1.55 eV perovskite, above every reported single-junction
  perovskite cell [recall], and a paint applied by spraying adds defects that lower it further.
- So both numbers are `LEGACY_UNREVIEWED`. The author's goal (any surface harvests sunlight) is a real field topic
  and stays open with honest targets: a sprayed single layer well below 29 %, or a tandem stack above 30 %.
- Not UET-distinct: detailed balance is standard thermodynamics of radiation. UET would change it only if the
  core equation changed the photon distribution or the band gap; route B (T051) bounds such shifts to about 1e-5.

## Open

- Recompute with the AM1.5G spectrum if the author wants a card (download needs permission).
- A two-junction run of the same script would replace the recalled 45 %.
