"""Can a p-B11 plasma trap its own X-rays, and what does trapping cost? (topic 0.32, 2026-12-14).

Physics in words: relativistic_brems_pb11_margin.py showed that a hot p-B11 plasma whose X-rays escape freely loses
more to X-rays than it gains from fusion (best ratio 0.84), at any size. The ratio was size-free because every
X-ray left. If the plasma is thick enough, an X-ray is re-absorbed by an electron before it reaches the edge
(inverse bremsstrahlung), so the inside fills with a radiation field that approaches a blackbody at the plasma
temperature. The net loss is then only what leaves the surface, sigma T^4 per unit area. Surface grows as R^2 while
fusion grows as R^3, so size enters for the first time: a sphere bigger than some radius out-produces its loss.
The price: the blackbody field at 100-300 keV holds a very large energy density a T^4, and the driver must fill it
too, before any burn.

Method (single temperature T_e = T_i = T, an AI choice: in a thick plasma the electrons no longer drain to escaping
X-rays, so the cool-electron state of the earlier waves no longer applies):
  - Kirchhoff in local thermal equilibrium: emission per volume = c a T^4 * kappa_P (Planck-mean absorption), so
    kappa_P = P_brems / (c a T^4) and the optical-depth-one radius is R_thick = c a T^4 / P_brems. Exact in LTE;
    uses the relativistic P_brems (e-i + e-e) of Xie 2024 from relativistic_brems_pb11_margin.py.
  - Burn condition for a thick sphere: P_fus (4/3 pi R^3) >= sigma T^4 (4 pi R^2), so R_burn = 3 sigma T^4 / P_fus.
    With sigma = c a / 4 this gives the identity R_burn / R_thick = (3/4) P_brems / P_fus.
  - Energy to heat the burning sphere: (a T^4 + 3/2 (n_e + n_i) T) (4/3) pi R_burn^3.
Not included: Compton scattering (adds opacity, AI expects it helps trapping), radiation pressure driving expansion,
electron heat conduction, alpha escape, burn time, electron degeneracy (the E_F/T column flags where it matters). p:B = 11.2 and the thermal <sigma v> table as before.
Nearest known theory: radiation-trapped (optically thick) burn, e.g. high-rho-R ICF and stellar cores [recall].
Not UET-distinct. Note: Doc/NOTE_XRAY_TRAPPING_PB11_2026-12-14.md.
"""
import math
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hot_ion_electron_balance as hb
import relativistic_brems_pb11_margin as rb

C = 2.99792458e8
A_RAD = 7.565723e-16                      # J m^-3 K^-4
SIGMA = 5.670374419e-8                    # W m^-2 K^-4
K_PER_KEV = 1.160451812e7
AMU_G = 1.66053907e-24
X = hb.X
NE_PER_B = X + 5.0                        # electrons per boron nucleus
NI_PER_B = X + 1.0
AMU_PER_B = X * 1.007 + 11.009
SOLID_B_NE = 5 * 2.34 / (11.009 * AMU_G) * 1e6   # electrons per m^3 in solid boron (2.34 g/cm^3) [recall density]

def scale(n_e):
    """P_fus and P_brems in the helper modules use hb.N_E; both scale as n_e^2."""
    return (n_e / hb.N_E) ** 2

def a_t4(t):
    return A_RAD * (t * K_PER_KEV) ** 4

def r_thick(t, n_e):
    return C * a_t4(t) / (rb.p_brems_rel(t) * scale(n_e))

def r_burn(t, sv, n_e):
    return 3 * SIGMA * (t * K_PER_KEV) ** 4 / (hb.p_fus(sv) * scale(n_e))

def e_matter(t, n_e):
    return 1.5 * n_e * (1 + NI_PER_B / NE_PER_B) * t * hb.KEV

def fermi_kev(n_e):
    """Electron Fermi kinetic energy (relativistic); where it nears T the classical formulas used here stop holding."""
    pc = 1.054571817e-34 * (3 * math.pi ** 2 * n_e) ** (1.0 / 3.0) * C
    mc2 = 9.1093837e-31 * C ** 2
    return (math.sqrt(pc ** 2 + mc2 ** 2) - mc2) / hb.KEV

def rho_g_cc(n_e):
    return n_e / NE_PER_B * AMU_PER_B * AMU_G * 1e-6

if __name__ == "__main__":
    print(f"check sigma = c a / 4: {SIGMA:.6e} vs {C*A_RAD/4:.6e}")
    print(f"solid boron n_e = {SOLID_B_NE:.2e} m^-3")
    for t, sv in hb.TABLE:
        pf, pb = hb.p_fus(sv), rb.p_brems_rel(t)
        n_star = a_t4(t) / (1.5 * (1 + NI_PER_B / NE_PER_B) * t * hb.KEV)
        print(f"\nT = {t:.1f} keV: P_fus/P_brems = {pf/pb:.3f}; a T^4 = {a_t4(t):.2e} J/m^3; "
              f"radiation = matter energy at n_e = {n_star:.2e} m^-3 (rho = {rho_g_cc(n_star):.2e} g/cm^3)")
        print(f"   identity R_burn/R_thick = {r_burn(t, sv, 1e32)/r_thick(t, 1e32):.4f} vs 0.75 P_brems/P_fus = {0.75*pb/pf:.4f}")
        print("   n_e (m^-3) | x solid | R_thick (m) | R_burn (m) | rho R_burn (g/cm^2) | E_rad/E_matter | E_heat (J) | E_F/T")
        for n_e in (1e31, 1e32, 1e33, 1e34, 1e35, 1e36):
            rt, rbn = r_thick(t, n_e), r_burn(t, sv, n_e)
            vol = 4.0 / 3.0 * math.pi * rbn ** 3
            e_heat = (a_t4(t) + e_matter(t, n_e)) * vol
            print(f"   {n_e:9.0e} | {n_e/SOLID_B_NE:7.0f} | {rt:10.3e} | {rbn:10.3e} | {rho_g_cc(n_e)*rbn*100:10.3e} | "
                  f"{a_t4(t)/e_matter(t, n_e):9.2e} | {e_heat:9.2e} | {fermi_kev(n_e)/t:5.2f}")
