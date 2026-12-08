"""Wave BH1 (topic 0.2): does an orbiting body share its energy use with the black hole it orbits?

Question (topic 0.2; author 2026-11-17: "what orbits a black hole uses energy together with it; without shared behaviour
a lone thing would have burned itself out"). The sentence about the hole sacrificing its record is a picture and is not
modelled here. The horizon ledger of wave TB1 (C_HORIZON_LEDGER) left one term that the layer-2 system does not make:
the shear burn of the horizon itself (its F4). This wave computes that term for an orbiting body.

Field (it has answered the exchange): Poisson and Sasaki 1995; Alvi 2001 (gr-qc/0107080) with spin; Poisson 2004
(gr-qc/0407050), both read through page queries; Hartle 1973 for the tidal picture. Published limits (Chia, Zhou and
Ivanov 2024, arXiv 2404.14641, abstract): -13 < H_0 < 20 and an energy fraction below about 3e-3 for the O1-O3 binaries,
which contain the black-hole value without reaching it, so a Test Card would not separate anything (STANDARD 16 B1, B3). What is gained if the result only matches the field: one
law and one number for planets, stars and holes. The resistance F of wave D18 (C_L3_TIDAL_SETTLING, L2) multiplies a
single dissipation coefficient, and the horizon ledger gives that coefficient without a fit.

G = c = 1. Hole of mass M (spin chi), orbiting mass m << M on a circular orbit, v = (M Omega)^(1/3).

Results [AI derivation; checked in core/05_tests/physics/test_orbit_hole_exchange.py]
1. A slowly varying tidal field E_ij of a non-spinning hole is an l = 2 perturbation. Both master equations have the
   static regular solution whose horizon value is 8 M^3 times the coefficient of r^3 (Regge-Wheeler: exactly r^3). With
   the horizon flux (1/64 pi) (l+2)!/(l-2)! <Psi_dot^2> and Psi -> -r^3 E / 6 this gives
       P_hole = (16/45) M^6 <Edot_ij Edot_ij>   (Poisson 2004).
   The same matching gives the l = 2 absorption probability (256/225)(M w)^6.
2. This is the shear burn of TB1: in Killing time the horizon expands at <Theta> = <sigma^2>/kappa, the energy
   (1/8 pi) int sigma^2 dA is P_hole, and d(A/4)/dt = P_hole / T_H. The burn 2 eta sigma^2 with eta = 1/16 pi is the
   hole's own; no heat is needed from outside.
3. With F = <Edot^2> = 18 (m/r^3)^2 Omega^2 of wave D18, P_hole = (32/5)(m/M)^2 v^18, and against the gravitational-wave
   power (32/5)(m/M)^2 v^10 the share of the hole is v^8. It speeds the decay: the remaining life from v0 to vf shortens by the
   fraction 8 v0^8 ln(vf / v0). A non-spinning hole takes; it does not help the orbit to last.
4. With spin (Alvi 2001, leading order, aligned) the share is
       s = (v^5/4)(1 + 3 chi^2)( -chi + 2 (1 + sqrt(1 - chi^2)) v^3 ),
   negative while Omega < Omega_H: the hole gives energy to the orbit from its rotation and stops at corotation. So the
   sharing exists in both directions, its sign is set by spin, and its size by v.
5. One number for all bodies. A body whose quadrupole lags by Dt dissipates (k2 Dt R^5 / 3) F. A hole of radius R = 2M has
       k2 Dt = R / 60,   D = k2 Dt c / R = 1/60,
   with no static deformation (k2 = 0, Dt without limit, the product is finite). In the notation
   Q = -M^5 (Lambda E - M H Edot) the dissipation number is H = 32/45.

What this does not give: what an orbiting body does with energy from a spinning hole; discs and magnetic extraction (the
large energy channel of real holes); the interior and the singularity; the information problem; and nothing here says
that holes organise galaxies. Nearest theory: black-hole perturbation theory and the membrane paradigm. Agreement with it
is not evidence for UET over it. The choice of this channel for the author's sentence is AI (from the sources above).
"""

