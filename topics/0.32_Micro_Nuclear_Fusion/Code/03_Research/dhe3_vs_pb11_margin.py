"""Is D-He3 a better small, clean fuel than p-B11 against X-ray loss, and how many neutrons does it cost?
(topic 0.32, 2026-12-14).

Physics in words: the author's goal for 0.32 is small, clean (aneutronic) fusion. p-B11 makes no neutrons but its
fusion power stays below its own X-ray loss (best 0.84 with cool electrons, about 0.4 at one temperature). D-He3
has only charge 1 x 2 to overcome instead of 1 x 5, so it fuses at lower temperature with far fewer electrons per
reaction, and its products (alpha + proton, 18.35 MeV) are charged. But the deuterons also fuse with each other,
and one D-D branch makes a 2.45 MeV neutron while the other makes tritium, which can burn with D into a 14.1 MeV
neutron. So D-He3 is "nearly clean": the question is how much better its margin is and what share of its energy
leaves as neutrons.

Method (one temperature T_e = T_i = T [AI choice, as in the single-temperature p-B11 numbers]):
  - Reactivities: Bosch-Hale 1992 (Nucl. Fusion 32 611) fit, coefficients from UWFDM-1268 Table 5 (read on the web
    2026-12-14, no download); valid 0.5-190 keV for D-He3 and 0.2-100 keV for the two D-D branches.
    The script reproduces the table's check values at 10, 50, 100 keV.
  - Q values [recall, standard]: D-He3 18.35 MeV; D(d,n)He3 3.27 MeV (neutron 2.45); D(d,p)T 4.03 MeV;
    D-T 17.59 MeV (neutron 14.1) if all bred tritium burns (worst case for neutrons).
  - X-rays: relativistic e-i + e-e (Xie 2024) from relativistic_brems_pb11_margin.py.
  - Mix: He3 fraction of the ions f = n_He / (n_D + n_He) = 0.5 and 0.7 (He3-rich, cleaner) [AI choice]; a
    D-rich mix is shown once to make the trade visible. Densities cancel in every ratio.
  - Neutron share two ways: bred tritium burns fully (worst case) or is removed before it burns.
  - p-B11 single-temperature margin recomputed with the same X-ray formula for comparison.
Not included: cyclotron loss, conduction, the He3 supply problem. Not UET-distinct.
Note: Doc/NOTE_DHE3_VS_PB11_MARGIN_2026-12-14.md.
"""
import math
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hot_ion_electron_balance as hb
import relativistic_brems_pb11_margin as rb

ALPHA_FS = 1 / 137.035999
BH = {  # C1..C7, mrc2 (keV), Z1 Z2  -- UWFDM-1268 Table 5 (Bosch-Hale 1992)
    "DHe3": ([5.51e-10, 6.42e-3, -2.03e-3, -1.91e-5, 1.36e-4, 0.0, 0.0], 1124572.0, 2),
    "DDn":  ([5.43e-12, 5.86e-3, 7.68e-3, 0.0, -2.96e-6, 0.0, 0.0], 937814.0, 1),
    "DDp":  ([5.66e-12, 3.41e-3, 1.99e-3, 0.0, 1.05e-5, 0.0, 0.0], 937814.0, 1),
}
CHECK = {"DHe3": {10: 2.12e-19, 50: 5.55e-17, 100: 1.72e-16}, "DDn": {10: 6.02e-19, 100: 2.68e-17}, "DDp": {10: 5.78e-19, 100: 2.24e-17}}
KEV = 1.602176634e-16
Q_DHE3, Q_DDN, Q_DDP, Q_DT = 18.35e3, 3.27e3, 4.03e3, 17.59e3          # keV
E_N_DDN, E_N_DT = 2.45e3, 14.1e3

def sigv(reac, t):
    """Bosch-Hale Maxwellian reactivity, cm^3/s."""
    c, mrc2, z1z2 = BH[reac]
    bg = math.pi * ALPHA_FS * z1z2 * math.sqrt(2 * mrc2)
    theta = t / (1 - t * (c[1] + t * (c[3] + t * c[5])) / (1 + t * (c[2] + t * (c[4] + t * c[6]))))
    xi = (bg * bg / (4 * theta)) ** (1 / 3)
    return c[0] * theta * math.sqrt(xi / (mrc2 * t ** 3)) * math.exp(-3 * xi)

def brems(t, ions):
    """ions: list of (Z, n) in m^-3; relativistic e-i + e-e."""
    n_e = sum(z * n for z, n in ions)
    tt = t / 511.0
    g = sum(z * z * n / n_e * rb.g_ei(tt, z) for z, n in ions)
    return rb.K_KEV * n_e ** 2 * math.sqrt(t) * (g + rb.g_ee(tt))

def dhe3(t, f, n_ion=1e20, with_dd=True, burn_t=True):
    n_he, n_d = f * n_ion, (1 - f) * n_ion
    p_main = n_d * n_he * sigv("DHe3", t) * 1e-6 * Q_DHE3 * KEV
    p_dd = p_n = 0.0
    if with_dd and t <= 100:
        rn, rp = 0.5 * n_d ** 2 * sigv("DDn", t) * 1e-6, 0.5 * n_d ** 2 * sigv("DDp", t) * 1e-6
        q_t, e_t = (Q_DT, E_N_DT) if burn_t else (0.0, 0.0)        # bred T burns fully, or is removed
        p_dd = (rn * Q_DDN + rp * (Q_DDP + q_t)) * KEV
        p_n = (rn * E_N_DDN + rp * e_t) * KEV
    p_x = brems(t, [(1, n_d), (2, n_he)])
    return (p_main + p_dd) / p_x, p_n / (p_main + p_dd) if p_main + p_dd > 0 else 0.0

def pb11_single_t(t, sv):
    return hb.p_fus(sv) / rb.p_brems_rel(t)

if __name__ == "__main__":
    print("check Bosch-Hale fit against UWFDM-1268 Table 6:")
    for r, vals in CHECK.items():
        print("   " + r + ": " + ", ".join(f"{t} keV {sigv(r, t):.3e} vs {v:.2e}" for t, v in vals.items()))
    print("\nD-He3, one temperature: fusion / X-ray power and neutron share of fusion energy")
    print(" T (keV) | He3 frac | P_fus/P_x | neutron share, bred T burnt | neutron share, bred T removed")
    for t in (30, 50, 70, 100, 150, 190):
        for f in (0.5, 0.7):
            r1, n1 = dhe3(t, f)
            r2, n2 = dhe3(t, f, burn_t=False)
            dd_note = "" if t <= 100 else "  (D-D fit ends at 100 keV: D-D left out)"
            print(f"   {t:4d} | {f:.1f} | {r1:6.2f} | {n1:.3f} | {n2:.3f}{dd_note}")
    print("note: a D-rich mix raises P_fus/P_x only by turning the plasma into D-D/D-T, e.g. "
          f"f = 0.1 at 50 keV gives {dhe3(50, 0.1)[0]:.2f} with neutron share {dhe3(50, 0.1)[1]:.2f}")
    print("\np-B11, one temperature, same X-ray formula: T | P_fus/P_x")
    for t, sv in hb.TABLE:
        print(f"   {t:6.1f} | {pb11_single_t(t, sv):.3f}")
