"""How much cooler than the ions can the electrons stay in a burning p-B11 plasma, and does that rescue ignition? (topic 0.32, 2026-12-14).

Physics in words: bremsstrahlung_vs_pb11_power.py found P_fus/P_brems = 1.04 at best with T_e = T_i, and 1.47 if
T_e = T_i/2. Electrons cannot be held cool for free: hot ions keep passing energy to them by collisions
(the hotter the ions and the cooler the electrons, the faster), and part of the alpha energy goes straight to the
electrons. Electrons get rid of energy only by radiating. So T_e settles where
    heat from ions + alpha share to electrons = bremsstrahlung(T_e).
All three terms scale as density squared, so T_e/T_i again does not depend on density or size
(apart from the slow change of lnL).

Formulas [recall, NRL Plasma Formulary and Stix 1972]:
  ion -> electron exchange  P_ie = 1.5 n_e sum_i nu_ei (T_i - T_e),
      nu_ei = 1.8e-19 sqrt(m_e) Z_i^2 n_i lnL / (m_i T_e^1.5)   (cgs: g, cm^-3, eV; valid for T_e/m_e >> T_i/m_i)
  alpha share to ions  f_i(E0/E_c) = (1/y) * integral_0^y du / (1 + u^1.5),  y = E0/E_c,
      E_c = 14.8 A_alpha T_e (sum_j n_j Z_j^2 / (n_e A_j))^(2/3),  E0 = 8.68/3 MeV per alpha [AI: equal share]
  brems as in bremsstrahlung_vs_pb11_power.py (non-relativistic).
Ions are held at T_i; T_e is solved by bisection. Ignition margin with no other loss: M = P_fus / P_brems(T_e).
AI choices that favour fusion: non-relativistic brems only, no cyclotron loss, no conduction, best mix p:B = 11.2.
lnL = 15 and 20 are both shown [AI choice].
Not UET-distinct: the field's two-temperature power balance. Note: Doc/NOTE_HOT_ION_ELECTRON_BALANCE_2026-12-14.md.
"""
import math

KEV = 1.602176634e-16
E_F = 8.68e3                      # keV per reaction
C_B = 5.35e-37                    # W m^3 keV^-1/2
ME_G, AMU_G = 9.1093837e-28, 1.66053907e-24
X = math.sqrt(125.0)              # n_p / n_B
N_B = 1.0e20                      # m^-3; cancels except through lnL, which is fixed here
IONS = [(1.0, 1.007, X * N_B), (5.0, 11.009, N_B)]   # (Z, A, n)
N_E = sum(z * n for z, _, n in IONS)
TABLE = [(80.60, 4.126e-1), (148.10, 1.740e0), (272.12, 3.450e0), (500.00, 4.698e0)]

def p_fus(sv):
    return IONS[0][2] * IONS[1][2] * sv * 1e-22 * E_F * KEV

def p_brems(t_e):
    return C_B * N_E * math.sqrt(t_e) * sum(z * z * n for z, _, n in IONS)

def p_ie(t_i, t_e, lnl):
    tot = 0.0
    for z, a, n in IONS:
        nu = 1.8e-19 * math.sqrt(ME_G) * z * z * (n * 1e-6) * lnl / (a * AMU_G * (t_e * 1e3) ** 1.5)
        tot += nu
    return 1.5 * N_E * tot * (t_i - t_e) * KEV

def f_ion(t_e, n=2000):
    ec = 14.8 * 4.0 * t_e * (sum(n_j * z * z / (N_E * a) for z, a, n_j in IONS)) ** (2.0 / 3.0)
    y = (E_F / 3.0) / ec
    h = y / n
    s = sum(1.0 / (1.0 + ((k + 0.5) * h) ** 1.5) for k in range(n)) * h
    return s / y

def solve_te(t_i, sv, lnl):
    pf = p_fus(sv)
    def g(t_e):
        return (1.0 - f_ion(t_e)) * pf + p_ie(t_i, t_e, lnl) - p_brems(t_e)
    lo, hi = 1e-3 * t_i, t_i
    for _ in range(100):
        mid = 0.5 * (lo + hi)
        if g(mid) > 0:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)

if __name__ == "__main__":
    print("check f_ion: small y ->", round(f_ion(1e6), 4), "(expect 1)")
    for lnl in (15.0, 20.0):
        print(f"lnL = {lnl:.0f}")
        print("  T_i keV | T_e keV | T_e/T_i | alpha share to ions | M = P_fus/P_brems(T_e)")
        for t_i, sv in TABLE:
            t_e = solve_te(t_i, sv, lnl)
            print(f"  {t_i:7.1f} | {t_e:7.1f} | {t_e/t_i:7.3f} | {f_ion(t_e):19.3f} | {p_fus(sv)/p_brems(t_e):6.3f}")
