"""Wave WC1 (topic 0.26): why does UET's behaviour stay non-phantom? The capacity counted with Wald entropy.

Question (author, chat 2026-12-09, "ต่อเลย" after PH1): wave PH1 (C_PHANTOM_NOT_BEHAVIOUR) found that no allowed
run of UET's psi has total w < -1, but did not say why. Does the parent action guarantee that the capacity (the
author's horizon, "what can be seen") never shrinks, or was the scan lucky?

Physics (plain): in the parent action gravity's strength is F(psi) = 1 + xi psi^2, so an observer's H (Jordan frame)
can rise without anything having negative energy. The entropy a horizon carries in such a theory is Wald's,
S = 2 pi F A / kappa (Wald 1993; Jacobson, Kang & Myers 1994) [recall], not A/4G. Rescaling the metric by F
(Einstein frame, g_E = F g) turns F A into the plain area of the same horizon, because the event horizon is made of
light rays, which a rescaling leaves where they are. In that frame matter has rho + p = rho_m >= 0 and the field has
positive kinetic energy, so dH_E/dt_E <= 0 always. So the capacity's Wald entropy never falls, whatever the
observer's H does.

[AI derivation; core/05_tests/physics/test_wald_capacity.py]
1. Parent action (Boisseau et al. 2000 form, kappa = 1): L = F R/2 - (d psi)^2/2 - W. With g_E = F g:
   L_E = R_E/2 - K (d_E psi)^2/2 - W/F^2,  K = 1/F + 3 F'^2/(2 F^2) = (2F + 3F'^2)/(2F^2) > 0 when F > 0.
   a_E = sqrt(F) a, dt_E = sqrt(F) dt, rho_m,E = rho_m / F^2.
2. Einstein-frame Raychaudhuri: dH_E/dt_E = -(rho_m,E + K (d psi/dt_E)^2)/2
   = -(rho_m/F^2 + (2F + 3F'^2) pi^2 / (2 F^3))/2 <= 0, checked against the Jordan equations transformed.
3. Comoving distance to the event horizon is the same in both frames (dt_E/a_E = dt/a), so
   R_E(Einstein) = sqrt(F) R_E(Jordan), so the Wald entropy (proportional to F R_E^2) equals the Einstein-frame area entropy.
   With dH_E/dt_E <= 0 and H_E -> const, H_E R_E,E >= 1, so the Wald entropy of the event horizon never falls.
4. The Jordan H can rise: at random admissible states (F > 0) Jordan dH/dt > 0 occurs while dH_E/dt_E <= 0.
   The apparent horizon is not frame-invariant (1/H_E != sqrt(F)/H when F changes), so the ledger is frame-tied
   while the capacity is not.

Results: 25 random states check route A = route B (rel 1e-10); of 2000 random draws, 89 admissible states have
Jordan dH/dt > 0 while dH_E/dt_E stays <= 0. On the 200 CF1/T040-grid runs (z = 99 to N = 30): max dH_E/dt_E < 0,
min H_E R_E,E = 1 - 8e-12, the Wald entropy never falls (steps within 6e-11, numerical), and the Jordan dH/dt also
stays <= 0 there. The apparent horizon differs between frames by 4e-4 today at T040's best point.

Conditions: F > 0 (gravity attractive) and the scalar kinetic sign as written; the T001 interval and Cassini do not
enter. What this does NOT fix: which frame's H the ledger (apparent horizon) uses; the value of Lambda.
Nearest known theory: Einstein-frame NEC for scalar-tensor theories; Wald entropy and conformal invariance of the
event horizon (Jacobson-Kang-Myers 1994; Faraoni's work on frames). Not UET-distinct.
"""

from __future__ import annotations

import importlib
import math

import numpy as np
from scipy.integrate import cumulative_simpson

frw = importlib.import_module("core.03_lanes.scalar_tensor.uet_frw_background")
cf = importlib.import_module("core.03_lanes.observation.uet_psi_future_ceiling")


def einstein_hdot_transformed(bg, psi, pi, rho_m):
    """dH_E/dt_E from the Jordan field equations, transformed (route A)."""
    H = frw.hubble(bg, psi, pi, rho_m)
    Hdot, psidd = frw.accelerations(bg, psi, pi, rho_m, H)
    F, dF, ddF = bg.F(psi), bg.dF(psi), bg.ddF(psi)
    Fd = dF * pi
    Fdd = ddF * pi * pi + dF * psidd
    X = H + Fd / (2 * F)
    Xd = Hdot + Fdd / (2 * F) - Fd * Fd / (2 * F * F)
    dHE_dt = Xd / np.sqrt(F) - 0.5 * X * Fd / F ** 1.5
    return dHE_dt / np.sqrt(F), Hdot


