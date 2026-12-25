"""Wave LB1 (paper 1, premise 2): the least burn of a thing whose parts have different temperatures.

Question (author, 2026-12-25: "why must some things burn all the time to last, while others need not?", then "research it first"): the bound
P >= p used in premise 2 was cited from a proof for a system in one heat bath (Horowitz, Zhou and England 2017). Does it hold for a flow or a
star, whose parts are not at one temperature, and where does it stop?

Physics in words. A thing away from rest loses usable energy along its own ways down: heat leaks, friction. No way down ever gives usable energy
back. What holds the thing up is added to these ways and does not stop them, so all that is burnt is what the own ways burn plus what the support
burns. When the support is cut, the state is still the same in the first instant, so the own ways burn as before, and that is how fast the usable
energy starts to fall.

Model. Parts i with heat capacity C_i and temperature T_i, heat passing at G_ij (T_i - T_j) between them and g_i (T_i - T0) to the one place T0
where waste is dumped; a wheel of inertia I turning at w, whose friction k w^2 heats part m. Usable energy
    F = sum C_i [T_i - T0 - T0 ln(T_i/T0)] + I w^2/2.
[AI derivation; core/05_tests/physics/test_least_burn.py]
L1. Left alone, dF/dt = -p with p = T0 * (entropy made per time) = T0 [sum_{i<j} G_ij (T_i-T_j)^2/(T_i T_j) + sum g_i (T_i-T0)^2/(T_i T0) + k w^2/T_m].
    Every term is >= 0, whatever the temperatures of the parts.
L2. Held steady by heat q_i from baths at Tf_i (above T_i to heat, below to cool) and by a motor doing k w^2, the total burn is
    P = p + T0 sum q_i (1/T_i - 1/Tf_i) >= p, and P -> p when the support works with no temperature step.
L3. So P >= p follows from the second law for things of this kind. What premise 2 adds is that the systems spoken of have p > 0.
L4. Where it stops. (a) A support that closes a way down (insulation) changes p itself. (b) An open way down is not enough: a ball at rest on a
    hilltop has p = 0 and still falls, because friction starts only with motion. (c) With surroundings that are not at one temperature
    even the rest state burns, and the own burn is then more than the rate at which F falls. (d) p belongs to a stated shape: hovering by a
    jet of area A costs W^(3/2)/sqrt(2 rho A), which has no floor as A grows.
L5. A star that dumps its light at its own surface temperature burns all of L; without another source its own store lasts about
    x G M^2/(R L), with x = 3/10 for a uniform sphere. For the Sun 9-31 Myr against 4.57 Gyr, so it was fed.
L6. A black hole of temperature hbar c^3/(8 pi G M k) loses only if it is hotter than its surroundings. Today the limit is 4.5e22 kg, so a hole of
    stellar mass gains, and has no way down open.

Field. Second law process by process (the link-by-link positivity of Horowitz and England 2017, who allow a support at another temperature);
exergy destruction T0 times entropy production (Gouy, Stodola); the cost of holding chemical patterns in extended bodies (Avanzini and others
2024); a state kept burning by its surroundings (Ge and Qian 2010); the age of the Sun (Kelvin 1862); Hawking 1975. Each piece is known. Gain if it only matches: premise 2
states a property that can be checked beforehand (cut the supply and look), and flows and stars are covered. Not UET-distinct.

Left out: bodies without a local temperature, systems with memory of their past, and heat capacities or paths that change with temperature (the
argument needs only that each process makes entropy, but the tests here use constant ones).
"""

from __future__ import annotations

from math import pi, sqrt

import numpy as np

G_N, C_LIGHT, HBAR, K_B = 6.67430e-11, 2.99792458e8, 1.054571817e-34, 1.380649e-23
M_SUN, R_SUN, L_SUN, YEAR = 1.98847e30, 6.957e8, 3.828e26, 3.15576e7


def usable(T, w, C, I, T0):
    T = np.asarray(T, float)
    return float(np.sum(C * (T - T0 - T0 * np.log(T / T0))) + 0.5 * I * w * w)


def own_heating(T, w, G, g, k, m, T0):
    """Net heat per time that each part gets from its own ways (paths between parts, leak, friction)."""
    T = np.asarray(T, float)
    q = (G * (T[None, :] - T[:, None])).sum(1) - g * (T - T0)
    q[m] += k * w * w
    return q


def left_alone(T, w, C, I, G, g, k, m, T0):
    """dT/dt and dw/dt with the supply cut."""
    return own_heating(T, w, G, g, k, m, T0) / C, -k * w / I


def own_burn(T, w, G, g, k, m, T0):
    """p: usable energy lost per time by the own ways, process by process."""
    T = np.asarray(T, float)
    pairs = G * (T[:, None] - T[None, :]) ** 2 / (T[:, None] * T[None, :])
    return float(T0 * (0.5 * pairs.sum() + np.sum(g * (T - T0) ** 2 / (T * T0)) + k * w * w / T[m]))


def held_burn(T, w, G, g, k, m, T0, step):
    """P when every part is held steady by a bath whose temperature is off by the share `step`, and the wheel by a motor. Counted from
    outside only: usable energy given by baths and motor (waste at T0 has none)."""
    T = np.asarray(T, float)
    q = -own_heating(T, w, G, g, k, m, T0)
    Tf = T * (1 + step * np.sign(q))
    return float(np.sum(q * (1 - T0 / Tf)) + k * w * w)


def hilltop(x, v, a, c):
    """Ball on a hill of curvature a with friction c: (dx/dt, dv/dt, usable energy lost per time)."""
    return v, a * x - c * v, c * v * v


def hover_power(W, rho, A):
    return W**1.5 / sqrt(2 * rho * A)


def store_age(M=M_SUN, R=R_SUN, L=L_SUN, x=0.3):
    """Years a star shines on what its own contraction gives."""
    return x * G_N * M * M / (R * L) / YEAR


def hole_temperature(M):
    return HBAR * C_LIGHT**3 / (8 * pi * G_N * M * K_B)
