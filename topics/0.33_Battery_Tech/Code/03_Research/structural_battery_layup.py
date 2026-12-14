"""The 76 GPa is along the fibres. What does a real layup give? (topic 0.33, 2026-12-14).

structural_battery_corrected.py showed the 2024 structural battery measures 30 Wh/kg at over 76 GPa and so saves mass
where the earlier wave said it could not. But that modulus is reported parallel to the fibres. A real part carries
load in more than one direction, so it needs a layup, and across the fibres the load goes through the matrix.

Physics in words: along the fibres a composite is as stiff as its fibres. Across them the load must pass through the
matrix in series with the fibres, so the soft phase dominates and the modulus collapses to near the matrix value. A
structural battery's matrix is not epoxy but a structural battery electrolyte, which has to conduct lithium as well
as carry load, and it is far softer. A quasi-isotropic layup averages the stiff and soft directions, so the softer
matrix shows up directly in the part's stiffness even though the along-fibre number looks excellent.

Sourced numbers (web search 2026-12-14, read not downloaded):
  - structural battery electrolyte modulus about 412 MPa with tensile strength 4.85 MPa and compressive 32.66 MPa
    (Tavano et al., Polymer 2024), 540 MPa in a Nature-family study of the same bicontinuous electrolyte, and up to
    530-800 MPa in a Durham block-copolymer formulation; 500 MPa is used here as the middle;
  - the composite laminate figures of the earlier waves: 24 Wh/kg at 25 GPa with strength above 300 MPa (2020), and
    30 Wh/kg at over 76 GPa along the fibres (2024);
  - no transverse modulus for an electrolyte-matrix composite was found in the search, which is why it is estimated
    here rather than quoted.
Method [standard micromechanics, AI application]: transverse modulus from the inverse rule of mixtures,
1/E2 = Vf/Ef2 + Vm/Em, and the quasi-isotropic laminate approximation E_qi = 3/8 E1 + 5/8 E2. Fibre transverse
modulus 15 GPa, fibre volume fraction 0.55, epoxy 3 GPa [all recall]. The method is checked against plain carbon
fibre, whose quasi-isotropic modulus is known to be about 55 GPa [recall].
Not UET-distinct. Note: Doc/NOTE_STRUCTURAL_BATTERY_LAYUP_2026-12-14.md.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from structural_battery_breakeven import E_BATT, mass_separate
from structural_battery_corrected import mass_structural, saving

EF2 = 15.0      # GPa, carbon fibre across the fibre [recall]
VF = 0.55       # fibre volume fraction [recall]
E_EPOXY = 3.0   # GPa [recall]
E_SBE = 0.5     # GPa, structural battery electrolyte (sourced 0.412-0.54, up to 0.8)

def transverse(e_matrix, vf=VF, ef2=EF2):
    """Inverse rule of mixtures for the across-fibre modulus (GPa)."""
    return 1.0 / (vf / ef2 + (1 - vf) / e_matrix)

def quasi_isotropic(e1, e_matrix):
    """Classic laminate approximation for an in-plane isotropic layup (GPa)."""
    return 3 / 8 * e1 + 5 / 8 * transverse(e_matrix)

if __name__ == "__main__":
    # check 1: the method must reproduce plain carbon fibre, known at about 55 GPa quasi-isotropic [recall]
    e_qi_cfrp = quasi_isotropic(135.0, E_EPOXY)
    print(f"check plain CFRP: across-fibre {transverse(E_EPOXY):.1f} GPa, quasi-isotropic {e_qi_cfrp:.1f} GPa "
          f"(field quotes about 55 GPa [recall])")
    # check 2: all fibre and no matrix gives the fibre's own transverse modulus
    print(f"check Vf -> 1: across-fibre {transverse(E_EPOXY, vf=1 - 1e-9):.1f} GPa (should be {EF2})")
    # check 3: a matrix as stiff as the fibre direction makes the material isotropic
    print(f"check matrix = fibre transverse: {transverse(EF2):.1f} GPa (should be {EF2})")

    print(f"\nacross-fibre and layup stiffness with the electrolyte matrix ({E_SBE*1000:.0f} MPa):")
    for label, e1, e_m in (("plain carbon fibre / epoxy", 135.0, E_EPOXY),
                           ("structural battery 2020 (25 GPa along)", 25.0, E_SBE),
                           ("structural battery 2024 (76 GPa along)", 76.0, E_SBE)):
        print(f"   {label:40s} across {transverse(e_m):5.2f} GPa | quasi-isotropic {quasi_isotropic(e1, e_m):5.1f} GPa")

    print("\nthe same 1000 Wh system with 10 kg of structure, judged as a real layup:")
    sep = mass_separate(1000.0, 10.0)
    for label, e1, e_sb in (("structural battery 2020, 24 Wh/kg", 25.0, 24.0),
                            ("structural battery 2024, 30 Wh/kg", 76.0, 30.0)):
        pen_along = quasi_isotropic(135.0, E_EPOXY) / e1          # if only the fibre direction mattered
        pen_layup = quasi_isotropic(135.0, E_EPOXY) / quasi_isotropic(e1, E_SBE)
        print(f"   {label:38s} along-fibre penalty x{pen_along:4.2f} -> {saving(1000.0, 10.0, e_sb, pen_along):+6.2f} kg | "
              f"layup penalty x{pen_layup:4.2f} -> {saving(1000.0, 10.0, e_sb, pen_layup):+6.2f} kg")

    print(f"\nhow stiff the electrolyte would have to be for the 2024 battery to break even as a layup "
          f"(separate design {sep:.2f} kg):")
    for e_m in (0.5, 1.0, 2.0, 3.0, 5.0, 10.0):
        pen = quasi_isotropic(135.0, E_EPOXY) / quasi_isotropic(76.0, e_m)
        print(f"   matrix {e_m*1000:6.0f} MPa: layup {quasi_isotropic(76.0, e_m):5.1f} GPa, penalty x{pen:4.2f}, "
              f"{saving(1000.0, 10.0, 30.0, pen):+6.2f} kg")
