"""Wave MS1 (topic 0.2): does the energy that flows through a black hole set M ∝ sigma^4?

Question (author chose topic 0.2 and "derive M_sigma", 2026-12-04; author's word 2026-12-02: behaviour = energy flowing
through, split into a kept part and a burned part). Field map: topics/0.2_Black_Hole_Physics/Doc/
LITERATURE_MAP_M_SIGMA_2026-12-04.md.

Field (it has answered this): King 2003 momentum-driven shell, M_sigma = f_g kappa sigma^4 / (pi G^2), quoted as about
3e8 sigma_200^4 solar masses (King & Nealon 2020, arXiv 2012.06258 eq. 2, passage read); energy-driven outflow once the
wind shock stops cooling (King 2005; Zubovas & King 2012, abstracts/recall); Silk & Rees 1998 energy argument gives sigma^5
(recall). Whether the shocked wind cools is disputed (two-temperature gas, Faucher-Giguere & Quataert 2012, recall).
Gain if the result only matches: the hole's outflow is read with the same split as BH2 (C_HOLE_ENGINE): energy through,
kept (the hot bubble) and burned (radiative cooling plus the loss when the shell sweeps up gas).

Model (AI choice of channel, from the sources): singular isothermal sphere, total mass M(R) = 2 sigma^2 R / G, gas mass
f_g M(R) swept into a thin shell. The hole shines at the Eddington limit, L = 4 pi G M c / kappa, and blows a wind of speed
v_w carrying momentum L/c and power L_k = (v_w / 2c) L. A fraction eps of the shocked wind energy stays in a hot bubble of
energy E (pressure E / 2 pi R^3, gamma = 5/3); the rest 1 - eps is radiated (burned).
    d/dt (M_g dR/dt) = L/c + 2E/R - 4 f_g sigma^4 / G,     dE/dt = eps L_k - 2 E (dR/dt) / R.
Adding the push L/c to the bubble pressure double-counts it when eps > 0; the error is the ratio 3v/(eps v_w), small
whenever the bubble matters. Units below: G = sigma = f_g = 1 (f_g multiplies every term), x = M / M_sigma, w = v_w/sigma.

Results [AI derivation; checked in core/05_tests/physics/test_m_sigma_feedback.py]
1. Steady expansion R = v t exists with  v^2/2 + 1 = x (1 + eps w / (3 v)).
2. eps = 0 (all wind energy burned, only the push passes): v^2 = 2 sigma^2 (x - 1). Below x = 1 the shell stalls and
   falls back; above it the gas leaves. So M_sigma = f_g kappa sigma^4 / (pi G^2): 3.1e8 solar masses at 200 km/s with
   f_g = 0.16, kappa = 0.34 cm^2/g, King's number. The shell takes only 2v / v_w of the wind power (about 2% at
   x = 2); the rest is burned.
3. Asking the shell to reach v = beta sigma gives the critical mass M = M_sigma (1 + beta^2/2) / (1 + q), q = eps w/(3 beta).
   Local slope d ln M / d ln sigma = 4 + q/(1+q): 4 when the wind is burned, 5 when it is kept. The switch is at
   eps = 3 beta sigma / v_w, 2% for beta = 1, sigma = 200 km/s, v_w = 0.1c. So sigma^4 needs about 98% of the wind
   energy burned near the hole; keeping even a few percent moves the slope toward 5 and lowers the mass.
4. eps = 1 and v >> sigma: v^3 = 2 x v_w sigma^2 / 3, so v ∝ sigma^(2/3) (928 km/s at x = 1, sigma = 200 km/s, v_w = 0.1c);
   King quotes 1230 sigma_200^(2/3) km/s with his own terms (same power, prefactor not traced here).

What this does NOT fix: f_g (cosmic baryon fraction, borrowed), kappa (Thomson, borrowed), v_w (observed ultra-fast
outflows, borrowed), eps (set by whether the shocked wind cools, not derived here), beta (escape criterion, AI choice).
The isothermal sphere includes dark matter (topic 0.1, not touched). Not UET-distinct: it reproduces King 2003.
"""

from __future__ import annotations

from math import pi

import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq

G_CGS = 6.674e-8
C_CGS = 2.998e10
MSUN_G = 1.989e33
KM = 1.0e5
F_G = 0.16          # cosmic baryon fraction, as King uses it
KAPPA = 0.34        # cm^2/g, electron scattering as King uses it
V_WIND_C = 0.1      # wind speed in units of c (ultra-fast outflows)
SHELL_A = 2.0       # shell mass per radius, 2 f_g sigma^2 / G in the dimensionless units


def m_sigma_msun(sigma_kms: float, f_g: float = F_G, kappa: float = KAPPA) -> float:
    """King's momentum limit f_g kappa sigma^4 / (pi G^2) in solar masses."""
    return f_g * kappa * (sigma_kms * KM) ** 4 / (pi * G_CGS**2) / MSUN_G


