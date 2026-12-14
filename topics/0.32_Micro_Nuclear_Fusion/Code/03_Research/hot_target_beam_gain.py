"""How hot must the boron target be before electrons stop draining a fast proton? (topic 0.32, 2026-12-14).

Follows beam_target_pb11_gain.py (cold boron: gain about 1e-3) and laser_pb11_shot_gain.py (record laser shot fits that).
1. Fully ionised boron-11 plasma at solid density (n_B = 1.28e23 cm^-3, n_e = 5 n_B), T_e = T_i = T [AI choice].
2. Slowing of a test proton (speed v) on each species s (Sivukhin / NRL form, CGS):
       dE/dx = - sum_s 4 pi n_s Z_s^2 e^4 lnL / (m_s v^2) [psi(x_s) - (m_s/m_p) x_s psi'(x_s)],
       x_s = m_s v^2 / (2 T), psi(x) = erf(sqrt x) - 2 sqrt(x/pi) exp(-x), psi'(x) = 2 sqrt(x/pi) exp(-x).
   Cold limit psi -> 1 gives the usual 1/v^2 drag. lnL = 10 [AI choice].
   Hot electrons (v_te > v) give drag proportional to v instead: the proton then mostly slows on boron ions.
3. Thick-target yield and gain as before: Y = int n_B sigma / (dE/dx) dE, G = Y x 8.68 MeV / E0,
   sigma in Gamow form with S = 197 MeV b (resonances ignored), E0 = 0.675 MeV [AI choice]; integration stops
   where the proton reaches 1.5 T (it has joined the plasma).
4. Not counted: the energy to heat the target to T, and bremsstrahlung from hot electrons. This gives the
   beam's own gain only, the most favourable view.
Not UET-distinct: classical plasma stopping. Note: Doc/NOTE_HOT_TARGET_BEAM_GAIN_2026-12-14.md.
"""
import math
E_CGS, KEV = 4.80320471e-10, 1.602176634e-9      # statC, erg per keV
M_E, M_P, M_B = 9.1093837e-28, 1.67262192e-24, 11.009 * 1.66053907e-24
N_B = 1.28e23
LNL = 10.0
ALPHA, AMU_KEV, Q = 1 / 137.036, 931494.10, 8.68e3

def psi(x):
    return math.erf(math.sqrt(x)) - 2 * math.sqrt(x / math.pi) * math.exp(-x)

def dpsi(x):
    return 2 * math.sqrt(x / math.pi) * math.exp(-x)

def stopping(e_kev, t_kev):
    """keV per cm for a proton of energy e_kev in the plasma at temperature t_kev."""
    v2 = 2 * e_kev * KEV / M_P
    total = 0.0
    for n, z, m in ((5 * N_B, 1, M_E), (N_B, 5, M_B)):
        x = m * v2 / (2 * t_kev * KEV)
        total += 4 * math.pi * n * z ** 2 * E_CGS ** 4 * LNL / (m * v2) * (psi(x) - m / M_P * x * dpsi(x))
    return total / KEV

def sigma(e_kev):
    e_cm = e_kev * 11 / 12
    mu = 11 / 12 * AMU_KEV
    eta = 5 * ALPHA * math.sqrt(mu / (2 * e_cm))
    return 197e3 / e_cm * math.exp(-2 * math.pi * eta) * 1e-24

def gain(t_kev, e0=675.0, n=4000):
    e_end = max(1.5 * t_kev, 1.0)
    y, de = 0.0, (e0 - e_end) / n
    for i in range(n):
        e = e_end + (i + 0.5) * de
        s = stopping(e, t_kev)
        if s <= 0:
            return float("inf")
        y += N_B * sigma(e) / s * de
    return y * Q / e0

if __name__ == "__main__":
    print(f"electron share of drag at 675 keV:")
    for t in (0.01, 0.1, 0.3, 1, 3, 10, 30, 100):
        v2 = 2 * 675 * KEV / M_P
        xe = M_E * v2 / (2 * t * KEV)
        g = gain(t)
        print(f"  T {t:6.2f} keV: x_e {xe:8.3f}, stopping {stopping(675, t):.2e} keV/cm, beam gain {g:.2e}")
    print(f"grid check at 10 keV: {abs(gain(10, n=2000)-gain(10))/gain(10):.1e}")
    for t in (1, 10, 100):
        heat = 1.5 * 6 * N_B * t * KEV * 1e-7          # J per cm^3 (electrons + ions)
        print(f"  heat to bring 1 cm^3 of solid-density boron plasma to {t} keV: {heat:.1e} J")
