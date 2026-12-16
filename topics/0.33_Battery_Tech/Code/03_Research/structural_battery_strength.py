"""Strength, the last open number of the structural-battery line (topic 0.33, 2026-12-14).

structural_battery_layup.py settled the stiffness question: as a real quasi-isotropic layup the 2024 device gives
29.2 GPa against plain carbon fibre's 54.0, and loses mass rather than saving it. Its closing line was that strength
looked worse still, because the structural battery electrolyte has a tensile strength of 4.85 MPa against epoxy's
roughly 70 MPa [recall]. This wave checks that.

Physics in words:
  - Along the fibres the strength is the fibres': the rule of mixtures gives about the fibre strength times the fibre
    fraction.
  - Across the fibres the load must cross the matrix and the fibre-matrix bond. The fibres concentrate stress there,
    so the transverse strength lands below the matrix's own strength.
  - In a layup the off-axis plies crack first, at the strain their transverse strength allows. That strain times the
    laminate's stiffness is the stress at first-ply failure, the point a designer sizes to.
  - In a structural battery a cracked off-axis ply is not only a structural event: the thing that cracked is the
    electrolyte, so it is an electrical failure as well. A plain composite can be designed to work past first-ply
    failure; a battery cannot in the same way [AI reasoning, stated not modelled].

Sourced numbers (web search 2026-12-14, read not downloaded):
  - structural battery electrolyte: tensile strength 4.85 MPa, compressive 32.66 MPa, modulus about 412 MPa
    (Tavano et al., Polymer 2024);
  - the 2020 structural battery laminate: tensile strength above 300 MPa at 25 GPa;
  - the 2024 device: 30 Wh/kg at over 76 GPa along the fibres, no strength figure found.
[recall]: epoxy tensile strength about 70 MPa, carbon fibre tensile strength about 4000 MPa, transverse strength of a
plain carbon-epoxy ply about 50 MPa, and the stress-concentration knockdown taken as 0.7 of matrix strength.
Not UET-distinct: composite micromechanics and first-ply failure. Note: Doc/NOTE_STRUCTURAL_BATTERY_STRENGTH_2026-12-14.md.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from structural_battery_breakeven import mass_separate
from structural_battery_corrected import saving
from structural_battery_layup import E_EPOXY, E_SBE, VF, quasi_isotropic, transverse

SIGMA_FIBRE = 4000.0       # MPa [recall]
SIGMA_EPOXY = 70.0         # MPa [recall]
SIGMA_SBE = 4.85           # MPa (Tavano et al. 2024)
KNOCKDOWN = 0.7            # transverse strength as a share of matrix strength [recall]

def longitudinal_strength(vf=VF):
    return vf * SIGMA_FIBRE

def transverse_strength(sigma_matrix):
    return KNOCKDOWN * sigma_matrix

STRAIN_FIBRE = 0.017       # carbon fibre failure strain [recall]

def first_ply_failure(e1, e_matrix, sigma_matrix):
    """Laminate stress (MPa) when the off-axis plies crack, and the strain at which they do.

    Capped at the fibre failure strain: the laminate cannot carry more than its fibres allow, so a very strong matrix
    does not raise the laminate's strength past that point, it only moves the failure from the matrix to the fibres.
    """
    e2 = transverse(e_matrix)
    strain = min(transverse_strength(sigma_matrix) / (e2 * 1000.0), STRAIN_FIBRE)
    return quasi_isotropic(e1, e_matrix) * 1000.0 * strain, strain

if __name__ == "__main__":
    # check 1: the rule of mixtures must give a unidirectional strength in the usual range [recall 2000-2500 MPa]
    print(f"check along-fibre strength: {longitudinal_strength():.0f} MPa (field quotes 2000-2500 for UD CFRP [recall])")
    # check 2: plain carbon-epoxy transverse strength against the recalled 50 MPa
    print(f"check plain ply across the fibres: {transverse_strength(SIGMA_EPOXY):.0f} MPa (field quotes about 50 [recall])")
    # check 3: with the electrolyte replaced by epoxy the battery reduces to a plain laminate
    a = first_ply_failure(135.0, E_EPOXY, SIGMA_EPOXY)
    print(f"check plain CFRP first-ply failure: {a[0]:.0f} MPa at strain {a[1]*100:.2f} % "
          f"(field quotes a few hundred MPa [recall])")

    print("\nfirst-ply failure of a quasi-isotropic layup:")
    rows = {}
    for label, e1, e_m, s_m in (("plain carbon fibre / epoxy", 135.0, E_EPOXY, SIGMA_EPOXY),
                                ("structural battery 2024", 76.0, E_SBE, SIGMA_SBE)):
        stress, strain = first_ply_failure(e1, e_m, s_m)
        rows[label] = stress
        print(f"   {label:28s} across-fibre strength {transverse_strength(s_m):5.1f} MPa | cracks at strain "
              f"{strain*100:5.3f} % | laminate {stress:6.1f} MPa")
    pen_strength = rows["plain carbon fibre / epoxy"] / rows["structural battery 2024"]
    pen_stiff = quasi_isotropic(135.0, E_EPOXY) / quasi_isotropic(76.0, E_SBE)
    print(f"\n   strength penalty x{pen_strength:.2f} against stiffness penalty x{pen_stiff:.2f}")

    print("\nthe 1000 Wh system with 10 kg of structure (separate design "
          f"{mass_separate(1000.0, 10.0):.2f} kg):")
    for label, pen in (("stiffness-limited part", pen_stiff), ("strength-limited part", pen_strength)):
        print(f"   {label:24s} penalty x{pen:4.2f} -> {saving(1000.0, 10.0, 30.0, pen):+7.2f} kg")

    print("\nwhat the electrolyte's strength would have to be for the strength penalty to match the stiffness one:")
    for s_m in (4.85, 10.0, 20.0, 40.0, 70.0):
        stress, _ = first_ply_failure(76.0, E_SBE, s_m)
        print(f"   {s_m:5.1f} MPa: laminate {stress:6.1f} MPa, penalty x{rows['plain carbon fibre / epoxy']/stress:5.2f}, "
              f"{saving(1000.0, 10.0, 30.0, rows['plain carbon fibre / epoxy']/stress):+7.2f} kg")