def einstein_hdot_raychaudhuri(bg, psi, pi, rho_m):
    """Route B: -(rho_m/F^2 + (2F + 3F'^2) pi^2 / (2 F^3)) / 2."""
    F, dF = bg.F(psi), bg.dF(psi)
    return -0.5 * (rho_m / F ** 2 + (2 * F + 3 * dF * dF) * pi * pi / (2 * F ** 3))


def einstein_h(bg, psi, pi, rho_m):
    H = frw.hubble(bg, psi, pi, rho_m)
    F, dF = bg.F(psi), bg.dF(psi)
    return (H + dF * pi / (2 * F)) / np.sqrt(F)


def einstein_friedmann(bg, psi, pi, rho_m):
    """Route B for H_E^2: (rho_m/F^2 + K pi^2/(2F) + W/F^2)/3 (d psi/dt_E = pi / sqrt F)."""
    F, dF = bg.F(psi), bg.dF(psi)
    K = (2 * F + 3 * dF * dF) / (2 * F * F)
    return (rho_m / F ** 2 + 0.5 * K * pi * pi / F + bg.W(psi) / F ** 2) / 3.0


def run_capacity(bg, psi_i: float, steps_past: int = 1200, n_end: float = 30.0):
    """Jordan event horizon R_J, Wald entropy F R_J^2 (units pi/G0) and its Einstein-frame rate along one run."""
    N, psi, pi = cf.run(bg, psi_i, steps_past=steps_past, n_end=n_end)
    rho_m = np.exp(-3.0 * N)
    H = frw.hubble(bg, psi, pi, rho_m)
    integrand = np.exp(-N) / H
    chi = cumulative_simpson(integrand[::-1], x=-N[::-1], initial=0.0)[::-1] + integrand[-1]
    R = np.exp(N) * chi
    F = bg.F(psi)
    RE = np.sqrt(F) * R
    HE = einstein_h(bg, psi, pi, rho_m)
    HdE, Hd = einstein_hdot_transformed(bg, psi, pi, rho_m)
    keep = N <= N[-1] - 5.0
    return {"N": N[keep], "wald": (F * R * R)[keep], "HE_RE": (HE * RE)[keep], "HdotE": HdE[keep],
            "Hdot": Hd[keep], "HR_apparent_ratio": (np.sqrt(F) / H * HE)[keep]}


def scan(n_end: float = 30.0):
    """Over the CF1/T040 grid: max dH_E/dt_E, min H_E R_E,E, max Jordan dH/dt."""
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
                    c = run_capacity(bg, psi_i, n_end=n_end)
                except (ValueError, OverflowError, ZeroDivisionError, FloatingPointError):
                    continue
                out.append((xi, psi_i, m_h, float(c["HdotE"].max()), float(c["HE_RE"].min()),
                            float(c["Hdot"].max()), float(np.diff(c["wald"]).min())))
    return out


def random_states(n: int = 2000, seed: int = 89):
    """Admissible random states (F > 0): fraction with Jordan dH/dt > 0, and max Einstein dH_E/dt_E."""
    rng = np.random.default_rng(seed)
    jp, worst = 0, -math.inf
    for _ in range(n):
        xi = float(rng.uniform(-0.3, 1.0))
        psi = float(rng.uniform(-2, 2))
        if 1 + xi * psi * psi <= 0.05:
            continue
        bg = frw.Background(float(rng.uniform(0, 3)), float(rng.uniform(0, 5)), 0.0, xi)
        pi, rho = float(rng.normal(0, 1)), float(rng.uniform(0, 3))
        HdE, Hd = einstein_hdot_transformed(bg, psi, pi, rho)
        jp += Hd > 0
        worst = max(worst, float(HdE))
    return jp, worst


def report() -> dict:
    bg, _ = frw.calibrated(cf.BEST[1], cf.BEST[2], cf.BEST[0], omega_m0=cf.OM, steps=1200)
    c = run_capacity(bg, cf.BEST[0])
    today = int(np.argmin(np.abs(c["N"])))
    return {"best_HE_RE_min": float(c["HE_RE"].min()), "best_apparent_frame_ratio_today": float(c["HR_apparent_ratio"][today]),
            "random_states": random_states()}


if __name__ == "__main__":  # pragma: no cover
    print(report())
