"""Wave MS1 (topic 0.2): does the energy flowing through a black hole stop its growth at M ~ sigma^4?

Question (author 2026-12-04, "0.2 black holes"; author 2026-12-02: behaviour = energy flowing through). The field
map `topics/0.2_Black_Hole_Physics/Doc/LITERATURE_MAP_M_SIGMA_2026-12-04.md` lists the rival: averaging over mergers.
This wave derives the feedback side only and reads it with the store / burn / pass words of BH2 (`C_HOLE_ENGINE`).

Field (already answered; not UET-distinct): King 2003 momentum-driven shell, M_sigma = f_g kappa sigma^4 / (pi G^2)
~ 3e8 sigma_200^4 M_sun (King & Nealon 2020, 2012.06258 eq. 2, passage read); energy-driven outflow at M_sigma,
v_out ~ 1230 sigma_200^(2/3) (l f_c / f_g)^(1/3) km/s (same paper eq. 11, from King 2005 and Zubovas & King 2012).
Mapping of the wind to "energy flowing through": AI, from the sources. Parameters from the field, not fixed here:
f_g = 0.16 (cosmic baryon fraction), kappa = 0.34 cm^2/g (electron scattering), wind speed eta c with eta = 0.1
[recall], so the wind carries momentum L/c and power (eta/2) L.

Setting: singular isothermal sphere, total mass M(R) = 2 sigma^2 R / G, gas M_g = f_g M(R); hole radiates at
Eddington, L = 4 pi G M c / kappa; the hole's own gravity on the shell and the gas pressure ahead of it are ignored.

Results [AI derivation; checked in core/05_tests/physics/test_hole_feedback_msigma.py]
1. Weight of the gas shell at any radius: G M(R) M_g(R) / R^2 = 4 f_g sigma^4 / G, the same at every R.
2. Cooled wind (all wind energy radiated, only its push passed on): d/dt(M_g Rdot) = L/c - weight gives exactly
       d(R Rdot)/dt = 2 sigma^2 (mu - 1),   mu = M / M_sigma,   M_sigma = f_g kappa sigma^4 / (pi G^2),
   so R^2 = R0^2 + 2 R0 v0 t + 2 sigma^2 (mu - 1) t^2: the shell stalls and falls back for mu < 1 and escapes with
   v_inf = sigma sqrt(2 (mu - 1)) for mu > 1. The exponent 4 comes from momentum against a weight that is ~ sigma^4.
3. Kept wind (no cooling, hot bubble of pressure P): the shell has a self-similar solution R = v t with
       3 f_g sigma^2 v (v^2 + 2 sigma^2) / G = (eta/2) L,
   which has a positive root for every L > 0: an uncooled wind drives gas out at any hole mass. So no mass threshold
   arises from the energy-driven regime; the sigma^4 threshold needs the cooled regime.
4. Store / burn / pass of the wind power (eta/2) L:
   cooled:  passed to the gas (L/c) v, the fraction 2 v / (eta c), about 2% at mu = 2 and sigma = 200 km/s;
            the rest is burned (radiated by the cooling shock); nothing stored.
   kept:    passed as P dV/dt exactly 2/3, stored as bubble heat 1/3, burned 0 (on the self-similar solution).
5. At M = M_sigma, l = 1, f_g = f_c the kept-wind contact speed is v_c ~ 925 sigma_200^(2/3) km/s when v >> sigma;
   the forward shock runs at (gamma + 1)/2 = 4/3 of it, 1230 km/s, King's number.

Where it fails: the switch between the two regimes (Compton cooling of the shocked wind) is not derived here; that is
where the field puts M_sigma, and it is taken from the field. Isothermal sphere only; sigma includes dark matter,
which this wave does not model. f_g, kappa, eta are borrowed. No data compared (that needs a Test Card).
Not UET-distinct.
"""

from __future__ import annotations

from dataclasses import dataclass
from math import pi, sqrt

import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq

G = 6.674e-8          # cgs
C = 2.998e10
M_SUN = 1.989e33
KM = 1.0e5
F_G = 0.16
KAPPA = 0.34
ETA = 0.1
GAMMA = 5.0 / 3.0


def m_total(r: float, sigma: float) -> float:
    return 2.0 * sigma**2 * r / G


def m_gas(r: float, sigma: float, f_g: float = F_G) -> float:
    return f_g * m_total(r, sigma)


