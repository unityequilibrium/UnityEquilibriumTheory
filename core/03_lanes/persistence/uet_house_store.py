"""Wave HS1 (topic 0.14, step R2 of core/MAIN_LOGIC_DRAFT.md): an occupant that lives on a house which is itself a store.

Question (author: every system sits inside a larger system; everything decays, so why are we not dead yet; balance is a range).
In the registered layer 3 the resource has a fixed supply and the house never dies. Here the house is a layer-3 store of its own:
intake S, burn P, so it can spare g = S - P; it starts with F, dies when the store is empty (store closure, wave SC1) or at a random
age D of its own with mean 1/b. Occupants draw C in total. What draw takes most, when do rivals leave the house standing, and what
does old information about the house cost?

Field (it has answered the neighbouring questions). Virulence and transmission: Anderson and May (through Jensen et al. 2006 and Kennedy
2023, passages); a saturating trade-off derived from inside the host: Alizon and van Baalen 2005 (title and abstract); host reserves eaten
by the parasite: Hall et al. 2007, 2009 (abstracts; the full text could not be opened, so whether the host dies of an empty reserve there
is not known to us). Kill earlier when the host dies more often: Ebert and Weisser 1997 (abstract). Liquidate or keep a stock: Clark
1973 (abstract; from memory its logistic case has a factor two as well). Rivals on one stock: Tarui et al. 2008, Cooperation in the commons
(read through questions on the page), fewer and more patient players cooperate more easily. Noise: de Finetti's dividend problem, barrier
strategy (Loeffen 2008, 0811.1862, abstract). Lagged information: Johnson et al. 2016 (PMC4912162, passages), condition on the last state
and the last action. Gain if it only matches: one number for parasites, harvests and firms in the layer-3 words.

Results [AI derivation; checked in core/05_tests/physics/test_house_store.py]
1. No surplus (g <= 0): a fixed draw c takes the share c / (P + c) of the store. It saturates but never turns down, also with random
   house death (the slope is proportional to e^x - 1 - x c/(P+c) >= 0). With concave use c^a the best draw is c = P a/(1-a), a
   multiple of the house's own burn.
2. Surplus, one occupant, fixed draw C = g + F/T: total taken Y = (g + F/T) E[min(D, T)]. For any house life with hazard h0 at
   birth, Y = F + T (g - h0 F/2) + O(T^2): taking everything at once is beaten by a slower draw if and only if
   gam = g/(h0 F) > 1/2 (locally). With no risk at birth a slower draw always wins. The half comes from the risk, not from the store.
3. Constant hazard b: with u = b T, Y/F = (1/u + gam)(1 - e^-u) and the best draw obeys e^u = 1 + u + gam u^2 (gam > 1/2).
4. n rivals with fixed draws: nobody gains by changing alone where n (e^u - 1) = u + gam u^2. That needs gam above
   gam_n = min_u [n (e^u - 1) - u]/u^2 (1/2, 2.388, 3.962, 7.069 for n = 1, 2, 3, 5), gam_n / n rising towards 1.54 =
   min_u (e^u - 1)/u^2. Above it there are two such points for n > 1: the slow one (larger u) holds when all shift a little; at the fast one
   (smaller u) each gain from a common shift points away from it, so from there all end at taking everything, or go to the slow one.
5. Ceiling: for any rule, total taken <= F + g D on every path, so Y <= F (1 + gam); an occupant that sees the store and its own draws
   reaches it as closely as it likes (eat down to a sliver, then live on g).
6. Old information. A house that can be calculated costs nothing: E(t) = E(t - tau) + g tau - own draws. An occupant that takes the old
   value for the present one and draws M while it sees more than a overshoots by exactly (M - g) tau: the house dies if that exceeds a.
   With noise s the estimate has variance s^2 tau that no book-keeping removes.
7. Noise without delay is de Finetti's problem: best barrier a* = 2/(t1 + t2) ln(t2/t1), value tending to F + g/b as s -> 0.

Where it fails: fixed draws in 1 to 4, constant g and b, death at once at zero, one house (no new houses, no moving, no births of occupants),
noise independent of the store. Mapping to parasites, firms or harvests: AI, not tested. Not UET-distinct.
"""

from __future__ import annotations

from math import exp, expm1, log, sqrt

import numpy as np
from scipy.optimize import brentq, minimize_scalar


def take_no_surplus(store: float, burn: float, draw: float, hazard: float = 0.0) -> float:
    """Total taken by a fixed draw from a house that burns `burn` and gets nothing in."""
    life = store / (burn + draw)
    return draw * (life if hazard == 0.0 else -expm1(-hazard * life) / hazard)


def best_draw_concave(burn: float, a: float) -> float:
    return burn * a / (1 - a)


def take_fixed(store: float, surplus: float, time_to_empty: float, mean_min) -> float:
    """Total taken when the draw empties the store in T: draw = g + F/T; mean_min(T) = E[min(D, T)]."""
    return (surplus + store / time_to_empty) * mean_min(time_to_empty)


