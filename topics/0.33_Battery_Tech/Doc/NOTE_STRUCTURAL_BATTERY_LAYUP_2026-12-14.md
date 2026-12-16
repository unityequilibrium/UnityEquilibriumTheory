# The 76 GPa is along the fibres. What does a real layup give? (topic 0.33, 2026-12-14)

Third and last wave of the structural-battery line today. The first said the measured device never saves mass (wrong,
stale modulus). The second corrected it to a 1-2 kg saving using the sourced 76 GPa. But that figure is measured
parallel to the fibres, and a real part carries load in more than one direction.

## Physics in words
- Along the fibres a composite is as stiff as its fibres. Across them the load passes through the matrix in series
  with the fibres, so the soft phase dominates and the modulus collapses towards the matrix value.
- A structural battery's matrix is not epoxy but a structural battery electrolyte, which must conduct lithium as well
  as carry load, so it is much softer.
- A quasi-isotropic layup averages the stiff and soft directions, so the soft matrix shows up in the part's stiffness
  even when the along-fibre number looks excellent.

## Sourced numbers
- Structural battery electrolyte modulus: about 412 MPa with tensile strength 4.85 MPa and compressive 32.66 MPa
  (Tavano et al., Polymer 2024); 540 MPa in a Nature-family study of the same bicontinuous electrolyte; 530 MPa and up
  to 800 MPa in Durham block-copolymer formulations. 500 MPa is used as the middle. Epoxy is about 3 GPa [recall], so
  the electrolyte is roughly six times softer.
- No transverse modulus for an electrolyte-matrix composite appeared in the search, so it is estimated here, not
  quoted.

## Method and its check
Transverse modulus from the inverse rule of mixtures, 1/E2 = Vf/Ef2 + Vm/Em, and the quasi-isotropic laminate
approximation E_qi = 3/8 E1 + 5/8 E2, with fibre transverse modulus 15 GPa and fibre fraction 0.55 [recall].
- Check: applied to plain carbon fibre and epoxy the method gives 5.4 GPa across the fibres and 54.0 GPa
  quasi-isotropic, against the roughly 55 GPa the field quotes [recall]. The method reproduces the known material.
- Checks: all fibre and no matrix returns the fibre's own 15 GPa; a matrix as stiff as the fibre transverse direction
  gives an isotropic 15 GPa.

## Numbers
| material | across the fibres | quasi-isotropic layup |
|---|---|---|
| plain carbon fibre / epoxy | 5.36 GPa | 54.0 GPa |
| structural battery 2020 (25 GPa along) | 1.07 GPa | 10.0 GPa |
| structural battery 2024 (76 GPa along) | 1.07 GPa | 29.2 GPa |

The 1000 Wh system with 10 kg of structure (separate design 13.64 kg):

| design | judged along the fibres | judged as a layup |
|---|---|---|
| 2020, 24 Wh/kg | penalty x2.16, -9.71 kg | penalty x5.37, -40.11 kg |
| 2024, 30 Wh/kg | penalty x0.71, **+3.67 kg** | penalty x1.85, **-6.49 kg** |

Stiffening the electrolyte barely helps: at 1, 3 and even 10 GPa of matrix the layup reaches only 29.8, 31.8 and
36.2 GPa, still losing 6.1, 5.1 and 3.3 kg.

## What it means
- Judged as a real multidirectional part, the 2024 structural battery does not save mass: it loses about 6.5 kg in
  this example, where along the fibres alone it appeared to save 3.7 kg. The honest answer to the topic's question is
  therefore "not yet", with the along-fibre result being the best case rather than the usable one.
- The limiting number is not the matrix. Even a perfect matrix leaves the layup at 3/8 x 76 = 28.5 GPa against
  3/8 x 135 = 50.6 GPa for plain fibre, because the battery's own fibres carry less: part of the fibre is electrode
  coating rather than reinforcement. Matching plain carbon fibre quasi-isotropically would need an along-fibre
  modulus above 140 GPa, higher than the plain laminate's own fibre direction, which these fibres cannot give.
- So the useful target for the field is not a stiffer electrolyte and not more Wh/kg, but keeping more of the fibre
  working as fibre.
- Across three waves today the answer moved from "never saves mass" (wrong number) to "saves 1-2 kg" (right number,
  wrong direction) to "loses about 6 kg as a real part" (right number, right direction). Only the last is
  load-bearing in both senses.

## Status
Sandbox, no claim. Not UET-distinct: standard composite micromechanics; no UET equation enters. The fibre transverse
modulus, fibre fraction, epoxy modulus and plain-laminate figures are [recall]; the transverse modulus of an
electrolyte-matrix composite is estimated, not measured, and a measured value would supersede this note. Strength is
still unaddressed: the electrolyte's own tensile strength of 4.85 MPa suggests the strength penalty is worse than the
stiffness one, which is the open question.
