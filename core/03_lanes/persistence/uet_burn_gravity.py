"""Wave NM1 (topics 0.1, 0.15, 0.3): can the traces of energy use supply the missing gravity, or the Hubble difference?

Question (topics 0.1, 0.15, 0.3; AUTHOR_PROPOSITION item 9: the universe is not empty because of accumulated traces; the
January 2026 page of 0.1 asks for no dark-matter particle). Waves VT1 and MT1 put the trace of an energy-conserving burn
into matter and radiation. Do those traces gravitate enough, and in the right way?

Field: rotation curves are tied to the baryons by one relation over 4 decades (McGaugh, Lelli and Schombert 2016,
arXiv 1609.05917, abstract), with the scale a0 = 1.19e-10 m/s^2 (Desmond 2023, 2303.11314, abstract); local H0 = 73.04 +- 1.04
against a Planck value 5 sigma lower (Riess et al. 2022, 2112.04510, abstract); cosmic ash and light (5.3 +- 1.1)e-6 and
(4.8 +- 1.4)e-6 of the critical density (Fukugita and Peebles 2004, read for wave MT1). Gain: a route is closed with its conditions,
so the topics know what they still need.

Units G = c = 1 unless said. Conditions: general relativity and conserved energy-momentum, isolated systems.

Results [AI derivation; checked in core/05_tests/physics/test_burn_gravity.py]
1. Nothing is added. For a bounded stationary system the integrated stress vanishes (tensor virial), so the active mass
   int (rho + p_xx + p_yy + p_zz) dV is the energy: turning fuel into trapped light leaves the far field unchanged (the
   walls' tension cancels the pressure 3 p V exactly). Light that leaves lowers it. A conserving burn moves gravity, it
   never makes any.
2. Streaming light has the right shape. Outside a steady source of luminosity L the outgoing light has density L / 4 pi r^2 and
   active density twice that; the exact acceleration at rest in the Vaidya metric is m(u)/r^2 + L/r (f -> 1), so
       v^2 = M / r + 2 L    (v^2 = G M / r + 2 G L / c^3):  a flat rotation curve.
3. It has the wrong size. The halo share at radius r is v_halo^2 / v_bary^2 = 2 (r / c) / (M c^2 / L): twice the light-crossing
   time over the time to radiate the whole rest mass. For a solar mass-to-light ratio at r = 30 kpc it is 1.3e-8. A flat
   part of 200 km/s needs L = v^2 c^3 / 2 G = 8.1e45 W = 2.1e19 suns. And v^2 is proportional to L, not to the square root of M.
4. Slower carriers do not help. A trace leaving at speed u has share (r/u) Mdot / M, but the trace inside r is never more
   than what was lost, so baryons and traces together stay within the initial mass: g <= (1 + (3w + 1) eps) g_bary at most,
   eps the burnt fraction and w <= 1/3 the stress of the trace. At g_bary = 1e-12 m/s^2 the relation asks for a factor of about 11.
5. H0. Burning a fraction eps of the matter into light at redshift z changes the density by -eps (1 - 1/(1+z)) only: for the same
   early universe the late H is lower, the wrong sign, and for the cosmic ash the change is at most 3e-6 against the
   needed 7e-2.

So traces of conserved energy use cannot answer 0.1, 0.15 or 0.3. What remains open: energy that is not conserved (in conflict
with the condition of Jacobson's route, SYNTHESIS_AUDIT 7.9), a changed response of space (Verlinde's, in trouble with SPARC),
or a new field or particle. None is chosen here. The author's item 9 is untouched as a statement about records.

Where it fails: linear superposition of the halo with the source in 2; spherical symmetry; no shear, no gravitational waves; the
RAR form used for the factor 11 is the deep limit sqrt(a0 / g). Mapping "trace = carrier of burnt energy": AI, from VT1 and MT1.
"""

from __future__ import annotations

from math import sqrt

import numpy as np
from scipy.integrate import solve_ivp

G_SI = 6.67430e-11
C_SI = 299792458.0
L_SUN = 3.828e26  # W (IAU nominal)
GM_SUN = 1.3271244e20  # m^3/s^2 (IAU nominal)
PC = 3.0856775814913673e16


