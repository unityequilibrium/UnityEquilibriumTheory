# Strength, the last number of the structural-battery line (topic 0.33, 2026-12-14)

Fourth and final wave. The stiffness question settled at a penalty of 1.85 for a real layup. Its closing line was
that strength looked worse, because the structural battery electrolyte has a tensile strength of 4.85 MPa against
epoxy's roughly 70 MPa [recall]. It is worse, by about three times.

## Physics in words
- Along the fibres the strength is the fibres': fibre strength times fibre fraction.
- Across the fibres the load crosses the matrix and the fibre-matrix bond, and the fibres concentrate stress there,
  so the transverse strength lands below the matrix's own.
- In a layup the off-axis plies crack first, at the strain their transverse strength allows. That strain times the
  laminate stiffness is the stress at first-ply failure, which is what a designer sizes to.
- A laminate cannot carry more than its fibres allow, so past a certain matrix strength the failure simply moves from
  the matrix to the fibres and the laminate strength saturates. (The first run of the script implied a 2.6 % strain,
  beyond carbon fibre's own 1.7 %; the cap was added and the last two rows changed.)
- In a structural battery a cracked off-axis ply is also an electrical failure, since the thing that cracked is the
  electrolyte. A plain composite can be designed to work past first-ply failure; a battery cannot in the same way
  [AI reasoning, stated not modelled].

## Method and its checks
First-ply failure of a quasi-isotropic layup, using the transverse modulus and layup stiffness of the previous wave.
- along-fibre strength by the rule of mixtures: 2200 MPa, against the 2000-2500 the field quotes for unidirectional
  carbon-epoxy [recall];
- plain ply across the fibres: 49 MPa, against the roughly 50 quoted [recall];
- plain carbon fibre first-ply failure: 494 MPa at 0.91 % strain, in the few-hundred-MPa range quoted [recall].

## Numbers
| material | across-fibre strength | cracks at strain | laminate at first-ply failure |
|---|---|---|---|
| plain carbon fibre / epoxy | 49.0 MPa | 0.92 % | 493.7 MPa |
| structural battery 2024 | 3.4 MPa | 0.32 % | 92.8 MPa |

Strength penalty x5.32, against the stiffness penalty of x1.85.

The 1000 Wh system with 10 kg of structure (separate design 13.64 kg):
- stiffness-limited part: -6.49 kg;
- strength-limited part: **-39.59 kg**.

What the electrolyte would need: at 10 MPa the penalty falls to 2.58 (-13.00 kg), at 20 MPa to 1.29 (-1.50 kg), and
from about 40 MPa the laminate saturates at the fibre limit of 495.8 MPa, penalty 1.00 (+1.13 kg). So roughly four
times the current electrolyte strength brings strength in line with stiffness, and eight times is as far as it can
usefully go.

## What it means
- Strength, not stiffness, is the binding constraint. A strength-limited part built from the 2024 device would weigh
  about three times what a separate battery plus plain structure weighs, where a stiffness-limited one is only about
  1.5 times worse.
- Most real primary structure is sized by strength and by damage tolerance, not by stiffness, so the strength figure
  is the one that decides whether this technology can carry primary load at all.
- The target list for the field, in order: keep more fibre working as fibre (sets the stiffness ceiling, previous
  wave), then raise the electrolyte's strength by about four times (brings strength level with stiffness), and only
  then chase Wh/kg.
- Closing the topic's original question: the typed 525 Wh/kg was never the issue. Even granting it, the mechanical
  penalties decide the answer, and today they are 1.85x on stiffness and 5.32x on strength.

## Status
Sandbox, no claim. Not UET-distinct: composite micromechanics and first-ply failure; no UET equation enters. The
fibre strength, epoxy strength, transverse knockdown factor and fibre failure strain are [recall]; only the
electrolyte's 4.85 MPa and the 2020 laminate's 300 MPa are sourced. The 2024 device's own strength was not published
in anything the search reached, so the layup figure here is an estimate that a measured value would supersede.
