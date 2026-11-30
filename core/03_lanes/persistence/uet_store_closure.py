"""Wave SC1 (layer 3; topics 0.22 and 0.25): which layer-3 results survive when a structure lives on its own store?

Question (AUTHOR_PROPOSITION items 4 and 5: a system that manages its resource well lasts; wave LT1 found that the
registered "capture makes a birth" closure does not describe starving cells). Replace it by a store closure: every
structure holds a store e, de/dt = c R - P, dies when e reaches 0 and divides into two halves when e reaches E. What is
left of R* and of "a long life wins", and what does the size of the store buy?

Field: stored-nutrient competition (Grover 2011, Revilla and Weissing 2008, abstracts), "Advantage of storage in a
fluctuating environment" (Kooi and Troost 2006, abstract), survival with reserves (Muller and Nisbet 2000, abstract), the
ratio of growth to death rate as fitness under feast and famine (Himeoka and Mitarai 2019, arXiv 1910.05673, abstract),
death rate P/F in starvation (Schink et al. 2019). These models fit a species each; gain if the results only match: the
answers below need no growth or death law beyond the energy balance, and say when the registered closure is enough.

P burn, c uptake per unit pool R, v = c R - P, E division store, e_bar mean store per structure. The registered model is
dn/dt = (a R - P/F) n with a draw F per birth, so c = a F and its threshold is R* = P / (a F) = P / c.

Results [AI derivation; checked in core/05_tests/physics/test_store_closure.py]
1. Threshold. The total store obeys d(n e_bar)/dt = v n, because division conserves store and death at e = 0 removes none.
   So a steady population needs v = 0: R* = P / c for every E, every division rule that conserves store and every noise
   in the uptake. The registered R* survives; the size of the store does not enter it. A longer life tau = F / P bought by
   a larger store gives no advantage under steady supply; a lower burn or a better uptake does.
2. Loss from outside. Structures removed at a rate mu take their store with them: R* = (P + mu e_bar) / c, and for the
   division rule above e_bar = E / (2 ln 2). Where losses come from outside, a larger store is a cost. The registered
   model gives (P + mu F) / c, the same with F = e_bar.
3. Starvation. A population grown steadily has the store distribution n(x) ~ 2^(-2x/E) on [E/2, E]. Without supply the survivors are
       S(T) = 1 for P T < E/2,    S(T) = 2^(2 - 2 P T / E) - 1 for E/2 < P T < E,    0 after E / P,
   against exp(-P T / F) of the registered model. Nobody dies for half of the full life, then all die in the other half.
4. Feast and famine. Supply on for Tf (gain G = v Tf per structure), off for T. If E >= 2 P T and the cycle is in surplus
   (D = G - P T > 0) nobody dies and the growth per cycle is 2 ln 2 D / E: only the average matters. If E <= P T everyone
   dies. Between them the deaths of a deterministic population fall on a fixed part of the division cycle, so unless the
   cycle locks to it every lineage is hit in the end; with noise sigma in the uptake (checked numerically) the best store is
       about 2 P T when the surplus is small (2.0 to 2.5 for D = 0.5 P T), 1.3 to 1.7 P T for D = 2 P T, and close to P T
       when the feast is rich (D = 8 P T).
   So the store that pays is one to two times the burn over the gap: scarce places need the larger one. Noise moves it up.
5. What decides who lasts: steady supply, the lowest P / c; gaps, the store against the gap; outside loss, a small store.
   "Manages its resource well" is not one number.

Where it fails: deterministic uptake and equal division in 3 and 4 (gaps of one length, though real gaps are spread); burn independent of the store; no ash sharing (LT1 covers it); c, P, E are inputs. The store closure with division is an AI choice.
Not UET-distinct.
"""

from __future__ import annotations

from math import exp, log

import numpy as np
from scipy.linalg import expm

LN2 = log(2.0)


def threshold(burn: float, uptake: float, loss: float = 0.0, mean_store: float = 0.0) -> float:
    return (burn + loss * mean_store) / uptake


def mean_store(division_store: float) -> float:
    return division_store / (2.0 * LN2)


def steady_density(x, division_store: float):
    """Store distribution of a steadily growing deterministic population, on [E/2, E]."""
    x, e = np.asarray(x, dtype=float), division_store
    return np.where((x >= e / 2) & (x <= e), (2 * LN2 / (e / 2)) * 2.0 ** (-(2 * x / e - 1)), 0.0)


def survival(t: float, burn: float, division_store: float) -> float:
    u = 2 * burn * t / division_store - 1
    return 1.0 if u <= 0 else (2.0 ** (1 - u) - 1 if u < 1 else 0.0)


def survival_registered(t: float, burn: float, store: float) -> float:
    return exp(-burn * t / store)


def store_operator(v: float, diff: float, division_store: float, n: int) -> np.ndarray:
    """Generator of the store density with drift v and diffusion diff, absorbed at 0, dividing at E into two at E/2
    (conservative finite volumes with exponential fitting; nodes 1..n-1, n even)."""
    h = division_store / n
    w = v * h / diff
    bern = lambda z: 1.0 if abs(z) < 1e-12 else z / np.expm1(z)  # noqa: E731
    up, down = diff / h**2 * bern(-w), diff / h**2 * bern(w)
    m = np.zeros((n - 1, n - 1))
    idx = np.arange(n - 1)
    m[idx, idx] = -(up + down)
    m[idx[1:], idx[:-1]] = up
    m[idx[:-1], idx[1:]] = down
    m[n // 2 - 1, n - 2] += 2 * up
    return m


def growth_rate_noise(v: float, diff: float, division_store: float, n: int = 400) -> float:
    return float(np.max(np.linalg.eigvals(store_operator(v, diff, division_store, n)).real))


def cycle_growth(division_store: float, famine_burn: float, feast_gain: float, sigma: float, n: int = 240) -> float:
    """Log growth per cycle: a feast of unit length (mean gain, standard deviation sigma), then a famine that takes
    famine_burn from every store."""
    feast = expm(store_operator(feast_gain, sigma**2 / 2, division_store, n))
    k = famine_burn * n / division_store
    k0, part = int(k), k - int(k)
    famine = np.zeros_like(feast)
    for shift, weight in ((k0, 1 - part), (k0 + 1, part)):
        if shift < n - 1:
            famine += weight * np.eye(n - 1, k=shift)
    top = float(np.max(np.abs(np.linalg.eigvals(famine @ feast))))
    return log(top) if top > 0 else -np.inf


def cycle_no_death(division_store: float, famine_burn: float, feast_gain: float, cells: int, cycles: int, rng) -> tuple[float, int]:
    """Individual structures without noise: (log growth per cycle, deaths). Numbers are weighted, not multiplied."""
    u = rng.random(cells)
    e = division_store / 2 * (1 - np.log2(1 - u / 2))  # drawn from steady_density
    logw, deaths = np.zeros(cells), 0
    for _ in range(cycles):
        e = e - famine_burn
        dead = e <= 0
        deaths += int(dead.sum())
        e, logw = e[~dead], logw[~dead]
        e = e + feast_gain
        while np.any(e >= division_store):
            over = e >= division_store
            e = np.where(over, division_store / 2 + (e - division_store), e)
            logw = logw + LN2 * over
    return float(np.log(np.mean(np.exp(logw - logw.max()))) + logw.max()) / cycles if len(e) else -np.inf, deaths
