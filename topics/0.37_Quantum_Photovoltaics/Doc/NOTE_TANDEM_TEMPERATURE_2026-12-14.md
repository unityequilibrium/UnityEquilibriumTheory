# Does the legacy 45-48 % survive at a real roof temperature? (topic 0.37, 2026-12-14)

Question: the earlier waves put the ceiling at 30.5 % (one layer), 42 % (two) and 48 % (three) with the cell at 300 K
(27 C). The legacy engine describes a paint on a sunlit surface, which runs at 45-65 C. What does that cost?

## Physics in words
- The cell is a warm body, so it glows. That glow is its dark current: hotter cell, more glow, more carriers
  recombining radiatively instead of leaving through the wires.
- The voltage a layer holds falls as kT ln(Jsc / J0), and J0 climbs steeply with temperature because it is a
  blackbody tail. The current barely moves, since neither the gaps nor the sunlight change.
- So the whole loss is a voltage loss.

## Method
Script: `Code/tandem_temperature.py`, the stack of the previous wave with the cell temperature as a parameter and
every other assumption unchanged. Range 300-340 K [AI choice].

Checks:
- 300 K returns the earlier waves exactly (30.5 / 41.9 / 47.8 %);
- with the cell at the sun's temperature the efficiency is 0.000 %, the expected floor;
- the short-circuit current is identical at 300 and 340 K (466.4190 A/m^2 both), while the dark current rises 352x,
  confirming the loss is voltage only.

## Numbers
| stack (eV) | 300 K | 320 K | 340 K | points per K | % of own output per K |
|---|---|---|---|---|---|
| one layer, 1.26 | 30.5 | 29.7 | 28.9 | -0.041 | -0.13 % |
| two layers, 1.64 / 0.94 | 41.9 | 40.8 | 39.7 | -0.055 | -0.13 % |
| three layers, 1.86 / 1.22 / 0.74 | 47.8 | 46.5 | 45.2 | -0.064 | -0.13 % |
| perovskite on silicon, 1.68 / 1.12 | 36.5 | 35.7 | 34.8 | -0.043 | -0.12 % |

At a hot roof (65 C): one layer 29.0 %, two 39.8 %, three 45.3 %, perovskite on silicon 34.9 %.
Two layers at 15 suns, the 45 % point of the previous wave, give 43.3 % at 65 C instead of 45.0 %.

## What it means
- Every stack loses the same fraction of its own output, about 0.13 % per K, so the absolute loss grows with
  efficiency: 1.5 points for one layer, 2.5 for three. An AI prediction in the first draft of the script said
  wide-gap layers would lose a smaller fraction; that was wrong and is marked as such in the docstring.
- The legacy 45-48 % band survives at roof temperature only with three layers, and only at its bottom edge (45.3 %).
  Three layers reached 47.8 % at 300 K, so temperature eats most of the margin.
- The two-layer route to 45 % also breaks: the 15 suns found in the previous wave give 43.3 % once the cell is hot,
  and concentrated cells run hotter still unless actively cooled, which the legacy paint description does not have.
- So the honest statement for this topic is that 45-48 % belongs to a cooled, three-layer or concentrated device, not
  to a paint on a wall.
- The radiative-limit coefficient of -0.13 % per K is milder than the -0.3 to -0.45 % per K the field measures for
  real silicon modules [recall], as expected: real modules also lose to non-radiative recombination, which is more
  temperature-sensitive. This limit is the best case.

## Status
Sandbox, no claim. Not UET-distinct: Shockley and Queisser 1961 with the cell temperature varied; no UET equation
enters. Still a blackbody sun standing in for AM1.5G.