from __future__ import annotations

from math import pi, sqrt

import numpy as np
from scipy.integrate import quad, solve_ivp

L2 = 24.0  # (l+2)!/(l-2)! at l = 2


# 1. perturbations ---------------------------------------------------------------------------------------------------
def regge_wheeler_potential(r, mass: float):
    return (1 - 2 * mass / r) * (6 / r**2 - 6 * mass / r**3)


def zerilli_potential(r, mass: float):
    n = 2.0  # (l-1)(l+2)/2
    top = 2 * n**2 * (n + 1) * r**3 + 6 * n**2 * mass * r**2 + 18 * n * mass**2 * r + 18 * mass**3
    return (1 - 2 * mass / r) * top / (r**3 * (n * r + 3 * mass) ** 2)


def static_growth(potential, mass: float, r_end: float) -> tuple[float, float]:
    """(Psi, dPsi/dr) at r_end of the regular static solution normalised to 1 on the horizon."""
    r0 = 2 * mass * (1 + 1e-7)
    f = lambda r: 1 - 2 * mass / r  # noqa: E731
    # near the horizon f Psi'' + f' Psi' = V/f Psi gives Psi' = (V/f)/f' Psi with f' = 1/2M
    slope = (potential(r0, mass) / f(r0)) * 2 * mass

    def rhs(r, y):
        return [y[1], (potential(r, mass) / f(r) * y[0] - (2 * mass / r**2) * y[1]) / f(r)]
    sol = solve_ivp(rhs, (r0, r_end), [1.0 + slope * (r0 - 2 * mass), slope], method="DOP853", rtol=1e-12, atol=1e-14)
    return float(sol.y[0, -1]), float(sol.y[1, -1])


def horizon_over_cubic(potential, mass: float, r_end: float) -> float:
    """Horizon value over the coefficient of r^3 (one Richardson step on Psi / r^3 ~ c (1 + b / r))."""
    a1 = static_growth(potential, mass, r_end)[0] / r_end**3
    a2 = static_growth(potential, mass, 2 * r_end)[0] / (2 * r_end) ** 3
    a4 = static_growth(potential, mass, 4 * r_end)[0] / (4 * r_end) ** 3
    b1, b2 = 2 * a2 - a1, 2 * a4 - a2
    return 1.0 / ((4 * b2 - b1) / 3)


def power_coefficient(horizon_ratio: float, mass: float = 1.0) -> float:
    """P_hole / <Edot^2> from the horizon ratio: (1/64 pi) 24 (ratio/6)^2 (8 pi / 15)."""
    return L2 / (64 * pi) * (horizon_ratio / 6.0) ** 2 * (8 * pi / 15)


def horizon_power(edot_squared: float, mass: float) -> float:
    return 16.0 / 45.0 * mass**6 * edot_squared


def absorption_probability(w: float, mass: float = 1.0, potential=regge_wheeler_potential) -> float:
    """l = 2 absorption by the hole, from the radial wave equation (ingoing at the horizon)."""
    rs0 = -40.0 * mass
    # r as a function of the tortoise coordinate near the horizon
    r0 = 2 * mass + 2 * mass * np.exp(rs0 / (2 * mass) - 1.0)

    def rhs(rs, y):
        x = y[4]
        r = 2 * mass + x
        v = (x / r) * (potential(r, mass) / (1 - 2 * mass / r)) if x > 0 else 0.0
        k = v - w * w
        return [y[2], y[3], k * y[0], k * y[1], x / r]
    rs1 = 120.0 / w
    y0 = [1.0, 0.0, 0.0, -w, r0 - 2 * mass]  # exp(-i w r*)
    sol = solve_ivp(rhs, (rs0, rs1), y0, method="DOP853", rtol=1e-11, atol=1e-14)
    psi, dpsi = sol.y[0, -1] + 1j * sol.y[1, -1], sol.y[2, -1] + 1j * sol.y[3, -1]
    r = 2 * mass + sol.y[4, -1]
    v = potential(r, mass)
    k = sqrt(w * w - v)
    incoming = 0.5 * (psi + 1j * dpsi / k) * sqrt(k / w)
    return 1.0 / abs(incoming) ** 2


