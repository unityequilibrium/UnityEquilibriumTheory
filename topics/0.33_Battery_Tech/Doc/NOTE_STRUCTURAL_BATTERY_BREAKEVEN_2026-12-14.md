# When does a structural battery actually save mass? (topic 0.33, 2026-12-14)

Follows the 2026-12-13 note, whose next step was to check its recalled values against sources. The Gibbs energies
check out, the structural-battery figure is confirmed, and the interesting question turns out to be a different one.

## Source check of the previous note
- LiF: the script uses 587.7 kJ/mol; a standard thermodynamic appendix gives -587.71 kJ/mol. Confirmed.
- BeO: the script uses 580.1; tables give -580.1 to -580.3. Confirmed.
- Liquid water (237.1) is the commonly tabulated value but the search returned only the gas phase (-228.61);
  Li2S (439.1) and Li2O2 (571.0) were not found. Those three stay [recall].
- "Structural batteries reach a few tens of Wh/kg" is confirmed: the Chalmers composite measures 30 Wh/kg, up from
  24 Wh/kg in 2021, with cycling to 1000 cycles. The group projects 75 Wh/kg at 75 GPa, and a project page sets a
  second-generation goal of at least 180 Wh/kg at 70 GPa. One undated page claiming 100 Wh/kg at 20 GPa conflicts
  with the rest and is treated as unverified.
- So the previous note's conclusion stands: 525 Wh/kg is about 17 times the measured structural battery.

## Physics in words
- Judging a structural battery by energy per kilogram alone is unfair, because the structure it replaces was dead
  weight before.
- But it is far less stiff than plain carbon fibre, so matching the same stiffness takes more of it. Both effects
  scale with mass, so there is a break-even in the ratio of structure mass to battery mass.
- The direction is not obvious, and an AI guess in the first draft of the script got it backwards. A *large*
  structure multiplies the stiffness penalty, so the structural battery loses there; a *small* structure stores too
  little to replace the cell, so it loses there too. Each design wins, if at all, in a band between.

## Method
Script: `Code/03_Research/structural_battery_breakeven.py`. A system needs energy E and the stiffness that mass M_s of
plain composite gives. Keeping them separate costs E / 275 Wh/kg + M_s. Making the structure the battery costs
M_s x (70 GPa / modulus) for the structural part, which already stores that mass times its energy density, plus a
plain cell for whatever energy is still missing. Not modelled, only noted: packaging, safety margins, changed load
paths, and that a damaged structural battery fails both structurally and electrically.

Checks:
- a structural battery as good as a cell and as stiff as the composite wins at every ratio;
- one that stores nothing never wins;
- at the edge of a win range the two designs weigh the same (+0.01 kg).

## Numbers
| design | stiffness penalty | where it saves mass |
|---|---|---|
| Chalmers 2021, 24 Wh/kg at 25 GPa | x2.8 | never |
| Chalmers now, 30 Wh/kg at 25 GPa | x2.8 | never |
| group projection, 75 Wh/kg at 75 GPa | x0.9 | everywhere |
| second-generation goal, 180 Wh/kg at 70 GPa | x1.0 | everywhere |
| the topic's 525 Wh/kg at 25 GPa | x2.8 | only below 0.55 kg structure per kg battery |

A 1000 Wh system (a 3.6 kg conventional pack) with 10 kg of structure: separate 13.64 kg; structural 28.58 kg at the
measured 30 Wh/kg (15 kg worse), 10.42 kg at the projected 75 Wh/kg (3.2 kg better), 10.00 kg at the 180 Wh/kg goal
(3.6 kg better), and 28.00 kg even at the topic's 525 Wh/kg (14.4 kg worse).

## What it means
- Stiffness decides, not energy density. The two designs that win do so because they promise 70-75 GPa, matching
  plain composite, not because of their Wh/kg. The topic's 525 Wh/kg at 25 GPa still loses in the worked example,
  because carrying the load takes 2.8 times the mass before any energy is counted.
- So the number the topic should be chasing is the modulus, not the energy density. A structural battery at 30 Wh/kg
  and 70 GPa would beat one at 525 Wh/kg and 25 GPa in any structure-heavy system.
- The measured state of the art (30 Wh/kg at about 25 GPa) does not save mass in this model at any ratio. The field's
  own projections do, which is consistent with the field pursuing stiffness and cycling rather than headline Wh/kg.

## Status
Sandbox, no claim. Not UET-distinct: statics and bookkeeping; no UET equation enters. The modulus of the measured
composite (25 GPa), the conventional cell density (275 Wh/kg) and the plain composite modulus (70 GPa) are [recall],
and the inverse-modulus mass scaling is an AI model for a stiffness-limited part at fixed geometry.
