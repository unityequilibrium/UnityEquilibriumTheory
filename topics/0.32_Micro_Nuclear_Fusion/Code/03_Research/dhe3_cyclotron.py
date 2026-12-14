"""Does cyclotron radiation stop a small igniting D-He3 plasma? (topic 0.32, 2026-12-14).

dhe3_lawson_size.py found a floor device of radius 8-17 cm at 10-20 T, beta 0.5, 70 keV, but left out cyclotron
(synchrotron) radiation. This wave adds it.

Physics in words: hot electrons gyrate around the field lines and radiate at the cyclotron frequency and its
harmonics. Low harmonics are re-absorbed inside the plasma (it is optically thick there); the high harmonics escape.
A wall that reflects microwaves sends part of the escaping radiation back for another chance of absorption, so the
net loss falls as the square root of (1 - R). The loss grows fast with electron temperature (more harmonics escape)
and with field. A thin plasma is more transparent, so the loss per volume rises as the plasma gets smaller
(about a^-1/2). Fusion heating grows as n^2 while cyclotron loss grows only as n^1/2, so a dense plasma, which means
high beta at a given field, beats it. Expected: at 70 keV and 10-20 T the loss is comparable to the fusion heating
unless beta is high and the wall reflects well [guess before the numbers].

Source of the formula (field's established model): Cai, Xie et al. 2022, arXiv:2201.12818, eq. (30), citing
Kukushkin & Minashin 2009, a generalisation of Trubnikov (1979) for a uniform slab with wall reflection:
    P_cycl = 4.14e-7 n^0.5 T^2.5 B^2.5 (1 - R)^0.5 a^-0.5 (1 + 2.5 T / 511) V
Units are not printed next to the equation in the passage read. Taken as MW, n in 1e20 m^-3, T in keV, B in tesla,
a and V in m and m^3 [AI inference]; check: ITER-like numbers give a few MW, the size the field reports [recall].
Opacity parameter (Mlodik et al. 2023, arXiv:2212.14455): Lambda = 602 n_e/1e20 m^-3 * L/1 m / (B/10 T); the
formula is for Lambda >> 1 (most low harmonics absorbed). Albajar 2001 writes p_a0 = 6.04e3 a n_e0 / B [recall],
the same number.

Method: one temperature (T_e = T_i), He3 fraction 0.5, heating = charged fusion power minus bremsstrahlung from
dhe3_lawson_size.ntau's inputs, all per m^3 at the density set by beta. Ignition when heating > cyclotron loss;
then n_i tau_E = W n_i / (heating - cyclotron). Radius a enters only the cyclotron term. Grid of B, beta, R, a and
T [AI choices]. The formula was fitted for tokamaks at T_e up to about 30-40 keV and Lambda of hundreds;
50-100 keV and centimetre plasmas are an extrapolation. Not included: T_e < T_i (lowers both brems and cyclotron),
non-Maxwellian tails (Mlodik: cutting the tail lowers the loss strongly). Not UET-distinct.
Note: Doc/NOTE_DHE3_CYCLOTRON_2026-12-14.md.
"""
import math
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dhe3_lawson_size as ls
import dhe3_vs_pb11_margin as dh

KEV_J = ls.KEV_J
MU0 = ls.MU0
F = ls.F

def heating_per_m3(t, n_i):
    """Charged fusion power minus bremsstrahlung, W/m^3, at ion density n_i."""
    n = 1e20
    ions = [(1, (1 - F) * n), (2, F * n)]
    p_x = dh.brems(t, ions)
    ratio, n_share = dh.dhe3(t, F, n_ion=n)
    p_ch = ratio * p_x * (1 - n_share)
    return (p_ch - p_x) * (n_i / n) ** 2

def cyclotron_per_m3(t, n_e, b, r, a):
    """Cai et al. 2022 eq. (30) per unit volume, W/m^3 (units: AI inference, see docstring)."""
    mw = 4.14e-7 * (n_e / 1e20) ** 0.5 * t ** 2.5 * b ** 2.5 * (1 - r) ** 0.5 * a ** -0.5 * (1 + 2.5 * t / 511)
    return mw * 1e6

