"""Wave OS2 (topic 0.14, step R5 of core/MAIN_LOGIC_DRAFT.md): hits that depend on the store, and a hit on one as the meal of another.

Question (author: death from outside is not the store running out, it comes from something we do not see; every system sits inside others):
wave OS1 let the outside strike at one constant rate. In published sockeye salmon (sandbox R5, exploration) that is wrong in all six creeks:
who is struck depends on what it has left. What becomes of the store law, and where does a struck store go?

Law [AI composition]. OS1 with hits at the rate h(F) that take X: a member with F > X goes on with F - X, one with F <= X is gone. The store
lost to the outside per member is l(F) = h(F) min(X, F) (a hit that kills always: X = inf, l = h F). What is lost here is taken in somewhere:
a taker's intake is y times what it strikes, so "hit from outside" and "meal" are one transfer seen from its two ends.

Field. Condition-dependent predation and the healthy-herds idea (Packer et al. 2003 through Richards et al. 2023; a laboratory test found no
such effect, Gutierrez et al. 2025), compensatory mortality, predator-prey models with an energy state of the prey (abstracts and search
passages). Lotka-Volterra. Two limiting factors need differing impacts to let two types live together (Tilman, from memory); one resource with
a waste product: Fernandez et al. 1606.05901 (abstract). The parts are known; gain if it only matches: one ledger for eating, being eaten and waste.

Results [AI derivation; checked in core/05_tests/physics/test_store_network.py]
1. Balance. lam E[F] = e R E[c] - E[P] - E[l(F)], so a steady population needs   R (1 - Tc/Th) = (E[P] + E[l]) / E[c].   For hits that kill,
   E[l] = E[h F] = E[h] E[F] + cov(h, F): at one kill rate E[h], takers of lean members cost the population less store than takers of fat ones.
2. Hits that only take a part enter by the same E[l], without any death.
3. Two levels. Takers M on members N: each taker gains y a N E[phi F] (phi the choice, a the encounter rate) while each member is struck at
   a M phi(F). Takers last where N = (E[P2] + E[l2]) / (y a E[phi F]). Constant stores give Lotka-Volterra; the ledger closes with the part
   1 - y as heat.
4. One pool of heat and one sink: whatever the types, S - delta R = G(Tc) - G(Ts) at rest, one line in (R, Tc). Every type has its own curve
   R (1 - Tc/Th_i) = k_i and meets the line once, so in general one type stays, the one that meets it at the lowest R; which one can turn
   with the supply when Th differs.
5. Sink contacts of power m (Q = G (Tc^m - Ts^m)/m; radiation m = 4): members on a full table n = Q(Tc)/q at Tc = Th (1 - P/q).
6. A trace that changes the uptake is one more store y with dy/dt = w use - kappa y and c(F, y): the balance is the same with E[c(F, y)], and
   constant stores give wave L3-TF (C_L3_TRACE_FEEDBACK) with its supply S_c.
7. A heat store of negative heat capacity (bound by its own gravity) gets hotter as it loses: dF/dt = -(1 - Tc/T) q for both signs of C, but
   for C < 0 F has no floor and the store is never empty: it has no death of the first kind.

Where it fails: h, phi, X, y are inputs; well-mixed encounters; mean-zero noise; no learning or defence; takers do not compete except through N;
result 4 needs one pool, all heat eaten dumped in one sink. Stores of pairs, agreements and quantum parts are outside. Not UET-distinct.
"""

from __future__ import annotations

import importlib.util
import sys
from math import inf
from pathlib import Path

import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq, minimize_scalar

_spec = importlib.util.spec_from_file_location("uet_one_store", Path(__file__).with_name("uet_one_store.py"))
os1 = sys.modules.setdefault("uet_one_store", importlib.util.module_from_spec(_spec))
if not hasattr(os1, "operator"):
    _spec.loader.exec_module(os1)


# --- hits that depend on the store ----------------------------------------------------------------------------------
def operator(R, uptake, burn, noise, E, hit, part=inf, gain=1.0, n=200):
    """OS1 generator with hits at rate hit(F) that take `part` (a whole number of cells, or inf for all)."""
    A, x = os1.operator(R, uptake, burn, noise, E, gain=gain, n=n)
    h = hit(x)
    A -= np.diag(h)
    if np.isfinite(part):
        k = part / (E / n)
        if abs(k - round(k)) > 1e-9 or round(k) < 1:
            raise ValueError("part must be a whole number of cells")
        k = int(round(k))
        A[np.arange(n - k), np.arange(k, n)] += h[k:]
    return A, x


def taken(F, hit, part=inf):
    """Store lost to the outside per member and time, l(F)."""
    return hit(F) * np.minimum(F, part)


