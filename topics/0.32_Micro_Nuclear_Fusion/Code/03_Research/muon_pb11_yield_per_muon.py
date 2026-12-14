"""How many p-B11 reactions can one muon make in its lifetime, using a published muon-enhanced reactivity? (topic 0.32, 2026-12-14).

Follows muon_catalysis_balance.py: repaying a 6 GeV muon needs 691 (heat) or 1728 (electric) p-B11 reactions.
Reactivity <sigma v> for a p-mu atom hit by 11B: Table 1 of Wang, Chen, Ma and Cui, arXiv 2606.01551 (2026),
"SC treatment" (semi-classical three-body) and bare nuclei, in units of 1e-22 m^3/s; read from the arXiv HTML
page on 2026-12-14 (no download). Values are typed here from that table.
Upper bound [AI choice, favours the idea]: the p-mu atom sits in boron at solid density (2.34 g/cm^3 [recall])
for the muon's whole lifetime tau = 2.197 us, with no muon loss to transfer or sticking:
    X = n_B <sigma v> tau.
Not UET-distinct: reaction-rate counting with a published reactivity. Note: Doc/NOTE_MUON_PB11_YIELD_2026-12-14.md.
"""
TAU, AMU = 2.197e-6, 1.66053907e-27
N_B = 2340.0 / (11.009 * AMU)          # 11B atoms per m^3 at solid density
# T (keV), bare, SC  [1e-22 m^3/s], arXiv 2606.01551 Table 1
TABLE = [
    (0.10, 1.120e-42, 3.016e-19), (0.34, 7.418e-27, 4.933e-16), (1.14, 2.038e-16, 1.136e-11),
    (3.85, 1.465e-9, 3.422e-7), (12.99, 7.276e-5, 1.311e-4), (43.87, 4.540e-2, 6.263e-3),
    (80.60, 4.126e-1, 1.230e-1), (148.10, 1.740e0, 9.266e-1), (272.12, 3.450e0, 2.256e0),
    (500.00, 4.698e0, 2.964e0),
]

def reactions_per_muon(sv_1e22):
    return N_B * sv_1e22 * 1e-22 * TAU

if __name__ == "__main__":
    print(f"boron density {N_B:.2e} m^-3")
    for t, bare, sc in TABLE:
        print(f"T {t:7.2f} keV: SC/bare {sc/bare:9.2e}, reactions per muon (SC) {reactions_per_muon(sc):.2e}")
    best = max(reactions_per_muon(sc) for _, _, sc in TABLE)
    print(f"largest X in table {best:.0f} against 691 (heat) and 1728 (electric) needed")
