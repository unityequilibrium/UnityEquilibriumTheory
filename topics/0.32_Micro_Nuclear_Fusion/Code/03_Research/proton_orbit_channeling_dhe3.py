"""Can a small D-He3 device hold its 14.7 MeV protons and channel their energy? (topic 0.32, 2026-12-14).

The channeling field map (Doc/LITERATURE_MAP_ALPHA_CHANNELING_2026-12-14.md) found no study for the D-He3 proton.
Earlier waves set the floor radius at 3 proton gyroradii [AI choice] and assumed every product heats the plasma.

Physics in words:
  - Frequencies: a 14.7 MeV proton gyrates at e B / m_p, twice the deuteron rate; the alpha gyrates at the deuteron
    rate (same charge-to-mass ratio). A wave resonant with the product can therefore sit on a deuteron harmonic,
    where deuterons absorb it [AI reading, to be checked against the field].
  - Wavelength: the wave takes energy dE while shifting the product's guiding centre by
    dx = k_y dE / (omega q B) (energy and canonical momentum change together; Fisch and Rax 1992 [recall]).
    Moving the product from the centre to the edge while taking all its energy sets k_y.
  - Ion Bernstein waves are absorbed by thermal ions when k_perp rho_i is near 1, so their wavelength is a few
    thermal ion gyroradii; it must fit many times across the plasma.
  - Time: the product slows on electrons in tau_s (NRL / Spitzer, tau_s = 6.27e8 A T_e^1.5 / (Z^2 n_e lnL) s in cgs, eV
    [recall]); the wave must work faster than that. It gyrates many times meanwhile.
  - Orbit loss: a product born within a gyro-diameter of the wall can hit it on its first orbit and heat nothing.
    With a radius of only 3 gyroradii this may lose most protons.
Method [AI choices]: infinite cylinder (no losses along the field), birth profile proportional to (1 - x^2)^2 (fusion
rate following n^2 with a parabolic density), isotropic birth pitch, uniform gyrophase; a product counts as captured
if its first gyro-orbit stays inside the radius. The equilibrium field is taken as the vacuum field (at beta 0.5 the
field inside is lower and orbits larger, so capture here is optimistic). Captured share of charged energy weights
alpha (3.6 MeV) and proton (14.7 MeV) by energy; the two-temperature balance (dhe3_two_temperature.py) is then run
with that share of P_charged at larger radii. Not UET-distinct.
Note: Doc/NOTE_PROTON_ORBIT_CHANNELING_2026-12-14.md.
"""
import functools
import math
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dhe3_lawson_size as ls
import dhe3_two_temperature as tt

E = 1.602176634e-19
M_P = 1.67262192e-27
M_A = 6.6446573e-27
M_D = 2.014 * 1.66053907e-27
M_HE3 = 3.016 * 1.66053907e-27
PRODUCTS = {"proton": (14.7e3, M_P, 1), "alpha": (3.6e3, M_A, 2)}

def f_cyc(m, z, b):
    return z * E * b / (2 * math.pi * m)

def rho(e_kev, m, z, b):
    return math.sqrt(2 * m * e_kev * 1e3 * E) / (z * E * b)

def lambda_y(e_kev, m, z, b, dist, harmonic=1):
    """Azimuthal wavelength that removes all energy over a guiding-centre shift `dist`."""
    omega = harmonic * 2 * math.pi * f_cyc(m, z, b)
    k = omega * z * E * b * dist / (e_kev * 1e3 * E)
    return 2 * math.pi / k

def tau_slow(a_b, z_b, t_e_kev, n_e):
    return 6.27e8 * a_b * (t_e_kev * 1e3) ** 1.5 / (z_b ** 2 * n_e * 1e-6 * 20.0)

@functools.lru_cache(maxsize=None)
def capture(a_over_rho, nx=150, nmu=24, nphi=32, worst=False):
    """Birth-weighted share of products whose first gyro-orbit stays inside radius a (in units of the gyroradius)."""
    num = den = 0.0
    for i in range(nx):
        x = (i + 0.5) / nx                       # birth radius / a
        w = (1 - x * x) ** 2 * x
        den += w
        if worst:
            num += w if x + 2 / a_over_rho <= 1 else 0.0
            continue
        ok = 0.0
        for j in range(nmu):
            mu = (j + 0.5) / nmu                 # |cos pitch|, isotropic
            r_perp = math.sqrt(1 - mu * mu) / a_over_rho
            for k in range(nphi):
                ph = 2 * math.pi * (k + 0.5) / nphi
                cx, cy = x + r_perp * math.cos(ph), r_perp * math.sin(ph)
                if math.hypot(cx, cy) + r_perp <= 1:
                    ok += 1
        num += w * ok / (nmu * nphi)
    return num / den

