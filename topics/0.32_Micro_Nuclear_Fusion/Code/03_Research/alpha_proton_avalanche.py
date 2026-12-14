"""Can alphas kick protons hard enough to start a p-B11 chain (avalanche)? (topic 0.32, 2026-12-14).

Physics in words: each p-B11 fusion makes three alphas of about 2.9 MeV. While an alpha slows in the plasma it
sometimes hits a proton almost head-on and throws it forward at hundreds of keV, near the 600 keV region where
p-B11 fuses best. That fast proton may fuse before it slows down, making three new alphas. If one fusion leads on
average to more than one new fusion (multiplication k > 1), the burn feeds itself without a hot thermal plasma:
the "avalanche" idea (Eliezer, Hora et al. 2016 [recall]). Most of each alpha's energy, though, goes to electrons
and to many soft collisions, and a fast proton also loses most of its energy to drag before it fuses.

Method (all collision rates and all drags scale with density, so k does not depend on density except through lnL):
  1. Drag on a fast ion (charge z, mass m) in a plasma of electrons, protons and boron at temperature T:
     Sivukhin / NRL form as in hot_target_beam_gain.py, lnL = 10 [AI choice].
  2. Coulomb (Rutherford) knock-on of protons by an alpha of speed v: dsigma/dT_r = 2 pi z^2 e^4 / (m_p v^2 T_r^2),
     recoil T_r up to 0.64 E_alpha (head-on, masses 4 and 1).
  3. Fusion probability of a knocked proton of energy E0 slowing to 1.5 T: P(E0) = int n_B sigma / (dE/dx) dE, with
     sigma (a) Gamow form, S = 197 MeV b, no resonances, capped at 1.2 b (constant S overshoots above about
     700 keV, reaching about 3 b at 1.8 MeV [AI check]), and (b) 1.2 b at all energies (upper bound, about the
     675 keV resonance peak [recall]).
  4. k = 3 x (fusions caused by the knocked protons of one alpha). Alpha start energy 2.9 MeV [AI choice: the mean
     of 8.68 MeV over three alphas].
Not included: nuclear (non-Rutherford) alpha-proton elastic scattering, which the avalanche papers rely on and
which is larger than Rutherford at MeV energies [recall]. The script therefore also reports how many times the
Rutherford knock-on rate the true rate would have to be for k = 1, and a bound that holds for any scattering
law: the knocked protons cannot carry more energy than the alpha had, so
  k <= 3 E_alpha max_E [P(E) / E] = (3 E_alpha / Q) max_E G_beam(E) ~ max_E G_beam(E),
where G_beam(E) = P(E) Q / E is the beam gain of hot_target_beam_gain.py (3 x 2.9 MeV = Q = 8.68 MeV). Alpha + B11 reactions (they make neutrons) are
left out. Nearest field work: Belloni et al. 2018 Phys. Plasmas, Putvinski 2019 [recall]. Not UET-distinct.
Note: Doc/NOTE_ALPHA_PROTON_AVALANCHE_2026-12-14.md.
"""
import math
E_CGS, KEV = 4.80320471e-10, 1.602176634e-9
M_E, M_P = 9.1093837e-28, 1.67262192e-24
AMU = 1.66053907e-24
M_B, M_A = 11.009 * AMU, 4.0026 * AMU
ALPHA_FS, AMU_KEV = 1 / 137.036, 931494.10
LNL = 10.0
N_B = 1.0e22            # cm^-3; cancels from k (see docstring)

def psi(x):
    return math.erf(math.sqrt(x)) - 2 * math.sqrt(x / math.pi) * math.exp(-x)

def dpsi(x):
    return 2 * math.sqrt(x / math.pi) * math.exp(-x)

def species(x_pb):
    n_p = x_pb * N_B
    return [(n_p + 5 * N_B, 1, M_E), (n_p, 1, M_P), (N_B, 5, M_B)]

def drag(e_kev, z, m, t_kev, x_pb):
    """keV per cm lost by an ion (charge z, mass m, energy e_kev) in the plasma at t_kev."""
    v2 = 2 * e_kev * KEV / m
    tot = 0.0
    for n, zs, ms in species(x_pb):
        xs = ms * v2 / (2 * t_kev * KEV)
        tot += 4 * math.pi * n * zs ** 2 * z ** 2 * E_CGS ** 4 * LNL / (ms * v2) * (psi(xs) - ms / m * xs * dpsi(xs))
    return tot / KEV

def sigma_gamow(e_kev):
    e_cm = e_kev * 11 / 12
    eta = 5 * ALPHA_FS * math.sqrt(11 / 12 * AMU_KEV / (2 * e_cm))
    return min(197e3 / e_cm * math.exp(-2 * math.pi * eta), 1.2) * 1e-24

