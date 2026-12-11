"""Wave LF1 (topic 0.26): which frame's H does the ledger (apparent horizon) use?

Question (author, chat 2026-12-09, "Research the frame"): wave WC1 (C_CAPACITY_NEVER_SHRINKS) found that the capacity
(event horizon, Wald entropy) is the same in every frame, but the ledger (apparent horizon R_A = 1/H) is not. In the
parent action, where gravity's strength F(psi) varies, which booking of "energy through = heat recorded" holds?

Physics (plain): the ledger asks whether the heat recorded by the horizon, T dS with T = H/2pi and Wald entropy
S = 2 pi F A (kappa = 1), equals the energy that flows through it. In the observer's (Jordan) frame matter keeps
fixed masses but gravity's strength changes; in the Einstein frame gravity is fixed but masses change. Field: in
f(R) and scalar-tensor gravity the apparent-horizon first law in the Jordan frame needs an extra entropy-production
term (Eling, Guedens & Jacobson 2006, gr-qc/0602001; Akbar & Cai 2006, gr-qc/0612089; Cai & Cao 2007) [recall];
in the Einstein frame it is the GR law.

[AI derivation; core/05_tests/physics/test_ledger_frame.py]
Flux of real stuff through R_A = 1/H per time: A (rho + p) = 4 pi (rho_m + pi^2)/H^2 (canonical psi, Jordan frame).
Heat recorded: T dS_W/dt = 4 pi (H dF/dt - 2 F dH/dt)/H^2.
1. Jordan frame, Wald entropy, real flux: with the Jordan equation -2 F dH/dt = rho_m + pi^2 + F'' pi^2 + F' psi''
   - H F' pi, the ratio is  T dS_W / flux = 1 + Fddot / (rho_m + pi^2)  (Fddot = d^2 F/dt^2): the ledger is off by
   exactly the acceleration of gravity's strength. Reading it as entropy production (Eling et al.) needs
   Fddot >= 0; it is not. SCAN (155 grid runs with xi != 0 allowed today, z = 99 to N = 6): the Jordan ratio spans
   0.932 to 1.080 (0.987 to 1.041 today); every run has Fddot < 0 for part of the time (59% of steps on average),
   so the mismatch cannot be read as entropy production (it would be negative). T040's best point: 0.9974 to 1.0018.
2. Einstein frame (area entropy, Einstein-frame flux rho_m/F^2 + K pi^2/F): ratio 1 exactly (it is GR);
   on the grid within 1e-15.
3. Jordan frame, GR reading (F0 fixed, everything else called dark energy): ratio 1 exactly, but the "flux" then
   includes gravity's own change, which is not energy flowing through.

What this does NOT fix: which booking the author means by behaviour (energy flowing through); author choice.
Nearest known theory: non-equilibrium horizon thermodynamics of scalar-tensor gravity. Not UET-distinct.
"""

from __future__ import annotations

import importlib

import numpy as np

frw = importlib.import_module("core.03_lanes.scalar_tensor.uet_frw_background")
cf = importlib.import_module("core.03_lanes.observation.uet_psi_future_ceiling")
wc = importlib.import_module("core.03_lanes.observation.uet_wald_capacity")


def jordan_terms(bg, psi, pi, rho_m):
    H = frw.hubble(bg, psi, pi, rho_m)
    Hdot, psidd = frw.accelerations(bg, psi, pi, rho_m, H)
    F, dF, ddF = bg.F(psi), bg.dF(psi), bg.ddF(psi)
    return H, Hdot, F, dF * pi, ddF * pi * pi + dF * psidd


def ratio_jordan_wald(bg, psi, pi, rho_m):
    """T dS_W / real flux at R_A = 1/H, from the heat and flux definitions (route A)."""
    H, Hdot, F, Fd, _ = jordan_terms(bg, psi, pi, rho_m)
    return (H * Fd - 2.0 * F * Hdot) / (rho_m + pi * pi)


def ratio_jordan_closed(bg, psi, pi, rho_m):
    """Route B: 1 + Fddot / (rho_m + pi^2)."""
    *_, Fdd = jordan_terms(bg, psi, pi, rho_m)
    return 1.0 + Fdd / (rho_m + pi * pi)


def ratio_einstein(bg, psi, pi, rho_m):
    """T_E dS_E / flux_E with S_E = 2 pi A_E, R_E = 1/H_E: -2 dH_E/dt_E / (rho_m/F^2 + K pi^2/F)."""
    F, dF = bg.F(psi), bg.dF(psi)
    K = (2 * F + 3 * dF * dF) / (2 * F * F)
    hd, _ = wc.einstein_hdot_transformed(bg, psi, pi, rho_m)
    return -2.0 * hd / (rho_m / F ** 2 + K * pi * pi / F)


def run_ledger(bg, psi_i: float, steps_past: int = 1200, n_end: float = 6.0):
    N, psi, pi = cf.run(bg, psi_i, steps_past=steps_past, n_end=n_end)
    rho_m = np.exp(-3.0 * N)
    return N, ratio_jordan_closed(bg, psi, pi, rho_m), ratio_einstein(bg, psi, pi, rho_m)


def scan(n_end: float = 6.0):
    """Over the CF1/T040 grid (xi != 0): min and max Jordan ratio, today's value, and the share of steps with Fddot < 0."""
    out = []
    for xi in cf.GRID_XI:
        if xi == 0.0:
            continue
        for psi_i in cf.GRID_PSI:
            if 1.0 + xi * psi_i * psi_i <= 0.3:
                continue
            for m_h in cf.GRID_M:
                try:
                    bg, h = frw.calibrated(m_h, xi, psi_i, omega_m0=cf.OM, steps=1200)
                    if not frw.allowed_today(h, xi):
                        continue
                    N, rj, re = run_ledger(bg, psi_i, n_end=n_end)
                except (ValueError, OverflowError, ZeroDivisionError, FloatingPointError):
                    continue
                t = int(np.argmin(np.abs(N)))
                out.append((xi, psi_i, m_h, float(rj.min()), float(rj.max()), float(rj[t]),
                            float(np.mean(rj < 1.0)), float(np.abs(re - 1).max())))
    return out


def report() -> dict:
    bg, _ = frw.calibrated(cf.BEST[1], cf.BEST[2], cf.BEST[0], omega_m0=cf.OM, steps=1200)
    N, rj, re = run_ledger(bg, cf.BEST[0])
    t = int(np.argmin(np.abs(N)))
    return {"best_jordan_today": float(rj[t]), "best_jordan_min": float(rj.min()), "best_jordan_max": float(rj.max()),
            "best_einstein_maxdev": float(np.abs(re - 1).max())}


if __name__ == "__main__":  # pragma: no cover
    print(report())
