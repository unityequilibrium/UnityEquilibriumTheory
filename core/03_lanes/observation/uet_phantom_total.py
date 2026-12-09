"""Wave PH1 (topic 0.26): can behaviour go phantom? Dark-energy w against the total w that the horizon chain uses.

Question (author, chat 2026-12-09, "Research phantom next"): wave HJ1 (C_HORIZON_JOIN) found that the ledger
(apparent horizon) stays inside the reach (event horizon) exactly when the future never has Hdot > 0. DESI DR2 hints
that dark energy had w < -1 in the past. Does that make the behaviour of the whole universe phantom?

Physics (plain): the horizons respond to the total expansion H(t), so the chain needs the total
w_tot = -1 - (2/3) Hdot/H^2 >= -1, not w_DE >= -1. With matter present, w_tot = Omega_DE w_DE (GR reading), so dark
energy can dip below -1 while the whole stays above -1, as long as w_DE > -1/Omega_DE.

Records reused: C_C1_FRW_DARK_ENERGY (L2): UET's psi with xi_c > 0 gives an apparent past phantom phase (1 + w down
to -0.086), w0 >= -1; C_PSI_FUTURE_CEILING / CF1: the T040-grid runs (200 allowed points) with H R_E >= 1 in all of
them, which is HJ1's R_A <= R_E. Field: NEC and Hdot <= 0 [standard]; scalar-tensor theories can show w_DE < -1 in
the GR reading without a ghost (Boisseau, Esposito-Farese, Polarski & Starobinsky 2000, gr-qc/0001066 [recall]).

[AI derivation and scan; core/05_tests/physics/test_phantom_total.py]
1. CPL in GR (DESI-like, AI choice as in CE1: w0 = -0.75, wa = -0.8, Om = 0.30): w_DE crosses -1 at
   z = 0.45 (a = 1 + (1+w0)/wa = 0.6875) and tends to -1.55 at high z, but w_tot stays above -0.535 over
   0 <= z <= 10 (minimum at z = 0.105; Hdot < 0 throughout the past).
2. UET's psi (scan(): the 200 CF1/T040-grid runs allowed today, Jordan-frame H from frw.accelerations, z = 99 to
   N = 8): 40 of 200 show an apparent phantom past (GR-reading w_DE down to -1.061 for z < 2), and in none of the
   200 does w_tot go below -1 (minimum -1 + 2e-11, reached only as psi settles and the future becomes Lambda).
   So UET's apparent phantom is a reading of dark energy, not phantom behaviour: Hdot <= 0 holds throughout.
3. Threshold: the chain breaks only if w_DE < -1/Omega_DE, i.e. below -1.43 today and lower in the past.

What this does NOT fix: what the future of the real universe is (data see only the past). Not UET-distinct.
"""

from __future__ import annotations

import importlib
import math

import numpy as np
from scipy.integrate import quad

frw = importlib.import_module("core.03_lanes.scalar_tensor.uet_frw_background")
cf = importlib.import_module("core.03_lanes.observation.uet_psi_future_ceiling")

CPL = (-0.75, -0.8)
OM = 0.30


def cpl_w(a: float, w0: float = CPL[0], wa: float = CPL[1]) -> float:
    return w0 + wa * (1.0 - a)


def cpl_de_density(a: float, w0: float = CPL[0], wa: float = CPL[1]) -> float:
    """rho_DE(a)/rho_DE(1) = a^(-3(1+w0+wa)) exp(-3 wa (1-a))."""
    return a ** (-3.0 * (1.0 + w0 + wa)) * math.exp(-3.0 * wa * (1.0 - a))


def cpl_de_density_quad(a: float, w0: float = CPL[0], wa: float = CPL[1]) -> float:
    """Second route: exp(3 int_a^1 (1 + w)/a' da')."""
    return math.exp(3.0 * quad(lambda x: (1.0 + cpl_w(x, w0, wa)) / x, a, 1.0, epsrel=1e-13)[0])


def cpl_w_total(a: float, om: float = OM, w0: float = CPL[0], wa: float = CPL[1]) -> float:
    rde = (1.0 - om) * cpl_de_density(a, w0, wa)
    rm = om * a ** -3
    return cpl_w(a, w0, wa) * rde / (rde + rm)


def cpl_crossing(w0: float = CPL[0], wa: float = CPL[1]) -> float:
    """Redshift where w_DE = -1 (wa < 0)."""
    a = 1.0 + (1.0 + w0) / wa
    return 1.0 / a - 1.0


def run_totals(bg, psi_i: float, steps_past: int = 1200, n_end: float = 8.0):
    """For one psi run: N, w_tot (Jordan frame) and the GR-reading w_DE with F0 today."""
    N, psi, pi = cf.run(bg, psi_i, steps_past=steps_past, n_end=n_end)
    rho_m = np.exp(-3.0 * N)
    H = frw.hubble(bg, psi, pi, rho_m)
    Hdot, _ = frw.accelerations(bg, psi, pi, rho_m, H)
    w_tot = -1.0 - (2.0 / 3.0) * Hdot / H ** 2
    today = int(np.argmin(np.abs(N)))
    F0 = float(bg.F(psi[today]))
    rho_de = 3.0 * F0 * H ** 2 - rho_m
    p_de = -2.0 * F0 * Hdot - 3.0 * F0 * H ** 2
    return N, w_tot, p_de / rho_de


def scan(steps_past: int = 1200, n_end: float = 8.0):
    """Over the T040/CF1 grid: min w_tot (past and future to N = n_end) and min apparent w_DE in the past."""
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
                    N, wt, wd = run_totals(bg, psi_i, steps_past, n_end)
                except (ValueError, OverflowError, ZeroDivisionError, FloatingPointError):
                    continue
                past = N <= 0.0
                out.append((xi, psi_i, m_h, float(wt.min()), float(wd[past & (N > -math.log(3.0))].min())))
    return out


def report() -> dict:
    zs = np.linspace(0.0, 10.0, 2001)
    wt = [cpl_w_total(1.0 / (1.0 + z)) for z in zs]
    return {"cpl_crossing_z": cpl_crossing(), "cpl_min_w_tot": min(wt), "cpl_z_of_min": float(zs[int(np.argmin(wt))]),
            "threshold_today": -1.0 / (1.0 - OM)}


if __name__ == "__main__":  # pragma: no cover
    print(report())
