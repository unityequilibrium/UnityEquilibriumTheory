# Where does the topic's 525 Wh/kg come from, and what is the chemical ceiling? (2026-12-13)

Topic 0.33 is one of the author's future ideas (0.27-0.39). This note checks two numbers in the topic: the
"~525 Wh/kg" structural battery in `Doc/03_Research/ANALYSIS_Structural_Battery.md` and the threshold
"Energy Density >= 450 Wh/kg" in `VERIFICATION_SPEC.md`. AI work in autonomous mode. Level: none (sandbox, L0).

## Physics in words first

- A battery stores energy as the chemical difference between its two electrodes. The most it can give is the
  reaction's Gibbs energy, divided by the mass of everything that reacts. Electrolyte, separator, current
  collectors and casing add mass but no energy, so a real cell gives less.
- A structural battery also carries load, so part of its mass is fibre and matrix chosen for strength.
  Its energy per kg of battery is lower than a plain cell's; its gain is that the structure it replaces
  no longer counts as dead weight.
- Extreme case: the most energetic chemical reactions per mass pair the lightest strongly reducing metal with the
  lightest strongly oxidising element (Li or Be with F or O). That sets a ceiling for all chemistry.

## Where 525 Wh/kg comes from

- `Code/01_Engine/Engine_High_Energy_Battery.py` sets capacity_theoretical = I_max x 1200 and scales it by an
  efficiency built from the parameter beta. Neither I_max nor the 1200 comes from an electrode chemistry, and the
  module it imports (`docs/core/uet_parameters.py`) is no longer in the tree, so the engine does not run.
- So 525 Wh/kg is not a derived number. It is `LEGACY_UNREVIEWED`, like the "pass" marks next to it.

## Thermodynamic ceilings (script `Code/03_Research/chemical_energy_ceiling.py`, dG values [recall])

| Couple | Ceiling (reactants only) |
|---|---|
| graphite / LiCoO2, 0.5 Li cycled, 3.9 V | 380 Wh/kg |
| Li-S (Li2S) | 2655 Wh/kg |
| Li-O2 (Li2O2) | 3457 Wh/kg |
| H2-O2 (liquid water, fuel cell) | 3655 Wh/kg |
| Li-F2 (LiF) | 6293 Wh/kg |
| Be-O2 (BeO) | 6443 Wh/kg |

- The ordinary Li-ion couple has a ceiling of about 380 Wh/kg, and practical cells give roughly 250-300 Wh/kg
  [recall]. A threshold of 450 Wh/kg cannot be met by this chemistry at any efficiency.
- Structural batteries in the field reach a few tens of Wh/kg [recall: carbon-fibre structural cells,
  reported 2018-2024; not re-checked]. 525 Wh/kg for a structural cell is about ten times beyond them and above
  the ceiling of the chemistry the analysis names.
- All chemistry stops near 6.4 kWh/kg. The old literal 10,000 Wh/kg, now removed from the engine, was above every
  chemical couple; only nuclear energy exceeds it.

## What this means

- The author's goal (lighter vehicles by making the body store energy) is a real field topic and stays open.
  The honest target for a structural cell is tens of Wh/kg of whole structure, judged by the mass it saves.
- A threshold above 380 Wh/kg needs a different chemistry (Li metal, Li-S, Li-O2), not a better parameter.
- Not UET-distinct: Gibbs energy and mass balance. UET would add something only if the core equation changed
  an electrode's Gibbs energy; route B (T051) bounds any such shift to about 1e-5 of a scale.

## Open

- Check the recalled dG values and the structural-battery figures against sources before any card.
- Replace the topic's 450 Wh/kg threshold only with the author's agreement (it is in a legacy record).