def opacity(n_e, a, b):
    return 602 * (n_e / 1e20) * a / (b / 10)

def n_from_beta(t, b, beta):
    return beta * b * b / (2 * MU0) / (2.5 * t * KEV_J)

def case(t, b, beta, r, a):
    n_i = n_from_beta(t, b, beta)
    n_e = (1 + F) * n_i
    h = heating_per_m3(t, n_i)
    c = cyclotron_per_m3(t, n_e, b, r, a)
    w = 1.5 * 2.5 * n_i * t * KEV_J
    ntau = w * n_i / (h - c) if h > c else float("inf")
    return n_i, h, c, ntau, opacity(n_e, a, b)

def r_needed(t, b, beta, a):
    """Smallest wall reflectivity for which heating exceeds cyclotron loss."""
    n_i = n_from_beta(t, b, beta)
    h = heating_per_m3(t, n_i)
    c0 = cyclotron_per_m3(t, (1 + F) * n_i, b, 0.0, a)
    return max(0.0, 1 - (h / c0) ** 2)

if __name__ == "__main__":
    # check 1: unit reading against an ITER-like plasma (n 1e20, T 10 keV, B 5.3 T, R 0.6, a_eff 2.65 m, V 830 m^3)
    p_iter = cyclotron_per_m3(10, 1e20, 5.3, 0.6, 2.65) * 830 / 1e6
    print(f"check ITER-like cyclotron loss = {p_iter:.1f} MW (field: a few MW [recall])")
    # check 2: opacity at n_e 1e20, L 1 m, B 10 T = 602 (Mlodik) ; Albajar p_a0 = 6.04e3*1*1/10 = 604 [recall]
    print(f"check opacity = {opacity(1e20, 1.0, 10.0):.0f} (Albajar form gives 604)")
    # check 3: zero cyclotron limit reproduces dhe3_lawson_size.ntau through the same general path (R -> 1)
    t = 70
    n_i = n_from_beta(t, 10.0, 0.5)
    print(f"check R->1 limit n_i tau_E = {case(t, 10.0, 0.5, 1 - 1e-30, 0.17)[3]:.4e} vs earlier {ls.ntau(t):.4e}")

    print(f"\nT = {t} keV: B | beta | radius a (m) | Lambda | cyclotron/heating at R=0, 0.9, 0.99 | R needed | n_i tau_E at R=0.9")
    for b in (5.0, 10.0, 20.0):
        for beta in (0.1, 0.5):
            for a in (3 * ls.rho_product(b), 1.0):
                ratios = [case(t, b, beta, r, a)[2] / case(t, b, beta, r, a)[1] for r in (0.0, 0.9, 0.99)]
                lam = case(t, b, beta, 0.0, a)[4]
                nt = case(t, b, beta, 0.9, a)[3]
                print(f"  {b:4.0f} | {beta:.1f} | {a:6.3f} | {lam:7.0f} | {ratios[0]:7.2f} {ratios[1]:7.2f} {ratios[2]:7.3f}"
                      f" | {r_needed(t, b, beta, a):.3f} | {nt:.2e}")

    print("\nfloor device (a = 3 rho_p), beta 0.5, R = 0.9: best temperature")
    for b in (10.0, 20.0):
        a = 3 * ls.rho_product(b)
        best = None
        for tt in range(30, 121, 5):
            nt = case(tt, b, 0.5, 0.9, a)[3]
            print(f"   B {b:3.0f} T  T {tt:3d} keV: cyclotron/heating {case(tt, b, 0.5, 0.9, a)[2]/case(tt, b, 0.5, 0.9, a)[1]:6.2f},"
                  f" n_i tau_E {nt:.2e}") if tt in (30, 40, 50, 60, 70, 100) else None
            if best is None or nt < best[1]:
                best = (tt, nt)
        print(f"   -> B {b:.0f} T best T = {best[0]} keV, n_i tau_E = {best[1]:.2e} m^-3 s")