def shape(R, uptake, burn, noise, E, hit, part=inf, gain=1.0, n=200):
    A, x = operator(R, uptake, burn, noise, E, hit, part, gain, n)
    w, V = np.linalg.eig(A)
    i = w.real.argmax()
    p = np.abs(V[:, i].real)
    p /= p.sum()
    return w[i].real, dict(store=p @ x, uptake=p @ uptake(x), burn=p @ burn(x), taken=p @ taken(x, hit, part), hit=p @ hit(x), hitstore=p @ (hit(x) * x))


def balance(R, av, gain=1.0):
    return (gain * R * av["uptake"] - av["burn"] - av["taken"]) / av["store"]


def threshold(lo, hi, **spec):
    R = brentq(lambda R: shape(R, **spec)[0], lo, hi, xtol=1e-9)
    return R, shape(R, **spec)[1]


def threshold_from(av, gain=1.0):
    return (av["burn"] + av["taken"]) / (gain * av["uptake"])


# --- takers and taken -----------------------------------------------------------------------------------------------
def taker_needs(burn2, lost2, yield_, encounter, chosen_store):
    """Number of members at which takers hold steady; chosen_store = E[phi F]."""
    return (burn2 + lost2) / (yield_ * encounter * chosen_store)


def two_levels(N, M, R, S, delta, c, P1, F1, P2, F2, a, phi, y):
    """dN, dM, dR and the heat made, for constant stores F1 (members) and F2 (takers)."""
    struck = a * phi * N * M
    dN = (c * R - P1) * N / F1 - struck
    dM = (y * struck * F1 - P2 * M) / F2
    dR = S - delta * R - c * R * N
    return dN, dM, dR, P1 * N + P2 * M + (1 - y) * struck * F1


# --- one pool, one sink, any types ----------------------------------------------------------------------------------
def dump(Tc, Ts, G, m=1.0):
    return G * (Tc**m - Ts**m) / m


def sink_temperature(Q, Ts, G, m=1.0):
    return (m * Q / G + Ts**m) ** (1 / m)


def rest(S, delta, Th, k, G, Ts, m=1.0):
    """R and Tc where the type with threshold curve R (1 - Tc/Th) = k meets the supply line (nan if it cannot)."""
    f = lambda R: R * (1 - sink_temperature(S - delta * R, Ts, G, m) / Th) - k
    if f(S / delta) <= 0:
        return np.nan, np.nan
    R = brentq(f, 0.0, S / delta, xtol=1e-13)
    return R, sink_temperature(S - delta * R, Ts, G, m)


def compete(c, need, Th, S, delta, G, Ts, C, birth, t_end, m=1.0, n0=0.1):
    """Types with uptake c, need and source temperature Th each, on one pool and one sink; store per head 1."""
    c, need, Th = (np.asarray(v, float) for v in (c, need, Th))

    def rhs(t, y):
        n, R, Tc = np.maximum(y[:-2], 0), y[-2], y[-1]
        eat = c * R
        return np.concatenate([birth * n * ((1 - Tc / Th) * eat - need), [S - delta * R - eat @ n, (eat @ n - dump(Tc, Ts, G, m)) / C]])

    y = solve_ivp(rhs, (0, t_end), [n0] * len(c) + [S / delta / 2, Ts], method="LSODA", rtol=1e-9, atol=1e-12).y[:, -1]
    return y[:-2], y[-2], y[-1]


def crowd(q, need, G, Th, Ts, m=1.0):
    Tc = Th * (1 - need / q)
    return dump(Tc, Ts, G, m) / q, Tc


def crowd_most(need, G, Th, Ts, m=1.0):
    r = minimize_scalar(lambda Tc: -dump(Tc, Ts, G, m) * (1 - Tc / Th) / need, bounds=(Ts, Th), method="bounded", options={"xatol": 1e-11 * Th})
    return need / (1 - r.x / Th), -r.fun


# --- a trace that changes the uptake --------------------------------------------------------------------------------
def with_trace(n, R, y, S, delta, a0, beta, d, F, w, kappa):
    """Constant stores F: dn, dR, dy with uptake a0 F (1 + beta y) per member and trace written at w per unit eaten."""
    n, a0, beta, d, F = (np.asarray(v, float) for v in (n, a0, beta, d, F))
    eat = a0 * F * (1 + beta * y) * R * n
    return (eat - d * F * n) / F, S - delta * R - eat.sum(), w * eat.sum() - kappa * y


# --- stores that heat as they lose ----------------------------------------------------------------------------------
def cool(T, q, C, Tc):
    """dT/dt and dF/dt of a heat store that gives off heat q."""
    return -q / C, -(1 - Tc / T) * q
