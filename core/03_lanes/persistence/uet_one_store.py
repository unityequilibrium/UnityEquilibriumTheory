"""Wave OS1 (topic 0.14, steps R3F and R3G of core/MAIN_LOGIC_DRAFT.md): one store equation, and one threshold for food and sink.

Question (author: everything decays, so why are we not dead yet; every system sits inside a larger one; the same law seen from different
views): the layer-3 waves each wrote a store law of their own. Is there one law they are cases of, and what follows from it that none of
them has?

Law [AI composition]. A system holds a store F (free energy against the place its waste goes, at Tc):
    dF = [ e c(F) R - P(F) + sum_j (T_ji - T_ij) + g - draw ] dt + s dW - (S - S0) dTc,      e = 1 - Tc/Th.
It is gone when F = 0 (emptied) or at rate h (hit from outside); it divides its store at E. R is what the house offers as heat at Th (for a
table of work e = 1); T_ij passes between systems. The house obeys the same law one level up; the sink is a system too:
    C dTc/dt = heat dumped - G (Tc - Ts).

Field. Structured populations with an individual state (de Roos, Metz, Diekmann), energy budgets (DEB; van der Meer 2016), starvation and
recovery (Yeakel et al. 2018): the law is a simple case of these (abstracts and search passages only). Sharing food lowers variance (Poethke
and Liebig 2008). Endotherms limited by heat disposal (Speakman and Krol 2010, abstract). Work burnt inside an engine: Kleidon (2410.10213,
passages); whether internal dissipation lets own use pass the Carnot limit is disputed for storms (Makarieva et al. 1010.5753, passages,
against Bister and Emanuel 1998); here only the steady energy and entropy balance of a flow is used. Gain if it only matches: results of one
topic can be used in another, and the conditions of the earlier closures become visible.

Results [AI derivation; checked in core/05_tests/physics/test_one_store.py]
1. One threshold. What passes between members, division, noise of zero mean and death at zero leave the total store alone, so in a steady
   shape, with growth rate lam,
       lam E[F] = e R E[c] - E[P] - h E[F],   and a steady population needs   e R = (E[P] + h E[F]) / E[c]   (Tc steady).
   Food and sink enter as one product R (1 - Tc/Th): with one Th the lowest (E[P] + h E[F])/E[c] wins whichever limits.
2. Earlier closures. All loss by hits (P = 0, h = 1/tau) is the registered layer 3 with a = c/E[F]; all loss by burn is wave SC1. Constant
   burn and uptake: the threshold does not depend on noise, division rule or sharing. With burn F^m sharing (linear, towards the mean) lowers
   it in the case m = 2 and raises it in the case m = 1/2 (numbers for one set of values, not a theorem).
3. Sharing and eating. Equal constant burn, no intake, no outside loss: the sum of the lives is total store / burn whatever passes between.
   Parts that share at k act as one store when k F/P is large; seen over T the number of systems is the number of exchange modes slower than 1/T.
4. Full table, one sink: n = G [Th (1 - P/q) - Ts]/q for members that take q and need P; most at q = 2 P Th/(Th - Ts), n = G (Th - Ts)^2/(4 Th P).
5. Work for own upkeep is dumped in the same sink, so it is not the exported work of waves D1 and D2. Largest steady own use with conductances
   Kh, Kc: max J (Th - Tc - J/K)/(Th - J/Kh) burnt at the cold end, denominator Tc + J/Kc at the hot end. For Kh large the cold end gives
   (1 + sqrt(Tc/Th))^2/4 of the exported ceiling, the hot end the same as exported.
6. N structures in a row, each burning what it makes and handing the heat on: at given heat J their own use adds to J N (1 - (TN/T0)^(1/N)),
   towards J ln(T0/TN), more than the exported J (1 - TN/T0); entropy production is the same J (1/TN - 1/T0). Each hand-off costs its contact
   drop, so there is a best N.
7. A heat store that does nothing loses (S - S0) dTc when its sink warms; a work store loses nothing.

Where it fails: c, P, h, E, k are inputs (no constants are fixed); linear exchange; one Th; linear sink contact; positive heat capacity;
radiation, black holes, waste that is not heat, stores of pairs, choosing agents and the distance of wave EQ1 (which does not extend to
individual stores in step) are outside. Scope of C_L3_ENTROPY_DIVIDER and C_L3_ENTROPY_CHAIN: exported work. Not UET-distinct.
"""

