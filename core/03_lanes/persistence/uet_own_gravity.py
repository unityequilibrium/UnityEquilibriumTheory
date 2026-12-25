"""Wave OG1 (paper 1): the premises when the energy of gravity itself is counted.

Question (left open by wave PL1; the author said to go on): gravity's own energy is negative, belongs to pairs, and makes a thing hotter as it
loses energy. Do the balance, the end and the sum over members survive that? Order of the open questions chosen by the AI.

Physics first. A ball of gas held by its own gravity shines, loses energy, shrinks, and the shrinking heats it: half of what the fall gives is
kept as warmth, half is shone away. Watching its warmth one would say it is gaining, while what it can still give is going down. It cannot go
on for ever. Either the matter gets stiff although cold (a planet, a white dwarf) or it falls inside its own horizon.

Results [AI derivation; core/05_tests/physics/test_own_gravity.py]
O1. There is a floor, so F0 is finite. In general relativity what a thing can give in all is at most M c^2 (positive energy; for N equal holes N m (1 -
    N^(-1/2)) c^2, Hsu 1998). So nothing that gives off energy at a net rate L, with no intake, lasts longer than
    M c^2 / L, whatever feeds it, known or not (work done with warmth drawn from the surroundings, as by compressed air, is not in L). An ideal gas of points
    in Newton's gravity has no floor; result 7 of wave OS2 ('the store is never empty') and wave D4 hold for that idealization only.
O2. A gas that stiffens when cold. Energy E(R) = U + b/R^2 - a/R with 2 (U + b/R^2) = a/R gives E = -a/2R, warmth U = a/2R - b/R^2. It heats while it
    shrinks down to twice its last radius R0 = 2b/a, then cools. Exactly half of all it can give is given while it gets hotter.
O3. The Sun, counted again. Kelvin's sum asks what the fall down to the PRESENT size has given: 9 to 31 million years of its light. Counted as in result
    2, from the start down to the last cold state, its gravity could feed that light for 0.45 to 1.4 billion years (cold_state; hydrogen-rich or not, cold end as a white dwarf), still short of 4.6.
    The margin is 3 to 10, not some hundreds. With the present state known the sharper form is G > p t - (F0 - F(now)), and that is Kelvin's.
O4. The store of a pair belongs to neither. For groups A and B: power into A + power into B = -d(W_AB)/dt - friction between them. So 'flows
    inside a group cancel' (result 1) needs the pair counted as one more member, as the road was in wave PL1. Io's volcanoes burn the energy of the
    orbit of the pair Io-Jupiter (Lainey and others 2009): the burn is in one place and the store in no single body. Gravity is also a path (premise 4).
O5. When it can be left out. Its own gravity holds (4 pi/5) G rho R^2 per kilogram: as much as wax gives when it burns only for a ball of rock
    of about the size of the Earth. For a rock 1 km in radius it is half a joule per kilogram.
O6. Order without supply. A cloud that shrinks loses entropy itself and gives more to its surroundings, as the surface that shines is colder than the inside. The
    balance holds with S = 0 if the store of gravity is in F from the start: smooth and spread out means a full store. That is a
    small part of what feeds starlight, though: most comes from hydrogen left over from the early universe (Rovelli 2019; Barnes and Lewis 2020).

What stays out. In general relativity the energy of gravity has no place: only the total of a thing seen from far away has a value. So F can be said of a
thing with quiet surroundings, not of a piece of it, and not of the whole expanding universe. Thermodynamics of such systems needs states
that last long compared with their own swing time (disputed in general; Lorenzetti 2024 defends it).

Field. Virial theorem, Kelvin-Helmholtz contraction, Lynden-Bell and Wood 1968, cold stars of Chandrasekhar 1931, tidal heating (Peale and others 1979),
positive energy theorems. Every piece is known. Gain if it only matches: F0 has a meaning for things held by gravity, and two of our own statements
are corrected. Not UET-distinct.

Left out: rotation, magnetic fields, crystallization, general relativity in the cold star, gravitational waves, the store of spin of a hole.
"""

from __future__ import annotations

import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq

G, C, HBAR, M_E, M_U = 6.6743e-11, 2.99792458e8, 1.054571817e-34, 9.1093837e-31, 1.66053907e-27
M_SUN, R_SUN, L_SUN, YEAR = 1.98841e30, 6.957e8, 3.828e26, 3.15576e7


# --- O1 -----------------------------------------------------------------------------------------------------------
def most_years(mass, power):
    """Longest life without intake of anything that gives off energy at the net rate `power` (W), whatever feeds it."""
    return mass * C**2 / power / YEAR


def most_from_merging(n):
    """Largest share of the rest mass that n equal holes at rest can give when brought together (area theorem)."""
    return 1 - 1 / np.sqrt(n)


