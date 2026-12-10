"""Wave H6 (topic 0.10): the superfluid the parent action's O(2) matter gives when it condenses.

Question (topic 0.10 design 2026-12-10, author 'Start H6'): if chi condenses, which parts of its flow are fixed by
the O(2) symmetry alone, whatever the microscopic numbers, and does psi act on the superflow as on the H1 fluid?

Physics (plain): a condensed chi has one phase theta everywhere; its gradient is a flow that cannot be slowed by
viscosity (a superflow). The symmetry fixes that the long-wave ripple of the phase (Goldstone mode) IS the sound
of the fluid, that the fluid cannot be stopped below a critical speed, and that at T > 0 a gas of these ripples
forms a second, normal fluid with its own wave (second sound). The NUMBERS (equation of state) are not fixed:
T015 FAILED for chi = He-4 atom at tree level (848 m/s against 233 m/s), so no He-4 number is computed here.

Canonical matter sector: L = 1/2 (d chi_A)^2 - 1/2 m^2 |chi|^2 - lam/4 |chi|^4 + 1/2 g_c psi |chi|^2.

[AI derivation; core/05_tests/physics/test_superfluid_o2.py]
1. Condensate chi = rho (cos mu t, sin mu t): the pressure is the stationary value of L over rho,
   P(mu) = (mu^2 - m^2)^2/(4 lam), rho0^2 = (mu^2 - m^2)/lam, n = dP/dmu.
2. Two routes to sound: (a) superfluid EFT (Son 2002): c_s^2 = n/(mu dn/dmu); (b) fluctuations of L about the
   condensate, (w^2 - k^2 - 2 lam rho0^2)(w^2 - k^2) - 4 mu^2 w^2 = 0, low-k slope of the gapless root. Both give
   c_s^2 = (mu^2 - m^2)/(3 mu^2 - m^2); the other root has gap w^2 = 2 lam rho0^2 + 4 mu^2.
3. Landau critical speed v_c = min w(k)/k of the gapless branch equals c_s: the branch bends upward at every
   density (no rotons at tree level), so the superflow is stable below the sound speed.
4. Phonon gas at T << gap: s = 2 pi^2 T^3/(45 c^3), rho_n = T s / c^2 (hbar = k_B = 1), and Landau's
   u2^2 = (rho_s/rho_n) T s^2/(rho C) gives second sound u2 -> c/sqrt(3) as T -> 0.
5. psi: m_eff^2 = m^2 - g_c psi. At rest in equilibrium mu is uniform (Josephson), so grad p = (dP/dm^2) grad m^2_eff
   = (1/2) g_c rho0^2 grad psi: the same body force as the H1 fluid with <|chi|^2> -> rho0^2.

Nearest known theory: Landau two-fluid hydrodynamics; Son 2002 (hep-ph/0204199) superfluid EFT; relativistic
O(2) condensate at finite density (Kapusta). Not UET-distinct. The equation of state of a real superfluid
(He II rotons, strong coupling) is not fixed by the action; it is measured.
"""

from __future__ import annotations

import math

import numpy as np
from scipy.integrate import quad
from scipy.optimize import minimize_scalar


def lagrangian_rho(rho, mu, m, lam):
    return 0.5 * rho * rho * (mu * mu - m * m) - 0.25 * lam * rho**4


def pressure(mu, m, lam):
    return (mu * mu - m * m) ** 2 / (4.0 * lam)


def rho0_sq(mu, m, lam):
    return (mu * mu - m * m) / lam


def density(mu, m, lam):
    return mu * (mu * mu - m * m) / lam


def cs2_eft(mu, m, lam, h=1e-6):
    """Son 2002: c_s^2 = n / (mu dn/dmu), dn/dmu by central difference."""
    dn = (density(mu + h, m, lam) - density(mu - h, m, lam)) / (2 * h)
    return density(mu, m, lam) / (mu * dn)


def cs2_closed(mu, m):
    return (mu * mu - m * m) / (3 * mu * mu - m * m)


def dispersion(k, mu, m, lam):
    """The two positive roots w(k) of (w^2 - k^2 - M2)(w^2 - k^2) - 4 mu^2 w^2 = 0, M2 = 2 lam rho0^2."""
    M2 = 2 * lam * rho0_sq(mu, m, lam)
    b = 2 * k * k + M2 + 4 * mu * mu
    c = k * k * (k * k + M2)
    disc = math.sqrt(b * b - 4 * c)
    w2 = np.array([2 * c / (b + disc), (b + disc) / 2])  # stable small root
    return np.sqrt(np.maximum(w2, 0.0))


def cs2_fluct(mu, m, lam, k=1e-5):
    return (dispersion(k, mu, m, lam)[0] / k) ** 2


def gap2(mu, m, lam):
    return 2 * lam * rho0_sq(mu, m, lam) + 4 * mu * mu


def landau_critical_speed(mu, m, lam):
    ks = np.geomspace(1e-6, 1e3, 4000) * max(mu, 1.0)
    return float(min(dispersion(k, mu, m, lam)[0] / k for k in ks))


def phonon_thermo(T, omega):
    """s and rho_n of a Bose gas of quasiparticles with energy omega(k) (hbar = k_B = 1, isotropic)."""
    def nb(x):
        return 0.0 if x > 700 else 1.0 / math.expm1(x)

    def s_int(k):
        x = omega(k) / T
        n = nb(x)
        return k * k * ((1 + n) * math.log1p(n) - n * math.log(n)) if n > 0 else 0.0

    def rn_int(k):
        x = omega(k) / T
        if x > 700:
            return 0.0
        ex = math.exp(-x)
        return k**4 * ex / (1 - ex) ** 2 / T  # -dn/dE

    kmax = 80.0 * T / (omega(1e-3 * T) / (1e-3 * T))
    s = quad(s_int, 0, kmax, limit=400, epsrel=1e-11)[0] / (2 * math.pi**2)
    rho_n = quad(rn_int, 0, kmax, limit=400, epsrel=1e-11)[0] / (6 * math.pi**2)
    return s, rho_n


def phonon_analytic(T, c):
    s = 2 * math.pi**2 * T**3 / (45 * c**3)
    return s, T * s / c**2


def second_sound2(T, s, C, rho, rho_s, rho_n):
    """Landau: u2^2 = (rho_s / rho_n) T s^2 / (rho C), s and C per volume."""
    return rho_s / rho_n * T * s * s / (rho * C)


def psi_force_superfluid(mu, m, lam, g_c, grad_psi):
    """grad p at uniform mu: (dP/dm^2) grad m_eff^2 with grad m_eff^2 = -g_c grad psi."""
    h = 1e-6 * m * m
    dPdm2 = (pressure(mu, math.sqrt(m * m + h), lam) - pressure(mu, math.sqrt(m * m - h), lam)) / (2 * h)
    return -dPdm2 * g_c * np.asarray(grad_psi, dtype=float)


if __name__ == "__main__":  # pragma: no cover
    mu, m, lam = 1.2, 1.0, 0.3
    print(cs2_eft(mu, m, lam), cs2_fluct(mu, m, lam), cs2_closed(mu, m), landau_critical_speed(mu, m, lam) ** 2)
