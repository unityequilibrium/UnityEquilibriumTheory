# How thick must living tree trunks be to carry the second floor of a house? (2026-12-13)

Topic 0.39 is one of the author's future ideas (0.27-0.39). In `Ref/USER_VISION_RAW.md` the author describes a
forest city: the ground stays soil and garden, people live on the second floor, and trees serve as columns instead
of concrete, with grafted branches as a possible floor. The topic's simulation is a profile-threshold wrapper, not a
physical model. This note sizes the columns. The house size, loads and safety factor are AI choices. AI work in
autonomous mode. Level: none (sandbox, L0).

## Physics in words first

- A column fails in one of two ways: it is crushed (the wood fibres give way) or it bends sideways and buckles
  (thin and long columns). Crushing depends on the cross-section; buckling depends on the diameter to the fourth
  power and on the length squared, so a little more thickness helps a lot.
- A Thai raised house already stands on wooden posts; the question is only whether a living trunk of a reachable
  size carries the same load, and how long it takes to grow.
- Extreme cases: a sapling of a few centimetres buckles under a person; a mature trunk of 50 cm carries far more
  than a house.

## Numbers (script `Code/03_Research/living_column_sizing.py`)

Load: 100 m^2 floor, 2.5 kPa dead plus 2.0 kPa live load [recall], safety factor 3, four trunks of 3 m:
338 kN per trunk.

| Green wood | Crushing needs | Buckling needs | Trunk diameter | Years at 1-2 cm per year |
| --- | --- | --- | --- | --- |
| Light (10 MPa, 4 GPa) | 20.7 cm | 19.9 cm | 20.7 cm | 10-21 |
| Medium (20 MPa, 8 GPa) | 14.7 cm | 16.7 cm | 16.7 cm | 8-17 |

Wood strengths, stiffness, loads and growth rates are marked [recall] and should be checked against sources and
against the chosen species (the Sompong tree, *Tetrameles nudiflora*, is a light wood).

## What this means

- Mechanically the idea works: four trunks of about 17-21 cm carry a 100 m^2 floor with a safety factor of 3, and
  trees reach that size in about one to two decades. This supports the author's idea; it is not a showstopper.
- The open problems are the living parts, not the strength: the trunk keeps thickening and swaying, so floor joints
  must allow movement; rot and termites (the author's own worry); roots against pipes and foundations; and the long
  wait before the house can be used.
- The field already studies this: living-tree architecture (Baubotanik), living root bridges, and traditional
  raised houses [recall]. Reading that work is the next step. Not UET-distinct: Euler buckling and wood strength.