def take_scaled(u: float, gam: float) -> float:
    """Y / F for constant hazard, u = b T."""
    return (1 / u + gam) * -expm1(-u)


def small(u: float, n: float) -> float:
    """[n (e^u - 1) - u] / u^2, with the series for n = 1 near u = 0."""
    return 0.5 + u / 6 + u * u / 24 if n == 1 and u < 1e-4 else (n * expm1(u) - u) / u**2


def threshold(n: int) -> tuple[float, float]:
    """Least surplus number gam with a rest point for n rivals, and its u."""
    if n == 1:
        return 0.5, 0.0
    r = minimize_scalar(lambda u: small(u, n), bounds=(1e-3, 30), method="bounded", options={"xatol": 1e-12})
    return float(r.fun), float(r.x)


def rest_point(n: int, gam: float) -> float:
    """u of the slow rest point of n rivals (best u for n = 1); 0 means everything is taken at once."""
    g0, u0 = threshold(n)
    return 0.0 if gam <= g0 else brentq(lambda u: small(u, n) - gam, max(u0, 1e-9), 80.0, xtol=1e-14)


def fast_point(n: int, gam: float) -> float:
    """u of the other point where nobody gains by changing alone (n > 1, gam above the threshold)."""
    return brentq(lambda u: small(u, n) - gam, 1e-9, threshold(n)[1], xtol=1e-14)


def pull(u: float, n: int, gam: float) -> float:
    """Sign of one rival's gain from drawing a little faster when all n draw so that b T = u."""
    return n * expm1(u) - u - gam * u**2


def ceiling(store: float, surplus: float, hazard: float) -> float:
    return store + surplus / hazard


def take_path(draws, store: float, surplus: float, life: float, dt: float) -> float:
    """Total taken by a rule draws(t, E) on one house that lives `life` unless emptied (a draw cannot exceed what is there)."""
    e, t, got = store, 0.0, 0.0
    while t < life:
        step = min(dt, life - t)
        take = min(draws(t, e) * step, e + surplus * step)
        e, got, t = e + surplus * step - take, got + take, t + step
        if e <= 1e-12 * store:
            break
    return got


def roots(surplus: float, noise: float, hazard: float) -> tuple[float, float]:
    q = sqrt(surplus**2 + 2 * hazard * noise**2)
    return (q - surplus) / noise**2, (q + surplus) / noise**2


def barrier_value(store: float, barrier: float, surplus: float, noise: float, hazard: float) -> float:
    """Expected total taken when everything above the barrier is drawn (noise in the store, no delay)."""
    t1, t2 = roots(surplus, noise, hazard)
    f = lambda x: exp(t1 * x) - exp(-t2 * x)
    slope = t1 * exp(t1 * barrier) + t2 * exp(-t2 * barrier)
    return f(store) / slope if store <= barrier else f(barrier) / slope + store - barrier


def best_barrier(surplus: float, noise: float, hazard: float) -> float:
    t1, t2 = roots(surplus, noise, hazard)
    return 2 / (t1 + t2) * log(t2 / t1)


def fixed_draw_noise(store: float, draw: float, surplus: float, noise: float, hazard: float) -> float:
    m = surplus - draw
    return draw * -expm1(-store * (m + sqrt(m**2 + 2 * hazard * noise**2)) / noise**2) / hazard


def naive_lowest(store: float, surplus: float, top: float, seen_above: float, tau: float) -> float:
    """Lowest store of an occupant that draws `top` while the value of time t - tau exceeds `seen_above` (first descent, no noise)."""
    return seen_above - (top - surplus) * tau if store > seen_above else store


def estimate(seen: float, surplus: float, tau: float, own_draws: float) -> float:
    """The store now from the value tau ago and the draws made since."""
    return seen + surplus * tau - own_draws


def delayed_run(store, surplus, top, barrier, tau, t_end, dt, correct, kick=None):
    """House without random death seen tau late; the occupant draws `top` while its value of the store exceeds `barrier`.
    correct: use estimate(); kick: noise increments per step. Returns (store, value used, drawn rate) arrays; the store is absorbed at 0."""
    n, k = int(round(t_end / dt)), int(round(tau / dt))
    e, used, rate = np.empty(n + 1), np.empty(n + 1), np.zeros(n + 1)
    e[0], book = store, np.zeros(n + 1)
    for i in range(n + 1):
        seen = e[max(i - k, 0)]
        used[i] = estimate(seen, surplus, min(i, k) * dt, book[i] - book[max(i - k, 0)]) if correct else seen
        rate[i] = top if used[i] > barrier and e[i] > 0 else 0.0
        if i < n:
            book[i + 1] = book[i] + rate[i] * dt
            e[i + 1] = max(e[i] + (surplus - rate[i]) * dt + (0.0 if kick is None else kick[i]), 0.0) if e[i] > 0 else 0.0
    return e, used, rate
