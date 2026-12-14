"""Does the p-B11 fusion margin survive relativistic bremsstrahlung? (topic 0.32, 2026-12-14).

Physics in words: hot_ion_electron_balance.py found electrons settling at T_e = 170-280 keV with a fusion/X-ray
margin of 1.3-1.45, using the slow-electron (non-relativistic) X-ray formula. At these temperatures the electrons move
at a large fraction of c. Two things then add loss: each electron-ion swerve radiates more, and electron-electron
collisions, which radiate almost nothing at low T (two equal charges have no changing dipole), start to radiate
about as much as electron-ion collisions.

Source: H. Xie, "Bremsstrahlung radiation power in fusion plasmas revisited", Plasma Phys. Control. Fusion 66 (2024)
125005, arXiv 2404.11540v2, read on the arXiv HTML page 2026-12-14 (no download):
  P = K n_e^2 sqrt(T_e) [ sum_i (Z_i^2 n_i/n_e) g_ei(t, Z_i) + g_ee(t) ],  t = T_e / 511 keV,
  K = 32 pi e^6 / (3 (4 pi eps0)^3 h m_e c^3) * (2 pi / (3 m_e))^(1/2)          (Eq. 61, and the multi-ion form in Sec. 5)
  g_ei = c0 (1 + f_nr - f_z) + f_r  (Eqs. 62-65, fit #1, t <= 10), g_ee = F_ee F_NR (1 + 0.53t + 9.48t^2 - 0.67t^3 + 0.027t^4)
  (Eqs. 66-68). Stated fit error below 1 %.
c0 is not printed in the scraped text. c0 = 2 sqrt(3)/pi [AI inference] is checked against both limits the paper
states: g_ei -> 1 as t -> 0 and g_ei^nr -> 2 sqrt(3)/pi at large t/Z^2.
Everything else is as in hot_ion_electron_balance.py (NRL ion-electron exchange, Stix alpha share, p:B = 11.2,
no cyclotron loss, no conduction). Not UET-distinct. Note: Doc/NOTE_RELATIVISTIC_BREMS_PB11_MARGIN_2026-12-14.md.
"""
import math
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hot_ion_electron_balance as hb

E, EPS0, H, ME, C = 1.602176634e-19, 8.8541878128e-12, 6.62607015e-34, 9.1093837e-31, 2.99792458e8
K_SI = 32 * math.pi * E**6 / (3 * (4 * math.pi * EPS0)**3 * H * ME * C**3) * math.sqrt(2 * math.pi / (3 * ME))
K_KEV = K_SI * math.sqrt(1e3 * E)          # W m^3 keV^-1/2
C0 = 2 * math.sqrt(3) / math.pi
CNR = [0.4302, 24.2255e-5, 0.7546e-5, 0.5282, 0.3301, 0.0911]
CR = [0.55467, 2.6346, -2.277595, 1.1480, -0.36465, 0.07451, -0.00975, 0.0007885, -3.5841e-5, 6.99834e-7]
CZ = [5.760e4, 3.440, 16.80, 0.1333]

def g_ei(t, z):
    f_nr = CNR[0] * (1 - math.exp(-(CNR[1] * z * z / t) ** CNR[3])) \
        - (CNR[0] + CNR[5]) * math.exp(-(t / (CNR[2] * z * z)) ** CNR[4])
    f_r = C0 * sum(c * t ** (j + 1) for j, c in enumerate(CR))
    w = 100 * t * math.sqrt(10 / z)
    f_z = (z / 10) * CZ[0] * w ** CZ[1] / (math.exp(CZ[2] * w ** CZ[3]) - 1)
    return C0 * (1 + f_nr - f_z) + f_r

def g_ee(t):
    f_ee = 0.5 * (math.tanh(0.602 * (math.log10(t) + 5.06)) + 1)
    f_nr = t * 6 * math.sqrt(3) / (math.sqrt(2) * math.pi) * 0.5 * (math.tanh(-2.153 * math.log10(t / 0.43)) + 1)
    return f_ee * f_nr * (1 + 0.53 * t + 9.48 * t**2 - 0.67 * t**3 + 0.027 * t**4)

def p_brems_rel(t_e):
    t = t_e / 511.0
    ions = sum(z * z * n / hb.N_E * g_ei(t, z) for z, _, n in hb.IONS)
    return K_KEV * hb.N_E**2 * math.sqrt(t_e) * (ions + g_ee(t))

def solve_te(t_i, sv, lnl, brems):
    pf = hb.p_fus(sv)
    lo, hi = 1e-3 * t_i, t_i
    for _ in range(100):
        mid = 0.5 * (lo + hi)
        if (1 - hb.f_ion(mid)) * pf + hb.p_ie(t_i, mid, lnl) - brems(mid) > 0:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)

if __name__ == "__main__":
    print(f"K = {K_KEV:.3e} W m^3 keV^-1/2 (NRL coefficient used before: {hb.C_B:.2e})")
    print(f"K * 2sqrt(3)/pi = {K_KEV*C0:.3e} (equals the NRL coefficient: NRL uses Gaunt factor 2sqrt(3)/pi)")
    print(f"limit t -> 0: g_ei(t=1e-12, Z=1) = {g_ei(1e-12, 1):.4f} (paper: 1, so c0 = 2sqrt(3)/pi is consistent)")
    print(f"g_ee(t)/t at t=1e-2 = {g_ee(1e-2)/1e-2:.3f}, Eq. 58 without Elwert factor {C0*3/math.sqrt(2):.3f}")
    for te in (50, 100, 170, 280):
        print(f"T_e {te} keV: relativistic/non-rel brems = {p_brems_rel(te)/hb.p_brems(te):.3f}, "
              f"e-e share = {g_ee(te/511)/(g_ee(te/511)+sum(z*z*n/hb.N_E*g_ei(te/511,z) for z,_,n in hb.IONS)):.2f}")
    for lnl in (15.0, 20.0):
        print(f"lnL = {lnl:.0f}:  T_i | T_e | M = P_fus / P_brems_rel(T_e)")
        for t_i, sv in hb.TABLE:
            t_e = solve_te(t_i, sv, lnl, p_brems_rel)
            print(f"   {t_i:6.1f} | {t_e:6.1f} | {hb.p_fus(sv)/p_brems_rel(t_e):.3f}")
