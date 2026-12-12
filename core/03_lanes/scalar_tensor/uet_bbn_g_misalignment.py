"""Wave BG1 (core): the BBN shift of G for dark-matter psi, with psi_i computed from the dark-matter amount.

Question: if psi is the dark matter (route A of core/NOTE_WHAT_DARK_MATTER_CAN_BE_2026-12-12.md), how far does
F = 1 + xi_c psi^2 move G at BBN, and what does the BBN bound then allow for xi_c as a function of m_psi? The
note's addendum used the recalled misalignment value psi_i ~ 1e17 GeV (m / 1e-22 eV)^(-1/4) (Hui et al. 2017) and
left factors of order one unchecked; this wave computes psi_i.

Field: misalignment production of ultralight scalar dark matter (Hui, Ostriker, Tremaine & Witten 2017 [recall]);
BBN bound G_BBN / G_0 = 0.99 +0.06 -0.05 at 2 sigma (Alvey et al. 2020, 1910.10730), as used in QH3; the field's
quadratic-coupling BBN analysis (Sibiryakov et al. 2006.04820) bounds the same xi part. Not UET-distinct.

[AI derivation; core/05_tests/physics/test_uet_bbn_g_misalignment.py]
1. Radiation era: R = kappa (rho - 3p) is set by the small matter trace only, so psi stays frozen at psi_i while
   H >> m (QH3 step 1). Cosmological gravity is G / F, so G_BBN / G_0 = F_0 / F(psi_i) = 1 / (1 + xi_c psi_i^2)
   (psi_0 oscillates with amplitude << psi_i, F_0 -> 1).
2. psi_i from the dark-matter amount: psi_NN = -(3 + H_N / H) psi_N - (m / H)^2 psi in a radiation + matter
   background (AI approximations: xi_c R psi is dropped in this equation, valid for |xi_c| psi^2 << 1 since
   R << m^2 after onset; g_* constant, valid for onset after e+e- annihilation, m <~ 1e-17 eV). Integrate from
   m / H = 1e-3 (frozen) to m / H = 3000, then carry the number density rho / m as a^-3 to today and set
   Omega_psi = Omega_c. The equation is linear, so psi_i = sqrt(Omega_c / Omega_psi(psi_i = 1)).
   Independent route: in pure radiation the exact Bessel solution gives Omega per psi_i^2 in closed form.
3. BBN: 0.94 <= 1 / (1 + s) <= 1.05 gives -0.0476 <= s = xi_c psi_i^2 <= 0.0638.
Units: psi in reduced Planck mass M, H and m in H_0.
Result: psi_i = 1.35e17 GeV (0.055 M) at m = 1e-22 eV, 35% above the recalled 1e17 GeV; scaling m^(-1/4) in the
radiation era. BBN then allows -15.5 <= xi_c <= 20.8 at 1e-22 eV, -155..208 at 1e-20, -1.6..2.1 at 1e-24 eV
(below the Lyman-alpha floor of about 1e-21 eV for all of the dark matter [recall], so that mass is outside the
field's allowed range anyway). The order of 2006.04820's |xi_c| ~ 12 at 1e-22 eV is reproduced.
"""

from __future__ import annotations

import math

import numpy as np
from scipy.integrate import solve_ivp

H0_EV = 2.13312e-33 * 0.674  # [recall] H_0 = 100 h km/s/Mpc = 2.133e-33 h eV, h = 0.674 (Planck 2018)
OMEGA_R = 9.15e-5  # [recall] photons + three massless neutrinos for h = 0.674
OMEGA_M = 0.315  # [recall] Planck 2018
OMEGA_C = 0.264  # [recall] Planck 2018 (Omega_c h^2 = 0.120)
M_REDUCED_GEV = 2.435e18
G_RATIO_LO, G_RATIO_HI = 0.94, 1.05  # Alvey et al. 2020, 2 sigma


def h_of_n(n, omega_r=OMEGA_R, omega_m=OMEGA_M):
    return math.sqrt(omega_r * math.exp(-4 * n) + omega_m * math.exp(-3 * n))


def hn_over_h(n, omega_r=OMEGA_R, omega_m=OMEGA_M):
    r, m = omega_r * math.exp(-4 * n), omega_m * math.exp(-3 * n)
    return -(4 * r + 3 * m) / (2 * (r + m))


def n_at_mu_over_h(mu, target, omega_r=OMEGA_R, omega_m=OMEGA_M):
    """N where mu / H = target (H falls monotonically), by bisection on ln a."""
    lo, hi = -60.0, 0.0
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        if mu / h_of_n(mid, omega_r, omega_m) < target:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def evolve(mu, start=1e-3, stop=3000.0, omega_r=OMEGA_R, omega_m=OMEGA_M, rtol=1e-11):
    """psi(N) with psi_i = 1 frozen at mu / H = start, until mu / H = stop. Returns (sol, n0, n1)."""
    n0 = n_at_mu_over_h(mu, start, omega_r, omega_m)
    n1 = n_at_mu_over_h(mu, stop, omega_r, omega_m)

    def rhs(n, y):
        hh = h_of_n(n, omega_r, omega_m)
        return [y[1], -(3.0 + hn_over_h(n, omega_r, omega_m)) * y[1] - (mu / hh) ** 2 * y[0]]

    sol = solve_ivp(rhs, (n0, n1), [1.0, 0.0], method="DOP853", rtol=rtol, atol=1e-14, dense_output=True)
    return sol, n0, n1


def omega_today_per_unit_psi2(mu, start=1e-3, stop=3000.0, omega_r=OMEGA_R, omega_m=OMEGA_M):
    sol, n0, n1 = evolve(mu, start, stop, omega_r, omega_m)
    psi, psin = sol.y[:, -1]
    hh = h_of_n(n1, omega_r, omega_m)
    rho = 0.5 * (hh * hh * psin * psin + mu * mu * psi * psi)  # units H_0^2 M^2
    return rho * math.exp(3 * n1) / 3.0


def omega_today_radiation_closed_form(mu, omega_r=OMEGA_R):
    """Pure radiation, from the Bessel solution psi = Gamma(5/4) (2/x)^(1/4) J_(1/4)(x), x = m t: at late times
    rho a^3 = (4/pi) Gamma(5/4)^2 mu^(1/2) Omega_r^(3/4), so Omega today per unit psi_i^2 is that over 3."""
    return 4.0 / math.pi * math.gamma(1.25) ** 2 * math.sqrt(mu) * omega_r ** 0.75 / 3.0


def psi_i(m_ev, start=1e-3, stop=3000.0):
    """Initial displacement (units of M) that makes psi all of the dark matter."""
    return math.sqrt(OMEGA_C / omega_today_per_unit_psi2(m_ev / H0_EV, start, stop))


def xi_c_bbn_window(m_ev):
    """(xi_c_min, xi_c_max) allowed by G_BBN / G_0 = 1 / (1 + xi_c psi_i^2) within the 2-sigma band."""
    p2 = psi_i(m_ev) ** 2
    return (1.0 / G_RATIO_HI - 1.0) / p2, (1.0 / G_RATIO_LO - 1.0) / p2


def summary() -> dict:
    rows = []
    for m in (1e-24, 1e-22, 1e-20, 1e-18):
        p = psi_i(m)
        lo, hi = xi_c_bbn_window(m)
        rows.append({"m_eV": m, "psi_i_M": p, "psi_i_GeV": p * M_REDUCED_GEV, "xi_c_min": lo, "xi_c_max": hi})
    return {"rows": rows}


if __name__ == "__main__":
    import json

    print(json.dumps(summary(), indent=2))