def wind_ratio(sigma_kms: float, v_wind_c: float = V_WIND_C) -> float:
    """w = v_w / sigma."""
    return v_wind_c * C_CGS / (sigma_kms * KM)


def steady_balance(v: float, x: float, eps: float, w: float) -> float:
    return 0.5 * v * v + 1.0 - x * (1.0 + eps * w / (3.0 * v))


def steady_speed(x: float, eps: float, w: float) -> float:
    """Self-similar shell speed in units of sigma; nan when the shell cannot expand steadily (eps = 0, x <= 1)."""
    if eps == 0.0:
        return float(np.sqrt(2.0 * (x - 1.0))) if x > 1.0 else float("nan")
    hi = 1.0
    while steady_balance(hi, x, eps, w) < 0.0:
        hi *= 2.0
    return brentq(steady_balance, 1e-12, hi, args=(x, eps, w), xtol=1e-15, rtol=1e-15)


def critical_ratio(beta: float, eps: float, w: float) -> float:
    """M / M_sigma at which the steady shell moves at beta sigma."""
    return (1.0 + 0.5 * beta * beta) / (1.0 + eps * w / (3.0 * beta))


def critical_mass_msun(sigma_kms: float, beta: float = 1.0, eps: float = 0.0, v_wind_c: float = V_WIND_C) -> float:
    return m_sigma_msun(sigma_kms) * critical_ratio(beta, eps, wind_ratio(sigma_kms, v_wind_c))


def local_slope(beta: float, eps: float, w: float) -> float:
    q = eps * w / (3.0 * beta)
    return 4.0 + q / (1.0 + q)


def steady_state(t: float, x: float, eps: float, w: float) -> np.ndarray:
    v = steady_speed(x, eps, w)
    return np.array([v * t, SHELL_A * v * v * t, 2.0 * eps * x * w * t / 3.0])


def rhs(t: float, y, x: float, eps: float, w: float):
    """Shell (R, p = M_g dR/dt), bubble E, and three running integrals: energy put in, swept-up loss, work on gravity."""
    r, p, e = y[0], y[1], y[2]
    v = p / (SHELL_A * r)
    inj = 4.0 * x * v + 2.0 * eps * x * w
    return [v, 4.0 * x + 2.0 * e / r - 4.0, 2.0 * eps * x * w - 2.0 * e * v / r,
            inj, 0.5 * SHELL_A * v**3, 4.0 * v]


def run(x: float, eps: float, w: float, t0: float, t1: float, r0: float, v0: float, e0: float = 0.0,
        t_eval=None, rtol: float = 1e-12):
    y0 = [r0, SHELL_A * r0 * v0, e0, 0.0, 0.0, 0.0]
    return solve_ivp(rhs, (t0, t1), y0, args=(x, eps, w), method="DOP853", rtol=rtol, atol=1e-14,
                     t_eval=t_eval, dense_output=True)


def momentum_radius(t: float, x: float, t0: float, r0: float, v0: float) -> float:
    """eps = 0 closed form: p grows linearly, so R^2 = r0^2 + (2/a)(p0 (t - t0) + 2 (x - 1)(t - t0)^2)."""
    p0 = SHELL_A * r0 * v0
    d = t - t0
    return float(np.sqrt(r0 * r0 + (2.0 / SHELL_A) * (p0 * d + 2.0 * (x - 1.0) * d * d)))


def energy_residual(sol, x: float, eps: float, w: float) -> float:
    """Put in = shell kinetic + bubble + swept-up loss + work on gravity (all changes since the start)."""
    r, p, e, inj, sweep, grav = sol.y[:, -1]
    r0, p0, e0 = sol.y[0, 0], sol.y[1, 0], sol.y[2, 0]
    k = p * p / (2.0 * SHELL_A * r)
    k0 = p0 * p0 / (2.0 * SHELL_A * r0)
    return abs(inj - (k - k0 + e - e0 + sweep + grav)) / inj


def report() -> None:
    s = 200.0
    w = wind_ratio(s)
    print(f"M_sigma(200 km/s) = {m_sigma_msun(s):.3e} Msun (King & Nealon 2020 eq. 2: ~3e8)")
    print(f"w = v_w/sigma = {w:.1f}; switch eps = 3/w = {3.0 / w:.4f}")
    for eps in (0.0, 0.01, 0.02, 0.05, 0.2, 1.0):
        print(f"eps = {eps:5.2f}: M/M_sigma (beta=1) = {critical_ratio(1.0, eps, w):.4f}, slope = {local_slope(1.0, eps, w):.3f}")
    v2 = steady_speed(2.0, 0.0, w)
    print(f"eps = 0, x = 2: v = {v2 * s:.0f} km/s, shell takes 2v/v_w = {2 * v2 / w:.4f} of the wind power")
    print(f"eps = 1, x = 1: v = {steady_speed(1.0, 1.0, w) * s:.0f} km/s")


if __name__ == "__main__":
    report()
