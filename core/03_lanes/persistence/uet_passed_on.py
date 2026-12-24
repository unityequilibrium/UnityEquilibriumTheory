"""Wave PO1 (topic 0.26, the one page): what is over for one is a source for those who come later. How often can the same energy be used?

Question (author, 2026-12-24): energy only changes; when a mass has decayed away its energy is still in the universe, and what interacts
later can still use it. For whom is energy usable, and how much can all the users together get out of it?

Physics first. Usable is how far something is from its surroundings, so it belongs to the energy and to the one who would use it. A user
that must burn to last takes in heat from something hotter, burns what it gained and gives everything back as heat at its own warmth. For
the next one, colder, that heat is a source again. What is used up along the way is not energy but room for disorder.

Field: the limit of result 3 and the logarithm of result 4 are those of Hewitt, McKenzie and Weiss 1975 for convection in planets and stars
(friction over heat flux < (Tmax - Ttop)/Ttop, and d/H_T; read as quoted by Currie and Browning 2017, 1707.08858, whose runs exceed 1);
usable share of radiation (Petela 1964); work from heat (Carnot); friction used again in hurricanes (Bister and Emanuel 1998, disputed by
Makarieva and others 2009, 0910.0543; page R27); harvesting the light the Earth sends out (Byrnes and others 2014; Buddhiraju and others
2018, abstracts); relative entropy cannot grow when less can be reached (Lindblad, Uhlmann), used so at horizons (Wall 2011, 1105.3445, second part
read); second law from limited access (Duncan and Semura 2007, abstract; Druilhe 2026, parts). Gain if it only matches: the source R
of the main equation gets its origin, the waste of those before.

The main equation dF/dt = (1 - Tc/Th) c R - P for users in a row: user i lives at T_i, its Th is T_(i-1), its Tc is its own T_i, and
    R_(i+1)(t) = [c_i R_i - gain_i + P_i] at the time t - delay_i.

Results [AI derivation; checked in core/05_tests/physics/test_passed_on.py]. Energy R from T0, last surroundings Tc.
1. Usable share of light of temperature T among surroundings Tc: 1 - (4/3)x + x^4/3, x = Tc/T. The light the Earth sends out (255 K): 0 on the
   Earth, 98.6 % at 2.725 K.
2. Nothing is lost on the way: energy in = stores + on the way + sent to the last surroundings, whoever has ended meanwhile.
3. Room for disorder: sum of (burnt by i)/T_i, plus what is wasted without use, = R (1/Tc - 1/T0). This is what all users share, not R.
4. So the uses can add up to more than the energy, and to more than its usable share at the start. In steady flow with nothing wasted they add up
   to R sum(1 - T_i/T_(i-1)); best with equal steps, n (1 - (Tc/T0)^(1/n)), rising to ln(T0/Tc) for many users: 7.7 uses for each joule of sunlight
   handed down to 2.725 K. One user alone gets less than 1.
5. A later user goes on after an earlier one has ended, for as long as what was sent is still arriving.
6. For one body, energy only goes out of use as its reach shrinks: F = T D(state in reach || thermal in reach) never grows. For good only if the
   reach really shrinks (expansion, an end, running away: R24); otherwise it can come back. Another body's reach may take it up.

Corrects the page of 2026-12-24 (draft 2) and sandbox/return_to_place/passed_on.py part 2: 'all together get no more than was usable at the start'
holds only when users keep the work they gain; users that burn it hand it on.

Where it fails: users in a row at fixed warmth, no reaction back, all light or heat caught as c says; most light meets nobody. What sets c, P and the
number of users is not given. The direction of time is put in. Not UET-distinct.
"""

from __future__ import annotations

import numpy as np


def light_share(T, Tc):
    x = Tc / np.asarray(T, float)
    return 1 - 4 * x / 3 + x ** 4 / 3


def room_for_disorder(R, T0, Tc):
    return R * (1 / Tc - 1 / T0)


def uses(T0, temps):
    """Burnt by each user in steady flow for one unit of energy, nothing wasted."""
    t = np.concatenate([[T0], np.asarray(temps, float)])
    return 1 - t[1:] / t[:-1]


def best_total(T0, Tc, n):
    return n * (1 - (Tc / T0) ** (1 / n))


def run(T0, temps, Tc, source, catch, skill, tau, delay, dt, steps, end=None):
    """Users in a row. `source(t)` energy per time from T0; `catch` share taken in; `skill` share of the ideal gain; tau: store/burn;
    `delay` in steps to the next; `end` step at which each ends (its store is given back as heat, later energy passes it by).
    Returns a dict of histories and totals."""
    T = np.concatenate([[T0], np.asarray(temps, float)])
    n = len(temps)
    end = [steps + 1] * n if end is None else end
    F, burnt, made, sky, taken_in = np.zeros(n), np.zeros((steps, n)), 0.0, 0.0, 0.0
    way = [np.zeros(d) for d in delay]                       # energy on its way from user i to the next, at T_i
    for s in range(steps):
        r = source(s * dt) * dt
        taken_in += r
        for i in range(n):
            c = catch[i] if s < end[i] else 0.0
            miss = (1 - c) * r
            sky += miss
            made += miss * (1 / Tc - 1 / T[i])
            gain = skill[i] * (1 - T[i + 1] / T[i]) * c * r
            burn = F[i] * (1 - np.exp(-dt / tau[i])) if s < end[i] else F[i]
            F[i] += gain - burn
            burnt[s, i] = burn / dt
            out = c * r - gain + burn
            made += out / T[i + 1] - c * r / T[i]
            q = way[i]
            j = s % len(q)
            r, q[j] = q[j], out
        sky += r
        made += r * (1 / Tc - 1 / T[n])
    on_way = np.array([q.sum() for q in way])
    return dict(burnt=burnt, store=F, on_way=on_way, sky=sky, taken_in=taken_in, made=made,
                room=sky / Tc + (on_way / T[1:]).sum() - taken_in / T0)


def usable_in_reach(X, P, x, p, sites, T):
    """T times relative entropy of a displaced thermal state (covariances X, P; displacement x, p) seen only at `sites`."""
    s = np.asarray(sites)
    if s.size == 0:
        return 0.0
    e, V = np.linalg.eigh(X[np.ix_(s, s)])
    A, Ai = (V * np.sqrt(e)) @ V.T, (V / np.sqrt(e)) @ V.T
    w, O = np.linalg.eigh(A @ P[np.ix_(s, s)] @ A)
    nu = np.sqrt(w)
    g = np.log((nu + 0.5) / (nu - 0.5)) / (2 * nu)
    a, b = O.T @ (Ai @ x[s]), O.T @ (A @ p[s])
    return T * float(a @ (w * g * a) + b @ (g * b))