# 2. ledger ------------------------------------------------------------------------------------------------------------
def mean_expansion(shear2, kappa: float, t_end: float) -> float:
    """Average Killing-time expansion of the horizon, Theta' = kappa Theta - sigma^2 with Theta(end) at its drifting
    value, integrated backwards (teleological)."""
    sol = solve_ivp(lambda v, y: [kappa * y[0] - shear2(v), y[0]], (t_end, 0.0), [shear2(t_end) / kappa, 0.0],
                    method="DOP853", rtol=1e-11, atol=1e-14, max_step=t_end / 2000)
    return float(-sol.y[1, -1] / t_end)


def area_entropy_rate(power: float, mass: float) -> float:
    return power * 8 * pi * mass  # P / T_H


# 3. orbit -------------------------------------------------------------------------------------------------------------
def tidal_rate_squared(m: float, r: float, omega: float) -> float:
    return 18.0 * (m / r**3) ** 2 * omega**2


def wave_power(m: float, mass: float, v: float) -> float:
    return 32.0 / 5.0 * (m / mass) ** 2 * v**10


def hole_share(v: float) -> float:
    return v**8


def life_shortening(v0: float, vf: float) -> float:
    """1 - (remaining life with the hole)/(without), leading order, for dv/dt ~ v^9 (1 + v^8)."""
    return 8.0 * v0**8 * np.log(vf / v0) if vf > v0 else 0.0


def life(v0: float, vf: float, share) -> float:
    return quad(lambda v: v**-9 / (1 + share(v)), v0, vf, epsabs=0.0, epsrel=1e-12)[0]


# 4. spin --------------------------------------------------------------------------------------------------------------
def spin_share(v: float, chi: float) -> float:
    return v**5 / 4 * (1 + 3 * chi**2) * (-chi + 2 * (1 + sqrt(1 - chi**2)) * v**3)


def corotation_speed(chi: float) -> float:
    return (chi / (2 * (1 + sqrt(1 - chi**2)))) ** (1 / 3)


def horizon_angular_velocity(chi: float, mass: float = 1.0) -> float:
    r_plus = mass * (1 + sqrt(1 - chi**2))
    return chi * mass / (2 * mass * r_plus)


def kerr_absorption(w: float, chi: float, m: int = 2) -> float:
    """Low-frequency l = 2 gravitational absorption of a spinning hole, M = 1 (Starobinsky and Churilov 1973; Page 1976,
    formula from memory; at chi = 0 it is the (256/225) w^6 derived and computed here). Negative: superradiance."""
    r_plus = 1 + sqrt(1 - chi**2)
    kappa, area, omega_h = sqrt(1 - chi**2) / (2 * r_plus), 8 * pi * r_plus, chi / (2 * r_plus)
    x = (w - m * omega_h) / kappa
    return (1.0 / 225) * (1 + x**2) * (1 + (x / 2) ** 2) * 2 * x * (area * kappa * w / (2 * pi)) ** 5


# 5. one number --------------------------------------------------------------------------------------------------------
def lag_power(k2_dt: float, radius: float, edot_squared: float) -> float:
    return k2_dt * radius**5 / 3.0 * edot_squared


def dissipation_number_per_radius() -> float:
    """D = k2 Dt c / R of a non-spinning hole."""
    return 3 * (16.0 / 45.0) / 2.0**6


def dissipation_number_h() -> float:
    return 2 * 16.0 / 45.0
