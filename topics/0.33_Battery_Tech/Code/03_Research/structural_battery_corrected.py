"""Correction: the measured structural battery is stiff after all (topic 0.33, 2026-12-14).

structural_battery_breakeven.py (earlier today) concluded that the measured 30 Wh/kg structural battery "never saves
mass", because it assumed a modulus of 25 GPa [recall]. A source check of that recalled number shows it belonged to
the earlier generation. The conclusion was wrong and is corrected here.

What the sources say (web search 2026-12-14, read not downloaded):
  - 2020/2021 laminate: 24 Wh/kg, elastic modulus 25 GPa, tensile strength above 300 MPa (Chalmers, structural
    battery composite with carbon fibres as electrode and current collector). This is where the 25 GPa came from.
  - 2024 all-carbon-fibre battery: 30 Wh/kg, cycling to 1000 cycles, modulus above 76 GPa measured parallel to the
    fibres (Advanced Materials, "Unveiling the Multifunctional Carbon Fiber Structural Battery"). The Chalmers press
    release states the modulus rose from 25 to 70 GPa, so 70 and 76 GPa differ between release and paper; both are
    used below.
  - 2026 structural electrolyte design: 33.4 Wh/kg at 38 GPa (Composites Part B); its tensile strength was not
    reached in the search.
  - Carbonisation trade-off: modulus and strength fall by up to 7 % while capacity rises 15 % (Chalmers licentiate
    thesis), which is the field tuning this trade directly.

Physics in words: a structural part is sized either by how far it bends under load (stiffness-limited) or by when it
breaks (strength-limited). For a part of fixed geometry the mass needed scales with 1/modulus in the first case and
with 1/strength in the second. A structural battery can clear one bar and fail the other, so the answer depends on
which limit the part is under. The 2024 battery is reported along the fibre direction only; across the fibres a
laminate is far weaker, which is why a real part would need a layup, not a single direction [AI caveat, not modelled].

Not UET-distinct: statics and bookkeeping. Note: Doc/NOTE_STRUCTURAL_BATTERY_CORRECTED_2026-12-14.md.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from structural_battery_breakeven import E_BATT, MOD_PLAIN, mass_separate

STRENGTH_PLAIN = 600.0     # MPa, quasi-isotropic carbon-fibre laminate [recall]

CASES = {  # name: (Wh/kg, modulus GPa, strength MPa or None if not found)
    "Chalmers 2020/2021 laminate": (24.0, 25.0, 300.0),
    "Chalmers 2024, press release": (30.0, 70.0, None),
    "Chalmers 2024, paper (parallel to fibres)": (30.0, 76.0, None),
    "Composites Part B 2026": (33.4, 38.0, None),
    "the topic's 525 Wh/kg at 25 GPa": (525.0, 25.0, None),
}

def mass_structural(e_wh, m_struct, e_sb, penalty):
    m_sb = m_struct * penalty
    return m_sb + max(0.0, (e_wh - m_sb * e_sb) / E_BATT)

def saving(e_wh, m_struct, e_sb, penalty):
    return mass_separate(e_wh, m_struct) - mass_structural(e_wh, m_struct, e_sb, penalty)

if __name__ == "__main__":
    # check 1: with no penalty and no storage the two designs weigh the same
    print(f"check neutral case (penalty 1, storage 0): saving {saving(1000.0, 10.0, 0.0, 1.0):+.3f} kg (should be 0)")
    # check 2: reproduce the earlier wave's wrong row, to show exactly what the bad modulus did
    print(f"check old row (30 Wh/kg at 25 GPa, 10 kg structure): saving "
          f"{saving(1000.0, 10.0, 30.0, MOD_PLAIN / 25.0):+.2f} kg (earlier wave said -14.95)")

    print("\nstiffness-limited part, 1000 Wh system with 10 kg of structure:")
    for name, (e_sb, mod, _) in CASES.items():
        pen = MOD_PLAIN / mod
        print(f"   {name:42s} penalty x{pen:4.2f} | structural "
              f"{mass_structural(1000.0, 10.0, e_sb, pen):6.2f} kg vs separate {mass_separate(1000.0, 10.0):5.2f} kg "
              f"| {saving(1000.0, 10.0, e_sb, pen):+6.2f} kg")

    print("\nstrength-limited part, same system (only the 2020 laminate has a published strength):")
    for name, (e_sb, _, strength) in CASES.items():
        if strength is None:
            print(f"   {name:42s} strength not found in the sources")
            continue
        pen = STRENGTH_PLAIN / strength
        print(f"   {name:42s} penalty x{pen:4.2f} | structural "
              f"{mass_structural(1000.0, 10.0, e_sb, pen):6.2f} kg vs separate {mass_separate(1000.0, 10.0):5.2f} kg "
              f"| {saving(1000.0, 10.0, e_sb, pen):+6.2f} kg")

    print("\nhow much structure is needed before the 2024 battery (30 Wh/kg, 70 GPa) pays, per kg of battery:")
    for ratio in (0.5, 1, 2, 5, 10, 20):
        m_struct = ratio * 1000.0 / E_BATT
        print(f"   ratio {ratio:5.1f} ({m_struct:5.2f} kg structure): {saving(1000.0, m_struct, 30.0, 70.0/70.0):+6.2f} kg")

    print("\nthe strength a 2024-type battery would need to keep paying in a strength-limited part")
    print("   (30 Wh/kg, 10 kg structure; separate design weighs "
          f"{mass_separate(1000.0, 10.0):.2f} kg):")
    for strength in (150, 200, 300, 400, 600):
        pen = STRENGTH_PLAIN / strength
        print(f"   {strength:4d} MPa: penalty x{pen:4.2f}, structural {mass_structural(1000.0, 10.0, 30.0, pen):6.2f} kg, "
              f"{saving(1000.0, 10.0, 30.0, pen):+6.2f} kg")