from __future__ import annotations

from math import inf, log, sqrt

import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq, minimize_scalar

ONE = lambda e: np.ones_like(np.asarray(e, float))


# --- the law, without noise -------------------------------------------------------------------------------------
def flow(F, R, uptake, burn, share=0.0, inflow=0.0, draw=0.0, gain=1.0, sink_rate=0.0, entropy=lambda F: 0.0):
    """dF/dt of every member; `gain` = 1 - Tc/Th, `sink_rate` = dTc/dt, `entropy` = S - S0 of the store."""
    F = np.asarray(F, float)
    return gain * uptake(F) * R - burn(F) + share * (F.mean() - F) + inflow - draw - entropy(F) * sink_rate


def deaths(F, burn, share):
    """Death times (store empty) of members that burn at the constant rate `burn` and share at `share`; share < 0 is eating (a flow to
    the larger). The dead leave the exchange; nobody gives what it does not have. Exact between events."""
    F, t, out = np.array(F, float), 0.0, np.full(len(F), np.nan)
    alive = np.ones(len(F), bool)
    while alive.any():
        f = F[alive]
        m, d = f.mean(), f - f.mean()
        low = lambda x: (m - burn * x + d * np.exp(-share * x)).min()
        hi = m / burn
        x = brentq(low, 0.0, hi, xtol=1e-14) if low(hi) < 0 else hi
        f = m - burn * x + d * np.exp(-share * x)
        t += x
        idx = np.where(alive)[0]
        gone = f <= 1e-9 * max(F.max(), 1e-300) + 1e-12
        out[idx[gone]] = t
        F[idx], alive[idx[gone]] = np.maximum(f, 0.0), False
    return out


def slow_modes(K, T):
    """Number of systems seen over a time T: exchange modes slower than 1/T (K symmetric exchange rates)."""
    return int((np.linalg.eigvalsh(np.diag(K.sum(1)) - K) * T < 1).sum())


