"""Thermodynamic ceiling of battery specific energy (topic 0.33, 2026-12-13).

Ceiling = -dG_reaction / (mass of reactants), with no inactive mass (electrolyte, current collectors, casing, structure).
dG values are recalled standard Gibbs energies of formation at 298 K [recall, not re-checked]. Practical cells reach
roughly a third to a half of the ceiling because inactive mass is unavoidable [AI estimate from field figures].
Not UET-distinct: standard thermodynamics. Note: Doc/NOTE_CHEMICAL_ENERGY_CEILING_2026-12-13.md.
"""
WH_PER_KJ = 1 / 3.6
COUPLES = {  # name: (-dG kJ per formula unit of product, reactant mass g per formula unit)
    "graphite LiC6 / CoO2 -> LiCoO2 (0.5 Li cycled per LiCoO2, 3.9 V)": (0.5 * 96.485 * 3.9, 0.5 * 79.0 + 97.9),
    "2Li + S -> Li2S": (439.1, 2 * 6.94 + 32.06),
    "2Li + O2 -> Li2O2": (571.0, 2 * 6.94 + 32.00),
    "H2 + 1/2 O2 -> H2O (liquid)": (237.1, 18.02),
    "Li + 1/2 F2 -> LiF": (587.7, 6.94 + 19.00),
    "Be + 1/2 O2 -> BeO": (580.1, 9.01 + 16.00),
}

def specific_energy_wh_per_kg(minus_dg_kj: float, mass_g: float) -> float:
    return minus_dg_kj * WH_PER_KJ / (mass_g / 1000.0)

if __name__ == "__main__":
    for name, (dg, m) in COUPLES.items():
        print(f"{specific_energy_wh_per_kg(dg, m):8.0f} Wh/kg  {name}")
