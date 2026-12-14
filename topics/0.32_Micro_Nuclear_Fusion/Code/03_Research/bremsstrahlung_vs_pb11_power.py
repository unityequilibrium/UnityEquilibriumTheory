"""Can a hot p-B11 plasma make fusion power faster than its electrons radiate it away as X-rays? (topic 0.32, 2026-12-14).

Physics in words: in a hot plasma every electron that swerves past a nucleus radiates an X-ray (bremsstrahlung).
Boron has charge 5, so each boron ion brings 5 electrons and deflects each of them 25 times more strongly (Z^2)
than a proton does. The loss grows only as sqrt(T_e), while p-B11 fusion needs hundreds of keV. Both powers grow as
density squared, so the ratio P_fusion / P_brems does not depend on density or size: it is a property of the fuel
and the temperature alone. If it is below 1, no hot plasma of any size can keep itself hot (ignite) on its own alphas.

Formulas:
    P_fus   = n_p n_B <sigma v> E_f,     E_f = 8.68 MeV per reaction (three alphas) [recall]
    P_brems = C_B n_e sqrt(T_e) sum(Z^2 n_i),  C_B = 5.35e-37 W m^3 keV^-1/2
              (NRL Plasma Formulary 1.69e-32 W cm^3 eV^-1/2, non-relativistic electron-ion only [recall])
    n_e = n_p + 5 n_B,  sum(Z^2 n_i) = n_p + 25 n_B.
With x = n_p/n_B the ratio is  R = x <sigma v> E_f / (C_B sqrt(T_e) (x+5)(x+25)),  largest at x = sqrt(125) = 11.2
[AI derivation: d/dx of x/((x+5)(x+25)) = 0].
Reactivity: thermal bare <sigma v> from Table 1 of arXiv 2606.01551 (same table as muon_pb11_yield_per_muon.py).
AI choices that FAVOUR fusion: T_e = T_i; non-relativistic brems only (relativistic electron-ion and electron-electron
brems add loss above ~100 keV); no cyclotron loss; no conduction; alphas deposit all their energy.
Not UET-distinct: the field's standard power balance (Lawson-type ideal ignition temperature).
Note: Doc/NOTE_BREMSSTRAHLUNG_VS_PB11_POWER_2026-12-14.md.
"""
import math

KEV = 1.602176634e-16
E_F = 8.68e3 * KEV
C_B = 5.35e-37
# T (keV), bare thermal <sigma v> (1e-22 m^3/s), arXiv 2606.01551 Table 1
TABLE = [(12.99, 7.276e-5), (43.87, 4.540e-2), (80.60, 4.126e-1),
         (148.10, 1.740e0), (272.12, 3.450e0), (500.00, 4.698e0)]

def ratio(t_i, sv, x, te_over_ti=1.0):
    t_e = t_i * te_over_ti
    return x * sv * 1e-22 * E_F / (C_B * math.sqrt(t_e) * (x + 5.0) * (x + 25.0))

def best_x(t, sv):
    grid = [0.5 + 0.01 * k for k in range(10000)]
    return max(grid, key=lambda x: ratio(t, sv, x))

if __name__ == "__main__":
    x0 = math.sqrt(125.0)
    print(f"analytic best p:B ratio {x0:.3f}; numeric check {best_x(272.12, 3.45):.2f}")
    print(" T_i keV | R(x=11.2,Te=Ti) | R(x=1) | R(Te=Ti/2)")
    for t, sv in TABLE:
        print(f" {t:7.2f} | {ratio(t, sv, x0):15.3f} | {ratio(t, sv, 1.0):6.3f} | {ratio(t, sv, x0, 0.5):10.3f}")
    rmax = max(ratio(t, sv, x0) for t, sv in TABLE)
    print(f"largest R in table (Te=Ti, non-relativistic) {rmax:.2f}")