# --- the population: members with a store in [0, E] ---------------------------------------------------------------
def operator(R, uptake, burn, noise, E, hit=0.0, share=0.0, mean=0.0, gain=1.0, n=200):
    """Generator of the store density: drift, noise, death at 0, hits, division at E into two halves. n even."""
    dx = E / n
    x, face = (np.arange(n) + 0.5) * dx, np.arange(n + 1) * dx
    v = gain * uptake(face) * R - burn(face) + share * (mean - face)
    D = noise**2 / 2
    A = np.zeros((n, n))
    for i in range(1, n):  # flux through face i, to the right: v (n_{i-1} + n_i)/2 - D (n_i - n_{i-1})/dx
        l, r = v[i] / 2 + D / dx, v[i] / 2 - D / dx
        A[i - 1, i - 1] -= l / dx
        A[i - 1, i] -= r / dx
        A[i, i - 1] += l / dx
        A[i, i] += r / dx
    A[0, 0] -= 2 * D / dx**2  # emptied
    out = 2 * D / dx**2
    A[n - 1, n - 1] -= out  # divided
    A[n // 2 - 1, n - 1] += out
    A[n // 2, n - 1] += out
    return A - hit * np.eye(n), x


def shape(R, uptake, burn, noise, E, hit=0.0, share=0.0, gain=1.0, n=200):
    """Growth rate and averages (E[F], E[c], E[P]) of the steady shape; with sharing the mean is found self-consistently."""
    mean = E / 2
    for _ in range(200):
        A, x = operator(R, uptake, burn, noise, E, hit, share, mean, gain, n)
        w, V = np.linalg.eig(A)
        i = w.real.argmax()
        p = np.abs(V[:, i].real)
        p /= p.sum()
        new = p @ x
        if share == 0.0 or abs(new - mean) < 1e-11:
            break
        mean = new
    return w[i].real, dict(store=p @ x, uptake=p @ uptake(x), burn=p @ burn(x))


def balance(R, av, hit=0.0, gain=1.0):
    """Growth rate that the store balance gives from the averages (result 1)."""
    return (gain * R * av["uptake"] - av["burn"]) / av["store"] - hit


def threshold(lo, hi, **spec):
    """Steady R (growth rate zero) and the averages there."""
    R = brentq(lambda R: shape(R, **spec)[0], lo, hi, xtol=1e-9)
    return R, shape(R, **spec)[1]


def threshold_from(av, hit=0.0, gain=1.0):
    return (av["burn"] + hit * av["store"]) / (gain * av["uptake"])


# --- the sink ---------------------------------------------------------------------------------------------------
def gain(Tc, Th):
    return 1 - Tc / Th


def crowd(q, need, G, Th, Ts):
    """Members on a full table that take q of heat and need `need`: steady number and sink temperature."""
    Tc = Th * (1 - need / q)
    return G * (Tc - Ts) / q, Tc


def crowd_most(need, G, Th, Ts):
    return 2 * need * Th / (Th - Ts), G * (Th - Ts) ** 2 / (4 * Th * need)


def rivals(c, need, S, delta, G, Th, Ts, C, birth, t_end, n0=0.1):
    """Types on one pool of heat and one sink (store per head 1); returns numbers, R, Tc."""
    c, need = np.asarray(c, float), np.asarray(need, float)

    def rhs(t, y):
        n, R, Tc = np.maximum(y[:-2], 0), y[-2], y[-1]
        eat = c * R
        return np.concatenate([birth * n * (gain(Tc, Th) * eat - need), [S - delta * R - eat @ n, (eat @ n - G * (Tc - Ts)) / C]])

    y = solve_ivp(rhs, (0, t_end), [n0] * len(c) + [S / delta / 2, Ts], method="LSODA", rtol=1e-9, atol=1e-12).y[:, -1]
    return y[:-2], y[-2], y[-1]


def own_use(J, Th, Tc, Kh, Kc, where):
    """Work for own upkeep at heat J through both contacts, burnt inside at the cold or the hot end of the engine."""
    a, b = Th - J / Kh, Tc + J / Kc
    return J * (a - b) / (a if where == "cold" else b)


def own_ceiling(Th, Tc, Kh, Kc, where):
    top = (Th - Tc) / (1 / Kh + 1 / Kc)
    r = minimize_scalar(lambda J: -own_use(J, Th, Tc, Kh, Kc, where), bounds=(0, top), method="bounded", options={"xatol": 1e-13 * top})
    return -r.fun, r.x


def row(J, N, T0, TN, drop):
    """Largest total own use of N structures in a row at heat J with a contact drop before and after each: (total, hot ends, cold ends).
    Best cold ends obey b_{k+1} = a_{k+1}^2 / a_k with a_{k+1} = b_k - 2 drop."""
    a1 = T0 - drop
    if a1 - (TN + drop) - 2 * drop * (N - 1) <= 0:
        return 0.0, [], []

    def ends(b1):
        a, b = [a1], [b1]
        for _ in range(N - 1):
            a.append(b[-1] - 2 * drop)
            b.append(a[-1] ** 2 / a[-2])
        return a, b

    def f(b1):
        a, b = ends(b1)
        return b[-1] - (TN + drop) if min(a) > 0 and min(b) > 0 else -1.0

    if N > 1 and f(a1) < 0:  # too little room: the first does best by making nothing
        tot, a, b = row(J, N - 1, T0 - 2 * drop, TN, drop)
        return tot, [a1, *a], [a1, *b]
    b1 = brentq(f, TN + drop, a1, xtol=1e-12) if N > 1 else TN + drop
    a, b = ends(b1)
    return J * sum(1 - y / x for x, y in zip(a, b)), a, b


def row_limit(J, N, T0, TN):
    return J * (log(T0 / TN) if N == inf else N * (1 - (TN / T0) ** (1 / N)))


def heat_store(C, T, Tc):
    """Free energy and S - S0 of a heat store of capacity C at T against a sink at Tc."""
    return C * ((T - Tc) - Tc * log(T / Tc)), C * log(T / Tc)
