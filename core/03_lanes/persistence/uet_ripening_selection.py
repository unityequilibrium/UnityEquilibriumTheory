"""Wave RP1 (topics 0.11 and 0.25): when do stores that live on one pool last together, and when does one take all?

Question (topic 0.11: how order and phases appear; author 2026-11-17: without shared behaviour a lone thing burns itself
out; AUTHOR_PROPOSITION items 4 and 5). Wave SC1 (store closure) found a threshold R* = P / c that does not depend on the store.
That holds for one burn and one uptake. If burn P(e) and uptake c(e) depend on the store e, which way does selection go when
nothing is born? Droplets in a supersaturated solution are the physical example.

Field (it has answered the example): Lifshitz-Slyozov-Wagner ripening, mean size ~ t^(1/3) (Sun et al. 2018, PMC6298984, introduction read; constant 4/9
from memory, here recomputed); growth laws from the balance of energy and dissipation (Bray and Rutenberg 1994, cond-mat/9303011,
abstract); ripening stops when the total grows (Vollmer, Papke and Rohloff 2014, 1403.2661, abstract). In animals R*(e) is the
maintenance or critical resource density: its slope with size decides whether juveniles or adults win (Persson et al. 1998; van der Meer
2016, PMC4941605, passages), and selection in a model drives the two exponents to be equal, against the data (Hin and de Roos 2019,
PMC6472492, abstract). Gain if it only matches: one criterion for cells, droplets and holes, in the layer-3 words.

Store closure: de_i/dt = c(e_i) R - P(e_i), gone at e = 0, no births. R*(e) = P(e) / c(e).

Results [AI derivation; checked in core/05_tests/physics/test_ripening_selection.py]
1. Closed pool, N equal stores at R = R*(e): a small difference x between two stores obeys dx/dt = -c(e) R*'(e) x. So they last
   together if and only if R*(e) rises with e (a bigger store needs a richer pool). If it falls, the larger takes from the
   smaller without any birth: exclusion by growth. If it is flat (SC1) differences neither grow nor shrink. For
   power laws P ~ e^p, c ~ e^q: together for p > q, take-all for p < q.
2. Droplets. In LSW units dr/dt = (R - 1/r)/r, so with e = 4 pi r^3 / 3, c = 4 pi r, P = 4 pi: R* = 1/r falls with the store (the
   capillary price of a small body). Take-all: the number falls as 1/t and the cube of the mean radius
   grows as (4/9) t, the constant being the double root that lets the largest bodies neither escape nor vanish.
3. One ledger. With surface energy F = sum 2 pi r^2 the burn is P_tot = sum 4 pi r (R - 1/r)^2 = -dF/dt exactly. The population life
   F / P_tot tends to 3 t: what is left always lasts in proportion to its age, unlike the fixed F / P of an exponential.
4. Holes. A black hole in a bath: R* = its temperature ~ 1/M falls with the store: take-all, the negative heat capacity found in
   C_L3_BLACK_HOLE_DIVIDER. A body with C > 0 is the stable case. The sign of dR*/de is the sign of the heat capacity for a hot body.

What it gives for the author's statement: sharing lasts where more store costs more pool. Where a bigger store makes living
cheaper, the pool ends up in one place whatever the parts do. Whether firms or cities have p > q or p < q is a
measurement, not done here; for animals the field has asked and measured it.

Where it fails: a fast common pool without space or neighbours; no births (SC1 and the registered model have them); dilute
droplets; no noise. Reading droplets and holes as layer-3 stores: AI. Not UET-distinct.
"""

from __future__ import annotations

from math import pi

import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq


def threshold(e, burn, uptake):
    return burn(e) / uptake(e)


def difference_rate(e: float, burn, uptake, h: float = 1e-5) -> float:
    """Growth rate of a small difference between two stores at R = R*(e): -c(e) dR*/de."""
    return -uptake(e) * (threshold(e * (1 + h), burn, uptake) - threshold(e * (1 - h), burn, uptake)) / (2 * h * e)


def two_stores(e0, burn, uptake, t_end: float, pool_rate: float = 50.0):
    """Two stores and a pool with fixed total: de_i/dt = c R - P (0 once empty), dR/dt = pool_rate * sum(P - c R)."""
    def rhs(t, y):
        out = np.zeros(3)
        for i in range(2):
            if y[i] > 1e-9:
                out[i] = uptake(y[i]) * y[2] - burn(y[i])
        out[2] = -pool_rate * (out[0] + out[1])
        return out
    r0 = sum(burn(x) for x in e0) / sum(uptake(x) for x in e0)
    return solve_ivp(rhs, (0, t_end), [*e0, r0], method="LSODA", rtol=1e-10, atol=1e-12)


def ripen(radii, t_end: float, n_out: int = 60):
    """Droplets in LSW units with the total volume kept: R = sum 1 / sum r. Returns (t, number, mean r^3, F, P)."""
    r = np.sort(np.array(radii, dtype=float))
    t, rows = 0.0, []
    marks = np.geomspace(t_end / 1e3, t_end, n_out)
    k = 0
    while k < n_out:
        pool = len(r) / r.sum()
        v3 = 3 * (pool * r - 1)  # d(r^3)/dt
        shrink = v3 < 0
        dt = 0.05 * r[0] ** 3 / 3 if shrink[0] else 0.01 * r.mean() ** 3
        dt = max(dt, 2e-4 * r.mean() ** 3)
        dt = min(dt, marks[k] - t)
        mid = np.cbrt(np.maximum(r**3 + 0.5 * dt * v3, 1e-30))
        pool = len(r) / mid.sum()
        c = r**3 + dt * 3 * (pool * mid - 1)
        c = c[c > 1e-6 * r.mean() ** 3]
        c *= (r**3).sum() / c.sum()  # volume of vanished remnants goes back to the pool
        r = np.sort(np.cbrt(c))
        t += dt
        if t >= marks[k] * (1 - 1e-12):
            rows.append((t, len(r), float((r**3).mean()), surface_energy(r), burn_power(r), float(r.mean())))
            k += 1
    return np.array(rows), r


def surface_energy(r):
    return float(np.sum(2 * pi * np.asarray(r) ** 2))


def burn_power(r):
    r = np.asarray(r)
    pool = len(r) / r.sum()
    return float(np.sum(4 * pi * r * (pool - 1 / r) ** 2))


def lsw_rate_constant() -> float:
    """K in r_c^3 = K t. With x = r / r_c, d x^3 / d ln t = (3/K)(x - 1) - x^3; its largest value over x must be zero (a
    positive one lets the largest bodies run away, a negative one makes everything vanish)."""
    def top(k):
        x = np.sqrt(1 / k)  # maximum of (3/k)(x - 1) - x^3
        return 3 / k * (x - 1) - x**3
    return float(brentq(top, 0.1, 0.9, xtol=1e-14))


def lsw_radii(n: int):
    """Radii (mean radius 1) at the n mid-quantiles of the steady Lifshitz-Slyozov-Wagner size distribution."""
    x = np.linspace(0, 1.5, 400002)[1:-1]
    g = 4 / 9 * x**2 * (3 / (3 + x)) ** (7 / 3) * (1.5 / (1.5 - x)) ** (11 / 3) * np.exp(-x / (1.5 - x))
    c = np.cumsum(g)
    return np.interp((np.arange(n) + 0.5) / n, c / c[-1], x)


def hawking_threshold(mass: float) -> float:
    return 1 / (8 * pi * mass)
