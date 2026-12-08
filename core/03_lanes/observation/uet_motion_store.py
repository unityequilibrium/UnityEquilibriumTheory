"""Wave MB1 (topic 0.26, page R12): when does motion turn into burning? Theory problem 1 of core/MAIN_LOGIC_DRAFT.md.

Question (author: nothing stands still, and to keep its form a thing must burn; problem 1: free fall costs nothing, so 'not still' did not
yet join 'must burn'). If a thing's surroundings change while its insides relax at rate Gamma, how much of the change is free, how much is
burned at once, and how much is left as a store to burn later?

Field (all parts are known). Slow driving: excess power = lambda_dot . zeta . lambda_dot, zeta = kT tau o Fisher information, so excess
work >= L^2 / dt (Sivak and Crooks 2012, PRL 108:190602, eq. 13 and text, read through a text tool). Freeze-out: the expansion rate goes as
T^2 and the weak rates as T^5, so the n <-> p flipping falls below H; n/p = exp(-dm/T), about 1/6 at T = 0.7 MeV, then about 1/7 by
0.1 MeV through neutron decay, Yp = 2(n/p)/(1 + n/p), about 25% (Grohs and Fuller 2023, 2301.12299, read through a text tool). The ledger
W - dF = T D(end) + T Sigma (Esposito and Van den Broeck 1104.5165, abstract; same store as TR1, FR1).
Gain if it only matches: one ledger for the friction of change and the freeze-out of the early universe, which the field treats apart.

Model. A two-state thing (upper share x, gap eps) at temperature T relaxes at rate Gamma: dx/dt = -Gamma (x - x_eq), x_eq = 1/(1 + e^{eps/T}),
rates k_up = Gamma x_eq, k_down = Gamma (1 - x_eq) (detailed balance). Units k = 1.

Results [AI derivation; checked in core/05_tests/physics/test_motion_store.py]
1. Ledger. Work done by changing eps, W = int x d eps, splits exactly into W - dF = T D(x_end || x_eq,end) + T Sigma, with
   Sigma = int J ln[x_eq (1 - x) / ((1 - x_eq) x)] dt >= 0, J = Gamma (x_eq - x): the store left over plus what was burned.
2. Three regimes, set by one number Gamma * dt (dt = time of the change):
   Gamma dt >> 1: nothing is left and almost nothing burned; excess work * dt -> int (x_eq (1 - x_eq) / (T Gamma)) (d eps/ds)^2 ds,
   Sivak and Crooks' zeta = T tau Fisher with tau = 1/Gamma (free motion, like free fall).
   Gamma dt ~ 1: most of the lag is burned at once (friction).
   Gamma dt << 1 (or Gamma switched off): nothing burned, all the excess kept as store T D (freeze-out).
3. Freeze-out. With T falling as the universe expands and Gamma / H = (T / T_f)^n, the n/p share stops following equilibrium near T_f;
   as n grows it freezes at the equilibrium share at T_f; the store kept per nucleon at a later temperature is T D(x_frozen || x_eq(T)).
4. Size (AI choice T_f = 0.7 MeV, n = 3, dm = 1.293 MeV, from the source's numbers; neutron decay left out): see the test of sizes.

Where it fails: one two-state thing, one temperature during the change, Markov relaxation with one rate. The hydrogen left for stars
comes from the nuclear freeze-out (helium forms only after deuterium survives), which this model does not compute; here the n/p
freeze-out stands for the mechanism. The mapping 'motion of the surroundings = change of eps or T' is AI. Not UET-distinct.
"""

from __future__ import annotations

import numpy as np
from scipy.integrate import solve_ivp

DM_NP = 1.293  # MeV, neutron-proton mass difference (Grohs and Fuller 2023)


def x_eq(eps, T):
    return 1.0 / (1.0 + np.exp(eps / T))


def free_energy(eps, T):
    return -T * np.log1p(np.exp(-eps / T))


def rel_entropy_2(x, y):
    out = 0.0
    if x > 0:
        out += x * np.log(x / y)
    if x < 1:
        out += (1 - x) * np.log((1 - x) / (1 - y))
    return float(out)


def drive(eps_of_s, T, gamma, duration, n, x0=None):
    """Change eps along eps_of_s(s), s in [0, 1], over 'duration' at fixed T; RK4 with n steps on (x, W, Sigma).

    Returns x_end, work W, entropy produced Sigma.
    """
    h = 1.0 / n

    def rhs(s, y):
        x = y[0]
        e = eps_of_s(s)
        de = (eps_of_s(min(s + 1e-6, 1.0)) - eps_of_s(max(s - 1e-6, 0.0))) / (min(s + 1e-6, 1.0) - max(s - 1e-6, 0.0))
        xe = x_eq(e, T)
        J = gamma * duration * (xe - x)  # flux per unit s
        sig = J * np.log(xe * (1 - x) / ((1 - xe) * x))
        return np.array([J, x * de, sig])

    x_start = x_eq(eps_of_s(0.0), T) if x0 is None else x0
    y, s = np.array([x_start, 0.0, 0.0]), 0.0
    for _ in range(n):
        k1 = rhs(s, y)
        k2 = rhs(s + h / 2, y + h / 2 * k1)
        k3 = rhs(s + h / 2, y + h / 2 * k2)
        k4 = rhs(s + h, y + h * k3)
        y = y + h / 6 * (k1 + 2 * k2 + 2 * k3 + k4)
        s += h
    return float(y[0]), float(y[1]), float(y[2])


def ledger(eps_of_s, T, gamma, duration, n):
    """W - dF, store left T D, burned T Sigma."""
    x, W, Sig = drive(eps_of_s, T, gamma, duration, n)
    dF = free_energy(eps_of_s(1.0), T) - free_energy(eps_of_s(0.0), T)
    return W - dF, T * rel_entropy_2(x, x_eq(eps_of_s(1.0), T)), T * Sig


def slow_limit(eps_of_s, T, gamma, m=20001):
    """Sivak-Crooks: excess work * duration -> int x_eq (1 - x_eq) / (T gamma) (d eps / ds)^2 ds."""
    s = np.linspace(0, 1, m)
    e = np.array([eps_of_s(v) for v in s])
    de = np.gradient(e, s)
    xe = x_eq(e, T)
    f = xe * (1 - xe) / (T * gamma) * de ** 2
    return float(np.sum(0.5 * (f[1:] + f[:-1]) * np.diff(s)))


def freeze_out(T_f, n_pow, T_start=10.0, T_end=0.1, dm=DM_NP, rtol=1e-11):
    """n/(n+p) share as T falls; dx/dT = (Gamma / (H T)) (x - x_eq) with Gamma / H = (T / T_f)^n_pow."""

    def rhs(T, y):
        return [(T / T_f) ** n_pow / T * (y[0] - x_eq(dm, T))]

    sol = solve_ivp(rhs, (T_start, T_end), [x_eq(dm, T_start)], method="Radau", rtol=rtol, atol=1e-14)
    return float(sol.y[0, -1])


def ratio(x):
    """n/p from the neutron share x."""
    return x / (1 - x)


def helium_fraction(n_over_p):
    """Yp = 2 (n/p) / (1 + n/p) (Grohs and Fuller 2023 eq. 11)."""
    return 2 * n_over_p / (1 + n_over_p)


def kept_store(x_frozen, T, dm=DM_NP):
    """Store kept per nucleon at temperature T: T D(x_frozen || x_eq(T))."""
    return T * rel_entropy_2(x_frozen, x_eq(dm, T))