# 1. trapped light -----------------------------------------------------------------------------------------------------
def photon_gas_in_sphere(n: int, radius: float, steps: int, rng) -> tuple[float, float, float]:
    """(total energy, time-averaged int T_ii of the photons, int T_ii of the shell) for photons bouncing elastically
    inside a light rigid sphere; the shell stress follows from the measured pressure on it."""
    x = rng.normal(size=(n, 3))
    x *= (radius * rng.random(n) ** (1 / 3) / np.linalg.norm(x, axis=1))[:, None]
    k = rng.normal(size=(n, 3))
    k /= np.linalg.norm(k, axis=1)[:, None]
    energy = np.ones(n)
    impulse, time = np.zeros(n), np.zeros(n)
    for i in range(steps + 1):  # each photon flies to the wall and reflects; full chords only are counted
        b = np.einsum("ij,ij->i", x, k)
        t = -b + np.sqrt(b * b - np.einsum("ij,ij->i", x, x) + radius**2)
        x = x + t[:, None] * k
        nrm = x / np.linalg.norm(x, axis=1)[:, None]
        x = nrm * radius * (1 - 1e-12)
        cosw = np.einsum("ij,ij->i", k, nrm)
        time += t if i else 0.0
        k = k - 2 * cosw[:, None] * nrm
        impulse += 2 * energy * cosw if i else 0.0
    # mean force on the wall = sum over photons of (impulses / flight time); pressure = force / area
    force = float(np.sum(impulse / time))
    area = 4 * np.pi * radius**2
    tension = 0.5 * (force / area) * radius  # Young-Laplace: 2 * tension / R = p
    kin = float(np.sum(energy * np.einsum("ij,ij->i", k, k)))  # int T_ii = sum E k_i k_i
    return float(energy.sum()), kin, float(-2 * tension * area)


# 2. Vaidya ------------------------------------------------------------------------------------------------------------
def vaidya_acceleration(mass_u: float, lum: float, r: float) -> float:
    """-d^2 r / d tau^2 of a body momentarily at rest, outgoing Vaidya, m(u) with dm/du = -lum (first order in lum)."""
    f = 1 - 2 * mass_u / r
    return mass_u / r**2 + lum / (r * f)


def halo_speed_squared(mass_now: float, lum: float, r: float) -> float:
    return mass_now / r + 2 * lum


def halo_share(r_m: float, gm_over_lum: float) -> float:
    """v_halo^2 / v_bary^2 in SI: r [m], gm_over_lum = G M / L [m^3 s^-2 W^-1]."""
    return 2 * G_SI * r_m / (C_SI**3 * gm_over_lum)


def luminosity_for_speed(v: float) -> float:
    return v * v * C_SI**3 / (2 * G_SI)


# 4. any speed ---------------------------------------------------------------------------------------------------------
def enclosed(r: float, t: float, m0: float, rate: float, speed: float) -> tuple[float, float]:
    """(source mass, trace mass inside r) after time t of steady loss at `rate` carried at `speed`."""
    lost = min(rate * t, m0)
    return m0 - lost, min(lost, rate * r / speed)


def max_boost(eps: float, w: float) -> float:
    return 1 + (3 * w + 1) * eps


def rar_factor(g_bary: float, a0: float = 1.19e-10) -> float:
    return sqrt(a0 / g_bary)


# 5. expansion ---------------------------------------------------------------------------------------------------------
def hubble_after_burn(eps: float, z_burn: float, omega_m: float, omega_l: float) -> float:
    """H today over the H without burn, for the same early densities: matter fraction eps turned to light at z_burn."""
    rho = omega_m * (1 - eps) + omega_m * eps / (1 + z_burn) + omega_l
    return sqrt(rho / (omega_m + omega_l))


def hubble_after_spread_burn(eps: float, omega_m: float, omega_l: float, z_hi: float, n: int = 4000) -> float:
    """Same with a constant burn per unit of ln a from z_hi to 0, by integrating the two continuity equations."""
    x1 = np.log(1 + z_hi)

    def rhs(x, y):
        q = eps * omega_m / x1  # comoving energy moved per ln a
        return [-3 * y[0] - q * np.exp(-3 * x), -4 * y[1] + q * np.exp(-3 * x)]
    sol = solve_ivp(rhs, (-x1, 0), [omega_m * np.exp(3 * x1), 0.0], rtol=1e-11, atol=1e-14, method="DOP853")
    return sqrt((sol.y[0, -1] + sol.y[1, -1] + omega_l) / (omega_m + omega_l))
