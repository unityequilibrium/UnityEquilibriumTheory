"""When does a structural battery actually save mass? (topic 0.33, 2026-12-14).

The 2026-12-13 note found the topic's 525 Wh/kg is not a chemistry number, and that real structural batteries reach
"a few tens of Wh/kg" [recall]. This wave checks that recalled figure against sources and then asks the question the
Wh/kg number cannot answer on its own.

Physics in words: a structural battery stores energy and carries load with the same material. Judging it by energy
per kilogram alone is unfair, because the structure it replaces was dead weight before. But it is also much less
stiff than plain carbon fibre, so matching the same stiffness takes more of it. Both effects scale with mass, so
there is a break-even: below some ratio of structure mass to battery mass, the idea loses on total mass no matter
how good its Wh/kg becomes.

Model [AI construction from field numbers]: a system needs energy E (Wh) and the stiffness that mass M_s of plain
composite provides.
  - Keep them separate: mass = E / e_batt + M_s.
  - Make the structure the battery: for a stiffness-limited part at fixed geometry the mass needed scales with the
    inverse modulus, so the structural part weighs M_s (mod_plain / mod_sb) and already stores
    M_s (mod_plain / mod_sb) e_sb; add a plain cell only for whatever energy is still missing.
This ignores packaging, safety margins, how load paths change, and the fact that a damaged structural battery is both
a structural and an electrical failure [AI, stated not modelled].

Sourced numbers (web search 2026-12-14, read not downloaded):
  - Chalmers structural battery composite: 30 Wh/kg, up from 24 Wh/kg in 2021, with cycling to 1000 cycles
    (Advanced Materials, "Unveiling the Multifunctional Carbon Fibre Structural Battery"; Chalmers press release).
    The group projects 75 Wh/kg at 75 GPa, and a Chalmers project page sets a second-generation goal of at least
    180 Wh/kg at 70 GPa. One undated Chalmers page claims 100 Wh/kg at 20 GPa; treated as unverified here.
  - So the previous note's "a few tens of Wh/kg" is confirmed: the measured value is 30 Wh/kg.
  - Conventional cell 250-300 Wh/kg [recall]; quasi-isotropic carbon-fibre composite modulus about 70 GPa [recall];
    the measured structural battery's modulus is taken as 25 GPa [recall from the same line of work, unverified].
Not UET-distinct: statics and bookkeeping. Note: Doc/NOTE_STRUCTURAL_BATTERY_BREAKEVEN_2026-12-14.md.
"""
E_BATT = 275.0        # Wh/kg, conventional cell [recall, midpoint of 250-300]
MOD_PLAIN = 70.0      # GPa, quasi-isotropic carbon fibre [recall]

CASES = {  # name: (energy density Wh/kg, modulus GPa)
    "Chalmers 2021 (24 Wh/kg)": (24.0, 25.0),
    "Chalmers now (30 Wh/kg)": (30.0, 25.0),
    "group projection (75 Wh/kg, 75 GPa)": (75.0, 75.0),
    "second-generation goal (180 Wh/kg, 70 GPa)": (180.0, 70.0),
    "the topic's 525 Wh/kg": (525.0, 25.0),
}

def mass_separate(e_wh, m_struct):
    return e_wh / E_BATT + m_struct

def mass_structural(e_wh, m_struct, e_sb, mod_sb):
    m_sb = m_struct * (MOD_PLAIN / mod_sb)
    stored = m_sb * e_sb
    return m_sb + max(0.0, (e_wh - stored) / E_BATT)

def saving(e_sb, mod_sb, ratio, e_wh=1000.0):
    """Mass saved (kg) by the structural battery at a structure-to-battery mass ratio."""
    m_struct = ratio * e_wh / E_BATT
    return mass_separate(e_wh, m_struct) - mass_structural(e_wh, m_struct, e_sb, mod_sb)

def win_range(e_sb, mod_sb, e_wh=1000.0, lo=1e-3, hi=1e3, n=4000):
    """Range of structure-to-battery mass ratios where the structural battery saves mass.

    The two ends behave differently, so the direction cannot be assumed: a large structure multiplies the stiffness
    penalty, while a small one leaves the stored energy too small to replace the cell. Scanned, not bisected.
    """
    rs = [lo * (hi / lo) ** (k / n) for k in range(n + 1)]
    wins = [r for r in rs if saving(e_sb, mod_sb, r, e_wh) > 0]
    return (min(wins), max(wins)) if wins else None

if __name__ == "__main__":
    # check 1: a structural battery as good as a cell and as stiff as the composite must win at every ratio
    w = win_range(E_BATT, MOD_PLAIN)
    print(f"check ideal case (275 Wh/kg at 70 GPa): wins from ratio {w[0]:.3g} to {w[1]:.3g} (the whole range)")
    # check 2: a structure that stores nothing can never win
    print(f"check zero storage: {win_range(0.0, 25.0)} (should be None)")
    # check 3: at a win-range edge the two designs must weigh the same
    w = win_range(525.0, 25.0)
    print(f"check edge of the 525 Wh/kg range at ratio {w[1]:.3f}: saving {saving(525.0, 25.0, w[1]):+.4f} kg "
          f"(should be about 0)")

    print("\nwhere each design saves mass (structure kg per kg of conventional battery it would replace):")
    for name, (e_sb, mod_sb) in CASES.items():
        w = win_range(e_sb, mod_sb)
        where = "never saves mass" if w is None else (
            f"saves mass only below {w[1]:.2f}" if w[0] <= 1.1e-3 else f"saves mass between {w[0]:.2f} and {w[1]:.2f}")
        print(f"   {name:44s} stiffness penalty x{MOD_PLAIN/mod_sb:.1f} | {where}")

    print("\nworked example: a 1000 Wh system (a 3.6 kg conventional pack) with 10 kg of structure")
    for name, (e_sb, mod_sb) in CASES.items():
        sep = mass_separate(1000.0, 10.0)
        sb = mass_structural(1000.0, 10.0, e_sb, mod_sb)
        print(f"   {name:44s} separate {sep:5.2f} kg | structural {sb:5.2f} kg | {sep - sb:+6.2f} kg")

    print("\nthe same with only 2 kg of structure (a ratio of 0.55):")
    for name, (e_sb, mod_sb) in CASES.items():
        sep = mass_separate(1000.0, 2.0)
        sb = mass_structural(1000.0, 2.0, e_sb, mod_sb)
        print(f"   {name:44s} separate {sep:5.2f} kg | structural {sb:5.2f} kg | {sep - sb:+6.2f} kg")