# --- O2: gas that stiffens when cold ------------------------------------------------------------------------------
def shrinking(R, a, b):
    """Total energy and warmth of the ball in balance at radius R."""
    return -a / (2 * R), a / (2 * R) - b / R**2


def last_radius(a, b):
    return 2 * b / a


# --- O3: a cold star held up by its electrons (Chandrasekhar), Newton's gravity -------------------------------------
_LC = HBAR / (M_E * C)
_P0 = M_E * C**2 / _LC**3


def cold_matter(x):
    """Pressure and kinetic energy density of cold electrons with Fermi momentum x m c."""
    s = np.sqrt(1 + x * x)
    if x < 1e-2:
        return _P0 * x**5 / (15 * np.pi**2) * (1 - 5 * x**2 / 14), _P0 * x**5 / (10 * np.pi**2) * (1 - 5 * x**2 / 28)
    P = _P0 / (24 * np.pi**2) * (x * (2 * x * x - 3) * s + 3 * np.arcsinh(x))
    e = _P0 / (8 * np.pi**2) * (x * (2 * x * x + 1) * s - np.arcsinh(x)) - _P0 * x**3 / (3 * np.pi**2)
    return P, e


def cold_star(xc, mu):
    """Mass, radius, gravitational energy W, kinetic energy U and 3 int P dV of a cold star with central x = xc, mu mass units per electron."""
    k = mu * M_U / (3 * np.pi**2 * _LC**3)
    # enthalpy per unit mass (m c^2 / mu m_u) (sqrt(1 + x^2) - 1) falls as G m / r^2
    h = M_E * C**2 / (mu * M_U)
    r0 = np.sqrt(h * xc / (4 * np.pi * G * k * xc**3 + 1e-300)) * 1e-4

    def f(r, y):
        s = max(y[0], 0.0) + 1
        x = np.sqrt(s * s - 1)
        rho, (P, e), sh = k * x**3, cold_matter(x), 4 * np.pi * r * r
        return [-G * y[1] / (r * r * h), sh * rho, -G * y[1] * sh * rho / r, sh * e, 3 * sh * P]

    edge = lambda r, y: y[0] - 1e-9 * (np.sqrt(1 + xc**2) - 1)
    edge.terminal = True
    m0 = 4 / 3 * np.pi * r0**3 * k * xc**3
    sol = solve_ivp(f, (r0, 1e10), [np.sqrt(1 + xc**2) - 1, m0, 0, 0, 0], events=edge, rtol=1e-9, atol=[1e-14, 1, 1, 1, 1], first_step=r0)
    m, W, U, P3 = sol.y[1:, -1]
    return m, sol.t[-1], W, U, P3


def cold_state(mass, mu):
    """The cold star of this mass: (radius, energy given on the way from far apart)."""
    xc = brentq(lambda q: cold_star(np.exp(q), mu)[0] - mass, np.log(0.05), np.log(60), xtol=1e-10)
    _, R, W, U, _ = cold_star(np.exp(xc), mu)
    return R, -(W + U)


def fall_years(coefficient, R=R_SUN, mass=M_SUN, power=L_SUN):
    """Years of light from the fall to radius R; coefficient 3/10 for an even ball, 3/4 for a polytrope of index 3 (half of W is shone)."""
    return coefficient * G * mass**2 / R / power / YEAR


# --- O4: members, and stores of pairs -----------------------------------------------------------------------------
def pulls(x, v, m, drag):
    """Force of j on i for point masses with a friction `drag` along each pair's relative velocity; returns (force[i, j], pair energy, heat rate)."""
    n = len(m)
    f, W, q = np.zeros((n, n, x.shape[1])), np.zeros((n, n)), np.zeros((n, n))
    for i in range(n):
        for j in range(n):
            if i != j:
                d, u = x[j] - x[i], v[j] - v[i]
                r = np.linalg.norm(d)
                f[i, j] = m[i] * m[j] * d / r**3 + drag[i, j] * u
                W[i, j], q[i, j] = -m[i] * m[j] / r, drag[i, j] * u @ u
    return f, W, q


# --- O5, O6 -------------------------------------------------------------------------------------------------------
def own_gravity(rho, R):
    """Energy of its own gravity per kilogram of an even ball."""
    return 0.8 * np.pi * G * rho * R**2


def size_where_gravity_gives(energy_per_kg, rho):
    return np.sqrt(energy_per_kg / (0.8 * np.pi * G * rho))


def shrink_entropy(R1, R2, a, surface):
    """Entropy (k = 1, N = 1) lost by a gas in balance (warmth 3T/2 = a/2R) that shrinks from R1 to R2, and given away by a surface whose
    temperature is `surface` times that of the inside."""
    lost = 1.5 * np.log(R1 / R2)
    return lost, lost / surface
