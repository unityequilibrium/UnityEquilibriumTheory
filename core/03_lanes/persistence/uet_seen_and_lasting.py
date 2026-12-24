"""Wave VL1 (core, statements 3, 5 and 6 of core/UET_THEORY.md): does what we see still mislead when a system is fed?

Question (author, chat 2026-12-21: 'join the two fields'). Persistence selection reads the systems we see as those that lasted
(Lenton et al. 2021: "Plausibly the winners we see have out-persisted other systems"). Detection bias says what is seen first is
loud and short-lived (Kipping 2025, 2512.09970), but gives every system one budget of energy to spend. The store law has intake and
outside hits. What does being seen say about being many, and about lasting, then?

Physics first. On one budget, burning fast means dying soon, so the bright are the short-lived. A fed system is refilled: burning more
does not shorten its life, the hits from outside set it. But a given food supply feeds fewer big burners. So brightness should still
mislead about how many there are, and stop saying anything about how long they last.

Setting. A type is born at rate b per volume with a store F, burns P, takes in c <= P, is hit (killed) at rate h. It is seen with weight
(eps P)^kappa. Channels: kappa = D/2 for light above a flux limit in D dimensions (3/2 in space); 1 for remains that every unit of burnt
energy leaves behind and that decay at one rate; 0 when everything is counted.

Results [AI derivation; checked in core/05_tests/physics/test_seen_and_lasting.py]
V1. Mean life T = (1 - exp(-x))/h, x = h F/(P - c). Present n = b T, seen S = b T (eps P)^kappa.
V2. Burn and life. At a fixed fed share c/P, T ~ P^(-w) with w = x/(e^x - 1): 1 on one budget without hits, 0 when fed or when hits come
    first. w is what brightness says about life. S ~ P^(kappa - w).
V3. Which way the seen lean. If across types P ~ T^(-m), then S/b ~ T^(1 - kappa m): the seen lean to the short-lived if and only if
    m > 1/kappa. One budget is m = 1: only a channel with kappa > 1 turns the order round (light in space, S ~ T^(-1/2)); remains are level
    and a full count keeps the order.
V4. Shared food. If a type gets the energy J per volume and time, n = J/(P + h Fm), Fm the mean store of the living, so S ~ P^(kappa - s)
    with s = P/(P + h Fm) the burnt share. With small losses to hits s -> 1 and the numbers mislead exactly as on one budget,
    n ~ 1/P and S ~ P^(kappa - 1), while T = 1/h does not know P. Fed and limited by births, n = b/h and S ~ P^kappa.
V5. Reading back. T_i/T_j = (S_i/S_j)(b_j/b_i)(eps_j P_j/(eps_i P_i))^kappa. Even a full count (kappa = 0) needs the birth rates.

What it changes. For detection bias: 'the first seen is short-lived' belongs to systems on one budget; for a fed system the loud need not
be dying. For persistence selection: 'the seen have lasted' needs the birth rates always, and the burn too unless everything is counted.

Field. Kipping 2025 (V1 with c = h = 0 is his eq. 4), Little's law, Malmquist bias and 1/V_max, length-biased sampling (Lacki 2024),
Balbi and Lingam 2025 (in words: modest use, longer life, harder to find), Trigger 1990 (monuments as conspicuous energy, search summary).
Found nobody who does the fed case or states m > 1/kappa; searched one day, a few queries. Each step is elementary.

Left out: birth rates that depend on burn, growth, light delay (uet_seen_but_gone), burn that changes during life, remains whose decay
differs between types, how a real channel's kappa is measured. P, c, h, F, b, eps are inputs. Mapping to societies or stars is AI and
untested. Not UET-distinct as mathematics.
"""

from __future__ import annotations

from math import exp, expm1, inf

import numpy as np

LIGHT_IN_SPACE, LIGHT_IN_A_DISC, REMAINS, FULL_COUNT = 1.5, 1.0, 1.0, 0.0


def mean_life(F, P, c, h):
    """Mean life of a member that drains at P - c and is killed at rate h."""
    if c >= P:
        return 1.0 / h if h > 0 else inf
    t = F / (P - c)
    return t if h == 0 else -expm1(-h * t) / h


def mean_store_of_the_living(F, P, c, h):
    """Average store over all members alive at one time (steady births)."""
    if c >= P:
        return float(F)
    t, d = F / (P - c), P - c
    if h == 0:
        return F / 2.0
    # integral of (F - d a) exp(-h a) over the ages 0..t, over the mean life
    e = exp(-h * t)
    return ((F * (1 - e) - d * ((1 - e) / h - t * e)) / h) / mean_life(F, P, c, h)


def life_from_burn(F, P, c, h):
    """w: the life of a type falls as P^(-w) at a fixed fed share."""
    if c >= P:
        return 0.0
    x = h * F / (P - c)
    return 1.0 if x == 0 else x / expm1(x)


def seen(b, F, P, c, h, eps, kappa):
    return b * mean_life(F, P, c, h) * (eps * P) ** kappa


def present_on_shared_food(J, F, P, c, h):
    """Number per volume that the energy J per volume and time can keep (births included in J)."""
    return J / (P + h * mean_store_of_the_living(F, P, c, h))


def leans_to_short_lived(m, kappa):
    """Types with P ~ T^(-m): are the short-lived over-represented among the seen?"""
    return kappa * m > 1.0


def life_ratio_from_sight(seen_ratio, birth_ratio, bright_ratio, kappa):
    """T_i/T_j from what is seen; all arguments are i/j."""
    return seen_ratio / birth_ratio / bright_ratio**kappa


def snapshot(types, rng, size, reach, D=3):
    """Everything alive at one moment in a D-ball of radius `size`: list of (type, distance, age). Births are uniform in space and time,
    each member dies when its store is empty or when it is hit. Seen by light if distance <= reach * (eps P)^(1/2)."""
    present, visible, lives = [], [], []
    ball = {1: 2.0, 2: np.pi, 3: 4 * np.pi / 3}[D] * size**D
    for y in types:
        F, P, c, h = y["F"], y["P"], y["c"], y["h"]
        empty = F / (P - c) if c < P else inf
        span = min(empty, 40.0 / h if h > 0 else inf)
        k = rng.poisson(y["b"] * ball * span)
        born = rng.random(k) * span  # how long ago
        hit = rng.exponential(1.0 / h, k) if h > 0 else np.full(k, inf)
        life = np.minimum(empty, hit)
        r = size * rng.random(k) ** (1.0 / D)
        alive = life > born
        see = alive & (r <= reach * (y["eps"] * P) ** 0.5)
        present.append(int(alive.sum()))
        visible.append(int(see.sum()))
        lives.append(float(life.mean()))
    return np.array(present), np.array(visible), np.array(lives)
