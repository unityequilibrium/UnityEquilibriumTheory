"""Wave GC1 (paper 1): do the premises hold for a star cluster held together by gravity, and where does it dump its waste?

Question (left open in assumption 15; the author said to go on, the AI chose this one first). A cluster has no walls and no surroundings at one
temperature. What is its usable energy measured from, what is its least burn, and how does it end?

Physics first. Stars pass each other and trade energy. The middle is faster than the outside, so energy leaks outwards, and a middle that loses
energy shrinks and gets faster still. Nothing leaves the cluster: the outside swells. In time the middle is so dense that pairs of stars
form and tighten, and that feeds it. Guesses made before the calculation: (a) the dump of the middle is the outside of the same cluster, not
the cold sky; (b) how much feeding is needed is set by the leak and hardly by the kind of source; (c) such a thing can end by getting too much
energy, not too little. All three held. (b) was known to the field (Henon 1975).

Results [AI derivation; core/05_tests/physics/test_star_cluster.py]
G1. The dump. Counted against the cold sky the disorder made among the motions of the stars costs k T per star, some 60 powers of ten less than the energy
    that holds the cluster: by that count nothing burns. The burn that matters is that of the middle, whose dump is the outer part, with the
    'temperature' m sigma^2 of the stars there. So the premises are said of the MIDDLE; the whole cluster loses nothing when its supply is
    cut and is not a thing of the kind premise 2 speaks of.
G2. The least level. For a middle in balance (E = -3T/2, disorder -3/2 ln T per star) F = E - T0 (disorder) is highest, not lowest, at the temperature of
    the dump, and falls without end as the middle heats: dF/dt = -(1 - T0/T) x (heat given). Only the size of the stars gives a floor. For
    a pair of stars that floor decides F to about two percent whether the dump is the sky or the other stars (pair_usable).
G3. The least burn sets the supply. In a gas model of a cluster the energy taken from its middle in balance is
    zeta |E| / t_rh with zeta 0.06 to 0.08, while the strength of the source changes by 10^4 and its law is changed as well (a source spread over much of
    the cluster needs somewhat less). The source is not
    asked how much it can give: the middle shrinks until it gives enough. Weak sources give in bursts, with the same amount over long times.
G4. Cut the supply. The middle goes on losing at the same rate at first, shrinks and heats, though the total energy of the cluster does not change.
    Without any supply it collapses after about 16 relaxation times. A cluster older than that has been fed (result 2).
G5. Fed is not held still. What the middle burns stays in the cluster and pushes it apart: size^(3/2) grows in a straight line with time. To spread it out altogether takes
    |E|, no more. The form has a highest level too: too much energy ends it as surely as too little. Premise 3 must count that as a hit
    from outside when the energy comes from there. In a galaxy the outer stars are drawn off and the end comes sooner.
G6. Whether it 'was fed' depends on the edge: pairs of stars inside count as supply for the middle, and as a store the cluster always had if the
    whole is meant. The same holds for the hydrogen of the Sun.

Field. Lynden-Bell and Wood 1968; gas model of Lynden-Bell and Eggleton 1980 (collapse with density ~ r^-2.21); Henon 1961, 1965, 1975 (balance, zeta = 0.0926,
the cluster and not the source decides); bursts: Sugimoto and Bettwieser 1983; middle fed by black holes: Breen and Heggie 2013; life
in a galaxy: Gieles, Heggie and Zhao 2011. The field already answers what a cluster does. Gain if it only matches: the paper can say what the premises
mean for things held by gravity, and assumption 15 loses a hole. Not UET-distinct.

Left out: stars of different mass, loss of gas from old stars, the pull of the galaxy and stars that escape, spin, black holes. The conduction
constant 0.104 is the usual value in gas models of clusters, set there by comparing with direct orbits (value from memory of the literature, its
first source not checked). The time of 16 and the size of zeta are proportional to 1/constant and to the constant, so neither is an independent
check of it; that zeta does not follow the source is. The field gives 12 to 19 relaxation times (Quinlan 1996).
"""

from __future__ import annotations

import numpy as np
from scipy.linalg import solve_banded

CONDUCTION = 0.104
G, K_B, M_SUN, R_SUN, L_SUN, PC, YEAR = 6.6743e-11, 1.380649e-23, 1.98841e30, 6.957e8, 3.828e26, 3.0857e16, 3.15576e7
FOUR_PI = 4 * np.pi


# --- G2 -----------------------------------------------------------------------------------------------------------
def middle_usable(T, T0):
    """E - T0 (disorder) per star of a middle in balance, up to a constant."""
    return -1.5 * T + 1.5 * T0 * np.log(T)


def pair_usable(T0, depth, room):
    """F of two bodies at rest far apart, unit: `depth` = energy of contact; closest distance 1, largest distance `room`, dump at T0 (energy units).
    F = 0 - (-T0 ln Z), Z over distance only, measured in contact distances."""
    peak = depth / T0
    u = np.concatenate([[0], np.geomspace(1e-6 / (1 + peak), np.log(room), 200001)])          # distance = e^u
    z = np.trapezoid(np.exp(3 * u + peak * np.expm1(-u)), u)
    return depth + T0 * np.log(z) - T0 * np.log(room**3 / 3)


# --- G3 to G5: gas model, G = M = 1, shells of fixed mass ------------------------------------------------------------
def plummer(n):
    """Edges in mass and radius, and T = sigma^2 (one direction), of a Plummer ball with total energy near -1/4."""
    a, h = 3 * np.pi / 16, n // 2
    m = np.concatenate([[0], np.geomspace(1e-4, 0.5, h, endpoint=False), 1 - np.geomspace(0.5, 5e-3, n - h)])
    r = np.zeros(len(m))
    r[1:] = a / np.sqrt(m[1:] ** (-2 / 3) - 1)
    return m, r, 1 / (6 * np.sqrt(middle(r) ** 2 + a * a))