def weight(r: float, sigma: float, f_g: float = F_G) -> float:
    """Gravity on the gas inside r from all mass inside r (general profile path)."""
    return G * m_total(r, sigma) * m_gas(r, sigma, f_g) / r**2


def luminosity(m: float, kappa: float = KAPPA) -> float:
    return 4.0 * pi * G * m * C / kappa


def m_sigma(sigma: float, f_g: float = F_G, kappa: float = KAPPA) -> float:
    return f_g * kappa * sigma**4 / (pi * G**2)


def m_sigma_from_balance(sigma: float, r: float, f_g: float = F_G, kappa: float = KAPPA) -> float:
    """Second route: the hole mass where the wind push L/c equals the weight, solved numerically."""
    f = lambda lm: luminosity(10.0**lm, kappa) / C - weight(r, sigma, f_g)
    return 10.0 ** brentq(f, 0.0, 15.0 + np.log10(M_SUN), xtol=1e-15, rtol=1e-15)


def rhs(t, y, m, sigma, eps=0.0, f_g=F_G, kappa=KAPPA, eta=ETA):
    """Shell state y = (R, p = M_g Rdot, E bubble heat). eps = share of wind power kept (0 cooled, 1 kept)."""
    r, p, e = y
    mg = m_gas(r, sigma, f_g)
    v = p / mg
    lum = luminosity(m, kappa)
    pressure = e / (2.0 * pi * r**3) if eps > 0.0 else 0.0
    pdv = 4.0 * pi * r**2 * pressure * v
    dp = (1.0 - eps) * lum / C + 4.0 * pi * r**2 * pressure - weight(r, sigma, f_g)
    de = eps * 0.5 * eta * lum - pdv
    return [v, dp, de]


def shell(m, sigma, r0, v0, t, eps=0.0, e0=0.0):
    y0 = [r0, m_gas(r0, sigma) * v0, e0]
    return solve_ivp(rhs, (0.0, t), y0, args=(m, sigma, eps), method="DOP853", rtol=1e-13, atol=1e-30,
                     dense_output=True)


def r_closed(t, mu, sigma, r0, v0):
    return np.sqrt(r0**2 + 2.0 * r0 * v0 * t + 2.0 * sigma**2 * (mu - 1.0) * t**2)


def rk4_radius(m, sigma, r0, v0, t, n):
    """Fixed-step RK4 of the cooled shell, for the convergence test."""
    h = t / n
    y = np.array([r0, m_gas(r0, sigma) * v0, 0.0])
    f = lambda yy: np.array(rhs(0.0, yy, m, sigma))
    for _ in range(n):
        k1 = f(y)
        k2 = f(y + 0.5 * h * k1)
        k3 = f(y + 0.5 * h * k2)
        k4 = f(y + h * k3)
        y = y + h * (k1 + 2 * k2 + 2 * k3 + k4) / 6.0
    return y[0]


def v_self_similar(m, sigma, f_g=F_G, kappa=KAPPA, eta=ETA, gravity=True):
    """Root of 3 f_g sigma^2 v (v^2 + 2 sigma^2) / G = (eta/2) L (gravity=False drops the 2 sigma^2)."""
    lw = 0.5 * eta * luminosity(m, kappa)
    a = 3.0 * f_g * sigma**2 / G
    g2 = 2.0 * sigma**2 if gravity else 0.0
    return brentq(lambda v: a * v * (v * v + g2) - lw, 0.0, C, xtol=1e-12, rtol=1e-15)


def forward_shock(v_contact: float) -> float:
    return 0.5 * (GAMMA + 1.0) * v_contact


def passed_fraction_cooled(v: float, eta: float = ETA) -> float:
    return 2.0 * v / (eta * C)


@dataclass(frozen=True)
class Numbers:
    m_sigma_200: float        # M_sun at sigma = 200 km/s
    v_contact_200: float      # km/s, kept wind at M_sigma, v >> sigma
    v_forward_200: float      # km/s
    v_contact_full_200: float # km/s, with gravity
    pass_cooled_mu2: float    # fraction of wind power passed at mu = 2
    pass_kept: float          # fraction passed as P dV on the self-similar solution


def report() -> Numbers:
    s = 200.0 * KM
    ms = m_sigma(s)
    vc = v_self_similar(ms, s, gravity=False)
    vfull = v_self_similar(ms, s)
    return Numbers(ms / M_SUN, vc / KM, forward_shock(vc) / KM, vfull / KM,
                   passed_fraction_cooled(s * sqrt(2.0)), 2.0 / 3.0)


if __name__ == "__main__":
    print(report())
