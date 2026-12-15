# Where the blocked sunlight goes: reflective against dark, floating against raised (2026-12-15)

Question: does a shade cloth remove heat from reef water in proportion to the light it blocks, or only to what it reflects?

Script: `Code/03_Research/reef_shade_cloth_heat_path.py`. Sandbox, no claim. Not UET-distinct: a linearised energy balance of a thin sheet.

## Physics
Light on the cloth is reflected (r), absorbed (a) or transmitted (t). The heat removed from the water is r + a(1 - g), where g is the share of the cloth's absorbed heat that reaches the water. The light the coral keeps is t. The previous wave's single "shade fraction" assumed g = 0.

## Results (80 % light blocking, 22 h residence, 2 m)
| Cloth | Floating (g = 0.969): heat removed / drop | Raised (g = 0.188): heat removed / drop |
|---|---|---|
| black (r 0.05) | 0.073 / 0.14 K | 0.659 / 1.28 K |
| white mesh (r 0.60) | 0.606 / 1.17 K | 0.762 / 1.48 K |
| aluminised (r 0.80) | 0.800 / 1.55 K | 0.800 / 1.55 K |

- A floating cloth needs a reflectance of at least 0.51 to reach the 1 K target. A raised cloth reaches it at any colour.
- A floating black cloth blocks 80 % of the light but removes only 7 % of the heat. The coral loses light and the water barely cools.
- The AI guess written before the run (floating black removes almost nothing, floating white removes about its reflectance, raised removes most of what it blocks) matched.

## Unmodelled, with sign
- A cloth lying on the water also blocks evaporation, the main heat loss of a tropical sea surface. That warms the water. Its size depends on how much vapour the mesh passes, which is not known here. This is the next risk for any floating option.
- The field's reef "sunshield" trial on the Great Barrier Reef used a very thin floating reflective surface film [recall, unverified]. It is the floating-and-reflective case in the table.

## Checks
- A mirror removes exactly what it blocks (0.800000) on either mount.
- g = 1 leaves only reflection (0.050000). g = 0 brings back the previous wave's assumption (0.800000).
- Energy closes to 1.000000000000.

## Values
Heat transfer coefficients (500 W/m^2/K cloth to water, 10 per face to air, 6 linearised long-wave) and reflectances are [recall] or AI choices. The 0.517 heat target and 0.163 light floor come from the previous wave.
