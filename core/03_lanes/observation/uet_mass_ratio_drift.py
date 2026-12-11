"""Wave MR1 (topic 0.26 / 0.20): do the Standard Model masses scale together in the parent action?

Question (author, chat 2026-12-09, "Masses scale together"): the author books behaviour where gravity is fixed (Einstein
frame), where every mass scales as F^(-1/2). If all masses move together, mass ratios such as mu = m_p / m_e stay
fixed and nothing can be measured; if psi touches species differently, mu drifts, which atomic clocks and quasar
spectra measure. Which holds, and how large is the drift?

Physics (plain): gravity's coupling F(psi) multiplies the whole matter action in the Einstein frame, so it scales every
mass by the same factor: ratios are untouched (that is the weak equivalence principle of a metric theory). The only
term that tells species apart is the portal (1/2) g_c psi |chi|^2 with chi = nucleon (the nucleon-number lane of
T016 and J1, AI lane): it shifts nucleon masses, m_N^2 = m^2 - g_c psi, and not the electron's.

[AI derivation; core/05_tests/physics/test_mass_ratio_drift.py]
1. Einstein frame: m_i,E = F^(-1/2) m_i for every species, so m_i,E / m_j,E = m_i / m_j identically.
2. Portal: mu(psi) = mu_0 sqrt(1 - c psi) / sqrt(1 - c psi_0), c = g_c M_Pl / m_N^2 (J1's c = 3.2e-6 at the T016
   bound), so Delta ln mu(z) = (1/2) ln[(1 - c psi(z)) / (1 - c psi(0))] ~ (c/2)(psi(0) - psi(z)) and today
   d ln mu / dt = -(c/2) H0 (d psi/dN) / (1 - c psi).
3. Forecast sizes (psi history from the 200 CF1/T040-grid runs allowed today; g_c at the T016 bound, c = 3.21e-6):
   |Delta mu / mu| at z = 0.89 from 1.3e-9 to 1.2e-6 (median 2.2e-7; T040 best point 3.3e-7), and today
   |dmu/dt / mu| from 6e-20 to 1.5e-16 per yr (median 2.3e-17; best point 4.8e-17). 137 of 200 runs exceed the
   methanol scale and 69 of 200 the clock scale below. With g_c smaller the drift falls in proportion.
   Recalled bounds for scale only, not a confrontation [recall]: atomic clocks |dmu/dt / mu| ~ 4e-17 per yr
   (Yb+ / Cs, Lange et al. 2021, 1 sigma); methanol at z = 0.89, |Delta mu / mu| ~ 1e-7 (Kanekar et al. 2015).

What this does NOT fix: whether the dark-energy psi and the portal psi are one field (AI lane, as in J1); loop-level
couplings of psi to other species. Nearest known theory: varying-mass / coupled-quintessence constraints from mu
(e.g. Uzan's review of varying constants) [recall]. Not UET-distinct as a mechanism; the size is set by g_c.
"""

from __future__ import annotations

import importlib
import math

import numpy as np

frw = importlib.import_module("core.03_lanes.scalar_tensor.uet_frw_background")
cf = importlib.import_module("core.03_lanes.observation.uet_psi_future_ceiling")
pc = importlib.import_module("core.03_lanes.scalar_tensor.uet_portal_cosmology")

H0_PER_YR = 67.7 / 977.79e9 * 1.0  # km/s/Mpc -> 1/yr (1 km/s/Mpc = 1/977.79 Gyr^-1)
Z_METHANOL = 0.89
CLOCK_BOUND_PER_YR = 3.6e-17   # recalled scale, 1 sigma
METHANOL_BOUND = 1.0e-7        # recalled scale


def einstein_masses(masses, F):
    return np.asarray(masses) / np.sqrt(F)


def dln_mu(psi_z, psi_0, c=None):
    c = pc.c_portal() if c is None else c
    return 0.5 * math.log((1.0 - c * psi_z) / (1.0 - c * psi_0))


def drift_today(dpsi_dN, psi_0, c=None, h0_per_yr=H0_PER_YR):
    c = pc.c_portal() if c is None else c
    return -0.5 * c * dpsi_dN / (1.0 - c * psi_0) * h0_per_yr


def history_point(bg, psi_i, z=Z_METHANOL, steps_past=1200):
    """psi at z and today, and dpsi/dN today, from one run."""
    N, psi, pi = cf.run(bg, psi_i, steps_past=steps_past, n_end=0.0)
    rho = np.exp(-3.0 * N)
    H = frw.hubble(bg, psi, pi, rho)
    psi_z = float(np.interp(-math.log1p(z), N, psi))
    return psi_z, float(psi[-1]), float(pi[-1] / H[-1])


def scan():
    out = []
    for xi in cf.GRID_XI:
        for psi_i in cf.GRID_PSI:
            if 1.0 + xi * psi_i * psi_i <= 0.3:
                continue
            for m_h in cf.GRID_M:
                try:
                    bg, h = frw.calibrated(m_h, xi, psi_i, omega_m0=cf.OM, steps=1200)
                    if not frw.allowed_today(h, xi):
                        continue
                    pz, p0, d0 = history_point(bg, psi_i)
                except (ValueError, OverflowError, ZeroDivisionError, FloatingPointError):
                    continue
                out.append((xi, psi_i, m_h, dln_mu(pz, p0), drift_today(d0, p0)))
    return out


def report() -> dict:
    bg, _ = frw.calibrated(cf.BEST[1], cf.BEST[2], cf.BEST[0], omega_m0=cf.OM, steps=1200)
    pz, p0, d0 = history_point(bg, cf.BEST[0])
    return {"c": pc.c_portal(), "best_dlnmu_z089": dln_mu(pz, p0), "best_drift_per_yr": drift_today(d0, p0)}


if __name__ == "__main__":  # pragma: no cover
    print(report())
