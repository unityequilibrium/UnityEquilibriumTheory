# Correction: the measured structural battery is stiff after all (topic 0.33, 2026-12-14)

This note corrects `NOTE_STRUCTURAL_BATTERY_BREAKEVEN_2026-12-14.md`, written earlier the same day. That note
concluded the measured 30 Wh/kg structural battery "never saves mass". It was wrong, and the cause was a recalled
number it had itself flagged.

## What went wrong
- The earlier wave used a modulus of 25 GPa for the measured battery, marked [recall, unverified].
- A source check shows 25 GPa belongs to the **2020/2021** laminate (24 Wh/kg, modulus 25 GPa, tensile strength above
  300 MPa).
- The **2024** all-carbon-fibre battery measures 30 Wh/kg with a modulus above 76 GPa parallel to the fibres
  (Advanced Materials); the Chalmers press release says the modulus rose from 25 to 70 GPa.
- So the stiffness penalty for the current device is about 1.0, not 2.8, and the earlier conclusion inverts.
- A 2026 structural-electrolyte design gives 33.4 Wh/kg at 38 GPa (Composites Part B), between the two.
- Check kept in the script: feeding the old 25 GPa back in reproduces the earlier wave's -14.95 kg exactly, so the
  only thing that changed is the sourced modulus.

## Corrected numbers (1000 Wh system, 10 kg of structure; separate design 13.64 kg)
| design | stiffness penalty | structural mass | saving |
|---|---|---|---|
| Chalmers 2020/2021, 24 Wh/kg at 25 GPa | x2.80 | 29.19 kg | -15.56 kg |
| Chalmers 2024 press release, 30 Wh/kg at 70 GPa | x1.00 | 12.55 kg | **+1.09 kg** |
| Chalmers 2024 paper, 30 Wh/kg at 76 GPa | x0.92 | 11.84 kg | **+1.79 kg** |
| Composites Part B 2026, 33.4 Wh/kg at 38 GPa | x1.84 | 19.82 kg | -6.18 kg |
| the topic's 525 Wh/kg at 25 GPa | x2.80 | 28.00 kg | -14.36 kg |

How much structure the 2024 battery needs before it pays, per kg of conventional battery replaced: it pays at every
ratio tested, +0.20 kg at a ratio of 0.5, +0.79 kg at 2, and saturating at +3.64 kg once the structure alone stores
all the energy needed.

## Strength, the other limit
A part is sized by stiffness or by strength, and the mass scales with 1/modulus or 1/strength accordingly. Only the
2020 laminate has a published strength (above 300 MPa), which against a 600 MPa quasi-isotropic laminate [recall] is
a penalty of 2.0 and a loss of 8.25 kg in the same example. For the 2024 battery no strength was found, so what it
would need is given instead: at 30 Wh/kg it breaks even near 600 MPa and loses 3.4 kg at 400 MPa.

## What it means
- The corrected statement: the current measured structural battery does save mass in a stiffness-limited,
  structure-heavy system, by about 1-2 kg in a 1000 Wh, 10 kg-structure example. The earlier "never saves mass" was
  an artefact of a stale modulus.
- The deeper point of the earlier wave survives and is in fact reinforced: stiffness decides, not Wh/kg. What changed
  between 2021 and 2024 was the modulus (25 to 70-76 GPa) while the energy density barely moved (24 to 30 Wh/kg), and
  that is exactly what flipped the answer. The field tuning carbonisation to trade 7 % of modulus and strength for
  15 % capacity is the same trade seen from the other side.
- The open risk is strength, not stiffness: no strength figure was found for the 2024 device, and a strength-limited
  part needs about 600 MPa for it to pay at 30 Wh/kg.
- The topic's 525 Wh/kg is unaffected: it is a typed number with no modulus behind it, and at 25 GPa it still loses.

## Status
Sandbox, no claim. Not UET-distinct. The plain-laminate modulus (70 GPa) and strength (600 MPa), and the conventional
cell density (275 Wh/kg), remain [recall]. The 2024 modulus is reported parallel to the fibres; a real part needs a
layup, which is weaker across the fibres and is not modelled.
