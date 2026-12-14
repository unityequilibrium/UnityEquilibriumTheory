# How much heat does laying atoms release, and what does a 10 mK stage need to remove it? (2026-12-14)

`Doc/SPEC_Orbital_Foundry_v1.md` (topic 0.36) puts the 1-million-nozzle printer on a 10 mK dilution stage.
This follows the throughput and radiator notes of 2026-12-13. AI work in autonomous mode. Level: none (sandbox, L0).

## Physics in words first

- When a free atom bonds into a solid it gives up its cohesive energy, and that energy becomes heat in the
  substrate (first law). This is a floor for any printer: better nozzles cannot remove it, their own electronics
  only add to it.
- A refrigerator moves heat from cold to warm and must pay work for it. The colder the stage, the more work per
  watt (Carnot: W/Q = (T_hot - T_cold)/T_cold). At 10 mK each watt costs at least 4000 W of input to reach 40 K.
- Real case: dilution refrigerators remove of order 10 uW at 10 mK [recall; order of magnitude only].

## Numbers (script `Code/03_Research/deposition_heat_cryo_power.py`)

Rate: 4.7e11 atoms/s per nozzle x 1e6 nozzles, the rate that 3500 wafers per hour needs (throughput note).
Cohesive energies [recall, Kittel table]: Si 4.63 eV, C 7.37 eV per atom.

| Material | Heat at 10 mK | Times a 10 uW stage | Carnot input to 40 K | Carnot input to 300 K | 40 K radiator for that |
| --- | --- | --- | --- | --- | --- |
| Si | 0.35 W | 3.5e4 | 1.4 kW | 10.5 kW | 9.6e3 m^2 |
| C | 0.56 W | 5.5e4 | 2.2 kW | 16.6 kW | 1.5e4 m^2 |

One 10 uW stage can absorb the heat of 1.35e13 Si atoms per second, 2.9e-5 of the 3500 WPH rate.

## What this means

- The bonding heat alone is tens of thousands of times what a dilution stage removes at 10 mK. The Carnot input
  (kW) is the lowest bound; real cryocoolers reach a few percent of Carnot or less [recall], so the real input
  would be tens of kW to MW, and the radiator grows with it.
- So the 10 mK printing stage and the 3500 WPH rate cannot hold together: at 10 mK a printer could run at about
  3e-5 of that rate per 10 uW stage. A printer that deposits hot and cools the finished part separately avoids the
  conflict, which is how the field works (deposition near room temperature or above) [AI inference].
- Not UET-distinct: first law, Carnot and Stefan-Boltzmann. The 10 mK target and 3500 WPH are typed
  (`LEGACY_UNREVIEWED`).

## Source check of the [recall] values (2026-12-14, search excerpts, no download)

| Value used | Source found | Result |
| --- | --- | --- |
| Si cohesive energy 4.63 eV | Li et al. GFMC paper (Ceperley group, people.physics.illinois.edu/Ceperley/papers/057.pdf) quotes experiment 4.63(8) eV; Farid and Needs 1991 (York repository) 4.62 +- 0.08 eV | confirmed |
| C (diamond) 7.37 eV | Elements Handbook, KnowledgeDoor cohesive-energy table lists 7.37 eV/atom | confirmed |
| Dilution stage ~10 uW at 10 mK | Bluefors XLDsl product page: base 10 mK, >30 uW at 20 mK, >1000 uW at 100 mK | consistent; with the usual ~T^2 fall-off, ~8 uW at 10 mK [AI inference], so 10 uW is slightly generous |
| Real coolers reach a few % of Carnot | Radebaugh, "Cryocoolers: the state of the art" (NIST): about 1 % of Carnot at 4 K; ter Brake and Wiegerinck 2002: 1-2 % (Strobridge data) to 5-10 % at 80 K | confirmed |

With 1 % of Carnot the real input is about 140-220 kW to a 40 K stage and 1-1.7 MW to 300 K, and the radiator
grows by the same factor (about 1e6 m^2 at 40 K). The conclusion of the note does not change; it gets stronger.