def energy_capture(a, b):
    tot = sum(e for e, m, z in PRODUCTS.values())
    return sum(e * capture(a / rho(e, m, z, b)) for e, m, z in PRODUCTS.values()) / tot

if __name__ == "__main__":
    b_w = 1 - 2 / 3
    print(f"check: worst-case capture at a = 3 rho equals 1 - (1 - b^2)^3 with b = 1/3: "
          f"{capture(3.0, nx=4000, worst=True):.4f} vs {1 - (1 - b_w ** 2) ** 3:.4f}")
    print(f"check: capture -> 1 for a large radius: {capture(400.0):.4f}")
    print(f"check: 3.6 MeV alpha gyroradius at 10 T {rho(3.6e3, M_A, 2, 10.0):.4f} m (earlier wave 0.0273)")

    for b in (10.0, 20.0):
        print(f"\nB = {b:.0f} T: cyclotron frequencies (MHz): proton {f_cyc(M_P, 1, b)/1e6:.0f}, alpha {f_cyc(M_A, 2, b)/1e6:.0f},"
              f" D {f_cyc(M_D, 1, b)/1e6:.0f}, He3 {f_cyc(M_HE3, 2, b)/1e6:.0f};"
              f" proton/D = {f_cyc(M_P, 1, b)/f_cyc(M_D, 1, b):.3f}, alpha/D = {f_cyc(M_A, 2, b)/f_cyc(M_D, 1, b):.3f}")
        a3 = 3 * ls.rho_product(b)
        rp = rho(14.7e3, M_P, 1, b)
        t_i, eta = 90, 0.5
        s = tt.solve(t_i, b, 0.5, 0.9, a3, eta=eta)
        n_i = tt.powers(t_i, s[0], b, 0.5, 0.9, a3, eta=eta)[0]
        rho_i = math.sqrt(M_D * t_i * 1e3 * E) / (E * b)
        print(f"  floor radius {a3:.3f} m; proton gyroradius {rp:.4f} m; thermal D gyroradius at {t_i} keV {rho_i*1e3:.1f} mm"
              f" -> IBW wavelength ~2 pi rho_i = {2*math.pi*rho_i*100:.1f} cm, {a3/(2*math.pi*rho_i):.0f} across the radius;"
              f" k_perp rho_p at that k = {rp/rho_i:.0f}")
        for name, (e0, m, z) in PRODUCTS.items():
            dist = a3 - rho(e0, m, z, b)
            ts = tau_slow(m / 1.66053907e-27, z, s[0], 1.5 * n_i)
            print(f"  {name}: lambda_y to remove all energy over {dist*100:.1f} cm = {lambda_y(e0, m, z, b, dist)*100:.1f} cm"
                  f" (azimuthal mode ~{2*math.pi*a3/lambda_y(e0, m, z, b, dist):.0f});"
                  f" slowing time {ts:.2f} s = {ts*f_cyc(m, z, b):.1e} gyrations")
        print("  first-orbit capture vs radius (vacuum field, cylinder): a/rho_p | proton | alpha | energy share captured")
        for k in (3, 4, 6, 8, 12):
            a = k * rp
            print(f"     {k:3d} ({a:.3f} m) | {capture(k):.2f} | {capture(a / rho(3.6e3, M_A, 2, b)):.2f} | {energy_capture(a, b):.2f}")

    print("\nfloor device with first-orbit loss, B 10 T, beta 0.5, R 0.9 (lost products heat nothing):")
    print(" a/rho_p | radius (m) | energy captured | eta | best T_i | n_i tau_E (captured-heating) | chi allowed | plasma energy in a cylinder of length 2a (MJ) [AI choice]")
    b = 10.0
    rp = rho(14.7e3, M_P, 1, b)
    for k in (3, 6, 8, 12):
        a = k * rp
        cap = energy_capture(a, b)
        for eta in (0.0, 0.5):
            best = None
            for t_i in range(50, 101, 10):
                s = tt.solve(t_i, b, 0.5, 0.9, a, eta=eta, capture=cap)
                if s and (best is None or s[1] < best[2]):
                    best = (t_i, s[0], s[1])
            if best is None:
                print(f"   {k:3d} | {a:.3f} | {cap:.2f} | {eta} | no ignition")
                continue
            n_i = tt.powers(best[0], best[1], b, 0.5, 0.9, a, eta=eta, capture=cap)[0]
            w = 1.5 * (n_i * best[0] + 1.5 * n_i * best[1]) * tt.KEV_J * math.pi * a * a * 2 * a / 1e6
            print(f"   {k:3d} | {a:.3f} | {cap:.2f} | {eta} | {best[0]} | {best[2]:.2e} | {a*a*n_i/best[2]:.4f} | {w:.2f}")