def sigma_flat(e_kev):
    return 1.2e-24

def p_fuse_table(t_kev, x_pb, sigma, e_top=2000.0, n=2000):
    """Cumulative P(E0) on a uniform grid from 1.5 T to e_top (midpoint rule); returns (e_end, step, values)."""
    e_end = max(1.5 * t_kev, 1.0)
    de = (e_top - e_end) / n
    vals, acc = [0.0], 0.0
    for i in range(n):
        e = e_end + (i + 0.5) * de
        acc += N_B * sigma(e) / drag(e, 1, M_P, t_kev, x_pb) * de
        vals.append(acc)
    return e_end, de, vals

def p_interp(tab, e0):
    e_end, de, vals = tab
    if e0 <= e_end:
        return 0.0
    u = (e0 - e_end) / de
    i = min(int(u), len(vals) - 2)
    return vals[i] + (u - i) * (vals[i + 1] - vals[i])

def multiplication(t_kev, x_pb, sigma, e_alpha=2900.0, t_min=50.0, n_a=200, n_r=60, tab=None):
    """k = 3 x fusions from Rutherford knock-on protons of one alpha slowing from e_alpha; also returns the
    number of knocked protons above t_min (numerical) and the same number from the closed form 1/t_min - 1/t_max."""
    tab = tab or p_fuse_table(t_kev, x_pb, sigma)
    n_p = x_pb * N_B
    e_end = max(1.5 * t_kev, t_min / 0.64)
    de = (e_alpha - e_end) / n_a
    fus = knock = knock_cf = 0.0
    for i in range(n_a):
        ea = e_end + (i + 0.5) * de
        dx = de / drag(ea, 2, M_A, t_kev, x_pb)
        v2 = 2 * ea * KEV / M_A
        pref = n_p * 2 * math.pi * 4 * E_CGS ** 4 / (M_P * v2)
        t_max = 0.64 * ea
        knock_cf += pref * (1 / (t_min * KEV) - 1 / (t_max * KEV)) * dx
        lo, hi = math.log(t_min), math.log(t_max)
        dl = (hi - lo) / n_r
        for j in range(n_r):
            tr = math.exp(lo + (j + 0.5) * dl)
            w = pref / (tr * KEV) * dl * dx
            knock += w
            fus += w * p_interp(tab, tr)
    return 3 * fus, knock, knock_cf

if __name__ == "__main__":
    kg, kn, kcf = multiplication(10, 1.0, sigma_gamow)
    print(f"knocked protons above 50 keV per alpha (T 10, x 1): log-grid {kn:.4e}, closed form {kcf:.4e}")
    print("fusion probability of one proton slowing from E0 (T 10 keV, x 1): Gamow | 1.2 b")
    tg, tf = p_fuse_table(10, 1.0, sigma_gamow), p_fuse_table(10, 1.0, sigma_flat)
    for e0 in (300, 675, 1000, 1850):
        print(f"   E0 {e0:5d} keV: {p_interp(tg, e0):.2e} | {p_interp(tf, e0):.2e}")
    print("\n T (keV) | p:B | knocked >50 keV per alpha | k Gamow | k 1.2 b | factor on Rutherford needed for k=1 (1.2 b)")
    for t in (1.0, 10.0, 100.0):
        for x in (0.2, 1.0, 5.0):
            kg, kn, _ = multiplication(t, x, sigma_gamow)
            kf, _, _ = multiplication(t, x, sigma_flat)
            print(f"   {t:5.0f} | {x:4.1f} | {kn:9.2e} | {kg:9.2e} | {kf:9.2e} | {1/kf:9.2e}")
    print("\nany-scattering energy bound k_max = 3 E_alpha max P(E)/E, E up to the head-on limit 0.64 x 2900 keV:")
    print("   T (keV) | p:B | k_max Gamow (at E keV) | k_max 1.2 b (at E keV)")
    for t in (1.0, 10.0, 100.0, 300.0):
        for x in (0.2, 1.0, 5.0):
            out = []
            for sg in (sigma_gamow, sigma_flat):
                tab = p_fuse_table(t, x, sg)
                out.append(max((p_interp(tab, e) / e, e) for e in range(int(1.5 * t) + 10, 1857, 5)))
            print(f"   {t:5.0f} | {x:4.1f} | {3*2900*out[0][0]:.3f} ({out[0][1]}) | {3*2900*out[1][0]:.3f} ({out[1][1]})")
    k1 = multiplication(10, 1.0, sigma_gamow, n_a=100, n_r=30)[0]
    k2 = multiplication(10, 1.0, sigma_gamow, n_a=200, n_r=60)[0]
    print(f"grid check (T 10, x 1, Gamow): {abs(k2-k1)/k2:.1e}")
