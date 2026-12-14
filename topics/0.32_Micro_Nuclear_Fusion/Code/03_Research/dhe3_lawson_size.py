"""How small can an igniting D-He3 plasma be? Lawson condition and a size bound (topic 0.32, 2026-12-14).

Author decision 2026-12-14 (chat, "นับ ไปต่อ D-He3"): D-He3 with 1-6 % of its energy in D-D neutrons counts as
clean for 0.32. dhe3_vs_pb11_margin.py showed D-He3 out-produces its X-rays 2.6-4.6x at 50-100 keV.

Physics in words: beating the X-rays is not enough. The plasma also leaks heat (particles and heat diffuse across
the magnetic field to the wall). It ignites when the charged fusion power left after X-rays replaces that leak.
The leak time tau_E needed sets n tau_E (the Lawson condition). A stronger field holds denser plasma (the pressure
limit beta = 2 mu0 p / B^2), so tau_E can be shorter; and heat diffuses across the field a distance about
sqrt(chi tau_E), which sets the smallest radius. Strong fields and high beta make small devices.

Method (one temperature, He3 fraction 0.5, as in dhe3_vs_pb11_margin.py; neutrons leave and do not heat):
  - Ignition: P_charged - P_x >= W / tau_E, W = 3/2 (n_e + n_i) T, so n_i tau_E = 3/2 (2.5 n_i^2) T / (P_charged - P_x).
  - Density from the pressure limit: (n_e + n_i) T = beta B^2 / (2 mu0); beta 0.1 (tokamak-like) and 0.5
    (high-beta, field-reversed or mirror type) [AI choices].
  - Heat diffusivity, two bounds [AI choice of bounds]:
      Bohm (pessimistic, often seen in poorly confined plasmas): chi_B = T / (16 e B);
      classical ion (optimistic floor): chi_cl = rho_D^2 nu_D, rho_D = sqrt(m_D T) / (e B), nu_D from the NRL ion
      collision rate 4.8e-8 mu^-1/2 Z^2 n lnL T^-3/2 (cgs, eV) summed over D and He3 targets, lnL = 20.
  - Minimum radius a = sqrt(chi tau_E); plasma energy in a sphere of that radius, for scale.
  - Second floor: the fusion products must stay inside to heat the plasma. Gyroradius of the 14.7 MeV proton
    (the larger orbit) rho_p = p / (e B); a plasma smaller than a few rho_p loses them [AI: "a few" = 3].
Not included: cyclotron radiation (large at 50-100 keV and 5-20 T; needs a sourced opacity and wall-reflection
formula, next wave), alpha and proton slowing (taken as instant), heating and current drive. Device scaling laws
(tokamak, FRC) are not used. Not UET-distinct. Note: Doc/NOTE_DHE3_LAWSON_SIZE_2026-12-14.md.
"""
import math
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dhe3_vs_pb11_margin as dh

KEV_J = 1.602176634e-16
E = 1.602176634e-19
MU0 = 4e-7 * math.pi
M_D = 2.014 * 1.66053907e-27
F = 0.5
LNL = 20.0

def ntau(t):
    n = 1e20
    ions = [(1, (1 - F) * n), (2, F * n)]
    p_x = dh.brems(t, ions)
    ratio, n_share = dh.dhe3(t, F, n_ion=n)
    p_ch = ratio * p_x * (1 - n_share)
    if p_ch <= p_x:
        return float("inf")
    return 1.5 * 2.5 * n * n * t * KEV_J / (p_ch - p_x)   # n_i tau_E in m^-3 s

def rho_product(b, e_mev=14.7, m=1.67262192e-27, z=1):
    p = math.sqrt(2 * m * e_mev * 1e6 * E)
    return p / (z * E * b)

def chi_bohm(t, b):
    return t * 1e3 / (16 * b)

def chi_classical(t, b, n_i):
    rho2 = M_D * t * KEV_J / (E * b) ** 2
    n_cgs = n_i * 1e-6
    nu = 4.8e-8 / math.sqrt(2.014) * ((1 - F) * 1 + F * 4) * n_cgs * LNL * (t * 1e3) ** -1.5
    return rho2 * nu

if __name__ == "__main__":
    print(f"check: 3.6 MeV alpha gyroradius at 10 T = {rho_product(10.0, 3.6, 6.6446573e-27, 2):.4f} m")
    print("check: Bohm chi at 1 keV, 1 T = 62.5 m^2/s:", chi_bohm(1.0, 1.0))
    print("\n T (keV) | n_i tau_E needed (m^-3 s) | n T tau_E (keV m^-3 s)")
    for t in (50, 70, 100):
        print(f"   {t:4d} | {ntau(t):.2e} | {ntau(t)*t:.2e}")
    t = 70
    print(f"\nat T = {t} keV: B (T) | beta | n_i (m^-3) | tau_E (s) | a Bohm (m) | a classical (m) | 3 rho_p (m) | energy in Bohm sphere (J)")
    for b in (5.0, 10.0, 20.0):
        for beta in (0.1, 0.5):
            n_i = beta * b * b / (2 * MU0) / (2.5 * t * KEV_J)
            tau = ntau(t) / n_i
            ab = math.sqrt(chi_bohm(t, b) * tau)
            ac = math.sqrt(chi_classical(t, b, n_i) * tau)
            w = 1.5 * 2.5 * n_i * t * KEV_J * 4 / 3 * math.pi * ab ** 3
            print(f"   {b:5.0f} | {beta:.1f} | {n_i:.2e} | {tau:8.3f} | {ab:8.2f} | {ac:9.4f} | {3*rho_product(b):6.3f} | {w:.2e}")
    print("\nfloor device (radius = max(a classical, 3 rho_p)) at T = 70 keV, beta 0.5:")
    for b in (10.0, 20.0):
        n_i = 0.5 * b * b / (2 * MU0) / (2.5 * t * KEV_J)
        a = max(math.sqrt(chi_classical(t, b, n_i) * ntau(t) / n_i), 3 * rho_product(b))
        w = 1.5 * 2.5 * n_i * t * KEV_J * 4 / 3 * math.pi * a ** 3
        print(f"   B {b:4.0f} T: radius {a:.3f} m, plasma energy {w:.2e} J, chi allowed {a*a*n_i/ntau(t):.3f} m^2/s "
              f"(Bohm {chi_bohm(t, b):.0f}, classical {chi_classical(t, b, n_i):.2e})")
