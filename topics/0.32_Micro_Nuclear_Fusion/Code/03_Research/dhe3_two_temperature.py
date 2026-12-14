"""Can a small D-He3 plasma run with electrons colder than ions, and what does it cost? (topic 0.32, 2026-12-14).

dhe3_cyclotron.py assumed T_e = T_i. Both losses (X-rays, cyclotron) come from electrons and grow with T_e, while
fusion grows with T_i, so T_e < T_i would help. This wave asks whether the plasma settles there by itself.

Physics in words: the fusion products are fast (14.7 MeV protons, 3.6 MeV alphas). A fast ion slows on electrons
when it moves faster than the critical speed, and on ions below it. The 14.7 MeV proton is far above its critical
energy, so most fusion energy goes into electrons. The electrons then radiate part of it and pass the rest to the
ions by collisions, which needs T_e > T_i. So the plasma tends to settle with electrons at least as hot as ions,
the opposite of what the losses want [expectation before the numbers]. A cold-electron mode needs a way to put
product energy into ions directly (for example "alpha channeling" by waves, Fisch and Rax 1992 [recall]); its
upper bound is tested by sending all charged product energy to ions.

Field model (no new physics):
  - Ion share of a fast ion's energy (Stix 1972 [recall]): G(x) = (1/x) int_0^x du / (1 + u^1.5), x = E0 / E_c,
    E_c = 14.8 A_b T_e [sum_j n_j Z_j^2 / (n_e A_j)]^(2/3). Check: D-T alpha at T_e 10 keV, E_c about 33 T_e.
  - Electron-ion heat exchange (NRL Formulary [recall]): dT_e/dt = sum_j nu_j (T_i - T_e),
    nu_j = 1.8e-19 sqrt(m_e m_j) Z_j^2 n_j lnL / (m_e T_i + m_j T_e)^1.5 (cgs, g, eV), lnL 20. Check against
    2 (m_e/m_p) times the NRL electron collision rate 2.91e-6 n lnL T_e^-1.5.
  - Fusion at T_i (Bosch-Hale), X-rays and cyclotron at T_e (dhe3_cyclotron.py, Cai et al. 2022 eq. 30).
  - Products split as in D-He3 (3.6 MeV alpha, 14.7 MeV proton) for all charged fusion power, including the few %
    from D-D [AI simplification]. Products slow down instantly where they are born.
  - Same tau_E for ions and electrons [AI choice]. Pressure n_i T_i + n_e T_e = beta B^2 / 2 mu0.
  - Two-temperature balance, solved for T_e and tau_E at each T_i:
      ions:      G_i P_ch - P_ie = 1.5 n_i T_i / tau_E
      electrons: (1 - G_i) P_ch + P_ie - P_x(T_e) - P_cyc(T_e) = 1.5 n_e T_e / tau_E
Not included: relativistic corrections to the exchange rate at T_e of 50-100 keV, profiles, product losses.
Not UET-distinct. Note: Doc/NOTE_DHE3_TWO_TEMPERATURE_2026-12-14.md.
"""
import math
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dhe3_cyclotron as cy
import dhe3_lawson_size as ls
import dhe3_vs_pb11_margin as dh

KEV_J = ls.KEV_J
MU0 = ls.MU0
F = ls.F
LNL = 20.0
M_E_G = 9.1093837e-28
AMU_G = 1.66053907e-24
SPECIES = [(1, 2.014, 1 - F), (2, 3.016, F)]   # Z, A, fraction of ions
PRODUCTS = [(3.6e3, 4.0), (14.7e3, 1.0)]       # E0 (keV), A_b

def g_ion(x, steps=4000):
    """Fraction of a fast ion's energy given to ions (Stix 1972), midpoint rule."""
    if x <= 0:
        return 1.0
    h = x / steps
    return sum(h / (1 + ((k + 0.5) * h) ** 1.5) for k in range(steps)) / x

def e_crit(a_b, t_e, species=SPECIES):
    n_e = sum(z * fr for z, a, fr in species)
    s = sum(fr * z * z / (n_e * a) for z, a, fr in species)
    return 14.8 * a_b * t_e * s ** (2 / 3)

def ion_share(t_e):
    tot = sum(e0 for e0, a in PRODUCTS)
    return sum(e0 * g_ion(e0 / e_crit(a, t_e)) for e0, a in PRODUCTS) / tot

def nu_exchange(t_i, t_e, n_i):
    """Sum over ion species of the NRL electron-ion energy exchange rate, s^-1."""
    tot = 0.0
    for z, a, fr in SPECIES:
        m_j = a * AMU_G
        tot += 1.8e-19 * math.sqrt(M_E_G * m_j) * z * z * fr * n_i * 1e-6 * LNL / (M_E_G * t_i * 1e3 + m_j * t_e * 1e3) ** 1.5
    return tot