def middle(r):
    return ((r[1:] ** 3 + r[:-1] ** 3) / 2) ** (1 / 3)


def edge_mass(m):
    dm = np.diff(m)
    return np.append((dm[1:] + dm[:-1]) / 2, dm[-1] / 2)


def settle(m, r, K):
    """Radii at which pressure K rho^(5/3) carries the weight (Newton in ln r)."""
    dm, dme, x = np.diff(m), edge_mass(m), np.log(r[1:])
    for _ in range(80):
        R = np.exp(x)
        R3 = R**3
        vol = FOUR_PI / 3 * np.diff(R3, prepend=0)
        P = K * (dm / vol) ** (5 / 3)
        weight = m[1:] * dme / (FOUR_PI * R**4)
        out = -5 / 3 * P / vol * FOUR_PI * R3
        inn = 5 / 3 * P / vol * FOUR_PI * np.append(0, R3[:-1])
        A = np.zeros((3, len(x)))
        A[1] = (out - np.append(inn[1:], 0) + 4 * weight) / P
        A[0, 1:], A[2, :-1] = -out[1:] / P[:-1], inn[1:] / P[1:]
        d = solve_banded((1, 1), A, -(P - np.append(P[1:], 0) - weight) / P)
        x = x + min(1, 0.1 / np.abs(d).max()) * d
        if np.abs(d).max() < 1e-10:
            return np.append(0, np.exp(x))
    raise RuntimeError("no balance found")


def look(m, r, K):
    """density, T, warmth of motion U, energy of the pull W, radius of half the mass"""
    dm = np.diff(m)
    rho = dm / (FOUR_PI / 3 * np.diff(r**3))
    T = K * rho ** (2 / 3)
    return rho, T, 1.5 * dm @ T, -np.sum(m[1:] * edge_mass(m) / r[1:]), np.interp(0.5, m, r)


def relax_time(rh):
    """Half-mass relaxation time in units where G m ln(Lambda) = 1."""
    return 0.138 * rh**1.5


def leak(m, r, rho, T):
    """Conductance of every inner edge: energy per time = k (T inside - T outside)."""
    return FOUR_PI * r[1:-1] ** 2 * 3 * CONDUCTION * np.sqrt(rho[1:] * rho[:-1] / ((T[1:] + T[:-1]) / 2)) / np.diff(middle(r))


def evolve(source, until, n=80, tol=0.005, start=None, densest=1e9, most=100000):
    """Run to `until` (first relaxation times). source(rho, T) = energy per mass and time. Columns of the table:
    time, central density, central T, half-mass radius, total energy, given per time, given so far, energy per time through half the mass, U/|W|."""
    if start is None:
        m, r, T = plummer(n)
        K = T / (np.diff(m) / (FOUR_PI / 3 * np.diff(r**3))) ** (2 / 3)
        r = settle(m, r, K)
    else:
        m, r, K = start
    dm = np.diff(m)
    rho, T, U, W, rh = look(m, r, K)
    unit = relax_time(rh)
    t, given, dt, rows = 0.0, 0.0, 1e-4 * unit, [(0, rho[0], T[0], rh, U + W, 0, 0, 0, U / -W)]
    for _ in range(most):
        k, e, c = leak(m, r, rho, T), source(rho, T) * dm, 1.5 * dm / dt
        A = np.zeros((3, len(T)))
        A[1] = c
        A[1, :-1] += k
        A[1, 1:] += k
        A[0, 1:], A[2, :-1] = -k, -k
        new = solve_banded((1, 1), A, c * T + e)
        change = np.abs(new / T - 1).max()
        if change > 2 * tol:
            dt /= 2
            continue
        flow = k * (new[:-1] - new[1:])
        K = K * new / T
        r = settle(m, r, K)
        t, given = t + dt, given + e.sum() * dt
        rho, T, U, W, rh = look(m, r, K)
        rows.append((t / unit, rho[0], T[0], rh, U + W, e.sum(), given, np.interp(0.5, m[1:-1], flow), U / -W))
        dt *= min(1.2, max(0.5, tol / change))
        if t > until * unit or rho[0] > densest:
            break
    return np.array(rows), (m, r, K)


def need(table, t1, t2):
    """zeta = (energy given per relaxation time) / |E|, averaged between t1 and t2 (first relaxation times): ln(E1/E2) / number of relaxation times passed."""
    t, rh, E = table[:, 0], table[:, 3], table[:, 4]
    s = np.linspace(t1, t2, 4001)
    clock = np.trapezoid((np.interp(s, t, rh) / rh[0]) ** -1.5, s)
    return np.log(np.interp(t1, t, E) / np.interp(t2, t, E)) / clock


# --- a cluster in numbers -----------------------------------------------------------------------------------------
def real_cluster(stars, star_mass, half_radius_pc, zeta=0.08, star_radius=None):
    """Binding energy (J), relaxation time (yr), feed needed (W), speed (m/s), energy of one pair in contact (J), sky-counted cost of disorder k T per star (J)."""
    m, r = star_mass * M_SUN, half_radius_pc * PC
    M = stars * m
    E = 0.19 * G * M**2 / r
    trh = 0.138 * np.sqrt(stars) * r**1.5 / (np.sqrt(G * m) * np.log(0.11 * stars))
    a = 2 * (star_radius or star_mass) * R_SUN
    return dict(E=E, trh=trh / YEAR, feed=zeta * E / trh, speed=np.sqrt(2 * E / M), pair=G * m * m / (2 * a), sky=stars * K_B * 2.725)