def powers(t_i, t_e, b, beta, r, a, gi=None, eta=0.0, capture=1.0):
    n_i = beta * b * b / (2 * MU0) / ((t_i + (1 + F) * t_e) * KEV_J)
    n_e = (1 + F) * n_i
    n = 1e20
    ratio, nsh = dh.dhe3(t_i, F, n_ion=n)
    ions_ref = [(1, (1 - F) * n), (2, F * n)]
    p_ch = ratio * dh.brems(t_i, ions_ref) * (1 - nsh) * (n_i / n) ** 2 * capture   # capture: share of product energy kept
    p_x = dh.brems(t_e, [(1, (1 - F) * n_i), (2, F * n_i)])
    p_c = cy.cyclotron_per_m3(t_e, n_e, b, r, a)
    p_ie = 1.5 * n_e * (t_i - t_e) * KEV_J * nu_exchange(t_i, t_e, n_i)
    if gi is None:
        g0 = ion_share(t_e)
        gi = g0 + eta * (1 - g0)   # channeled share eta (Parisi et al. 2026 eq. 14)
    return n_i, n_e, p_ch, p_x, p_c, p_ie, gi

def solve(t_i, b, beta, r, a, gi=None, eta=0.0, capture=1.0):
    """Return (T_e, n_i tau_E, ion share) for the steady two-temperature balance, or None if it cannot ignite."""
    def resid(t_e):
        n_i, n_e, p_ch, p_x, p_c, p_ie, g = powers(t_i, t_e, b, beta, r, a, gi, eta, capture)
        ion = (g * p_ch - p_ie) / (1.5 * n_i * t_i)
        ele = ((1 - g) * p_ch + p_ie - p_x - p_c) / (1.5 * n_e * t_e)
        return ion - ele
    lo, hi = 0.5, 3.0 * t_i
    grid = [lo * (hi / lo) ** (k / 400) for k in range(401)]
    for t0, t1 in zip(grid, grid[1:]):
        if resid(t0) * resid(t1) <= 0:
            for _ in range(80):
                tm = 0.5 * (t0 + t1)
                if resid(t0) * resid(tm) <= 0:
                    t1 = tm
                else:
                    t0 = tm
            t_e = 0.5 * (t0 + t1)
            n_i, n_e, p_ch, p_x, p_c, p_ie, g = powers(t_i, t_e, b, beta, r, a, gi, eta, capture)
            net = p_ch - p_x - p_c
            if net <= 0:
                return None
            tau = 1.5 * (n_i * t_i + n_e * t_e) * KEV_J / net
            return t_e, n_i * tau, g
    return None

def one_t(t, b, beta, r, a):
    n_i, n_e, p_ch, p_x, p_c, p_ie, g = powers(t, t, b, beta, r, a)
    net = p_ch - p_x - p_c
    return 1.5 * (n_i + n_e) * t * KEV_J * n_i / net if net > 0 else float("inf")

if __name__ == "__main__":
    ec = e_crit(4.0, 10.0, [(1, 2.014, 0.5), (1, 3.016, 0.5)])
    print(f"check: D-T alpha critical energy at T_e 10 keV = {ec:.0f} keV = {ec/10:.1f} T_e (field ~33 T_e [recall])")
    print(f"check: G(x -> 0) = {g_ion(1e-6):.6f} (limit 1); D-T alpha ion share at 10 keV = {g_ion(3500/ec):.3f}")
    nu_nrl = nu_exchange(1e-6, 10.0, 1e20) / ((1 - F) / 2.014 + F * 4 / 3.016)   # strip species weights -> per unit Z^2/A
    nu_alt = 2 * (9.1093837e-28 / 1.66053907e-24) * 2.91e-6 * 1e14 * LNL * (10e3) ** -1.5
    print(f"check: exchange rate per unit Z^2/A at T_e 10 keV, n 1e20: {nu_nrl:.3e} vs 2 (m_e/m_u) nu_e {nu_alt:.3e} s^-1")
    print(f"check: T_e = T_i path reproduces dhe3_cyclotron n_i tau_E at 70 keV: {one_t(70, 10.0, 0.5, 0.9, 3*ls.rho_product(10.0)):.4e}"
          f" vs {cy.case(70, 10.0, 0.5, 0.9, 3*ls.rho_product(10.0))[3]:.4e}")

    b, beta, r = 10.0, 0.5, 0.9
    a = 3 * ls.rho_product(b)
    print(f"\nfloor device: B {b:.0f} T, beta {beta}, R {r}, radius {a:.3f} m")
    print(" T_i (keV) | ion share of product energy at T_e=T_i | one-T n_i tau_E | self-consistent T_e, n_i tau_E | all products to ions: T_e, n_i tau_E")
    for t_i in (40, 50, 60, 70, 80, 100):
        s1 = one_t(t_i, b, beta, r, a)
        s2 = solve(t_i, b, beta, r, a)
        s3 = solve(t_i, b, beta, r, a, gi=1.0)
        f2 = f"{s2[0]:6.1f} keV, {s2[1]:.2e}" if s2 else "no ignition"
        f3 = f"{s3[0]:6.1f} keV, {s3[1]:.2e}" if s3 else "no ignition"
        print(f"   {t_i:4d} | {ion_share(t_i):.3f} | {s1:.2e} | {f2} | {f3}")
