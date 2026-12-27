"""Wave TI1 (core): when the parts of a system are tied so tightly that their energies do not add, which premises still hold?

Question (from the author, 2026-12-28, who sent a talk on Tsallis' entropy, whose rule for joining two systems has an extra piece). Our premises add up the usable energy of parts. The burn law was shown for a
thing loosely coupled to its bath (C_BR1_BURN_LAW_ANY_BATH). What if the parts pull hard on each other?

Physics in words, written before the calculation. Parts that pull on each other hold energy in the pull, which belongs to none of them. With the pull counted the whole is just one thing with its own levels, so
its usable energy still only falls. One part by itself can gain with nothing coming in from outside, because the pull feeds it. A part that is held need not use energy to keep a shape it would lose alone, as an
atom in a stone. Not sure beforehand: whether adding up tied parts gives too much or too little. Extremes: no pull, everything adds; a pull so strong that parts are copies of each other, one thing.

Field. Thermodynamics of a thing strongly tied to its surroundings, by the potential of mean force: Jarzynski, Seifert 2016, Talkner and Haenggi 2020 (abstracts); long-range pulls do not add: Campa, Dauxois and
Ruffo 2009 (abstract). Entropy with an extra piece S_A S_B: Tsallis 1988 (from the talk, not opened); from a Hamiltonian that does
not add: Krisut and Yoo-Kong 2026 (2411.16757, abstract). In our records: a boundary holds the store T I (NL1, PS1; there the pull itself was left out), gravity and a
divider (C_L3_GRAVITATING_DIVIDER), knowledge two things share can run heat backwards (HR1). The field has answered most of this; we reproduce it. Gain if it only matches: each premise gets the condition under
which it may be used for a part, in energy units.

Units: k = 1. A pair has U_A(a) + U_B(b) + V(a, b); its bath is at T and touches it loosely, however strong V is.

Results [AI derivation; checked in core/05_tests/physics/test_ties_counted.py]
1. F_AB = F_A + F_B + W, W = <V> + T I(A:B), exactly. W is the store of the tie: the energy of the pull and what the parts know of each other.
2. The whole, tie counted, obeys premise 1 for a tie of any strength: d(F_AB)/dt = -P, P >= 0. For the parts only F_A + F_B + W falls. So a part can gain with no intake from outside; what all parts together
   gain is at most what W loses, once. A tie is to be counted like a member, as what is on the road was in C_WHEN_PREMISES_HOLD.
3. A held part keeps away from the state it would rest in alone and nothing is used up: at rest of the whole P = 0. So 'to keep a shape, energy must go through' is for shapes that are not the rest of the whole
   with its ties. A stone's shape is held by ties, a flame's by flow.
4. Measured from the tied rest instead, the store of a part never exceeds that of the whole. But such stores do not add: N parts that are copies of one another each show the full store of the whole, so the sum
   is N times too large, and never more than that. If the rest is untied and only the present state is related, the sum is too small instead, by T I (NL1).
5. When may parts be added? Short pulls act across a surface: for two cubes of L cells a side the tie is 1/(6 L) of what holds the cubes, so large things add. Gravity does not fade with size: for two equal
   balls that touch it is 5/12 of what holds them, at any size; it fades only with distance, below 1 % beyond 83 radii. Two equal holes joined with no loss have twice the entropy of the two apart.
6. No single number q does it. W is not a function of F_A and F_B: two states with the same F_A and F_B have ties of opposite sign. For holes the extra piece is 2 (S_A S_B)^(1/2), not a multiple of S_A S_B. The
   extra piece has to be found from the pull, not fitted.

Premise by premise [AI reading]: 1 holds for the whole with its ties, for a part only if what the tie gives is intake. 2 (inner flows cancel) holds if the tie is a member. 3 and 4: the balance and the time left of a
part need the tie among its exchanges, and stores of tied parts must not be summed. 5 (what is seen is past) does not use adding. 6: made disorder is >= 0 for the whole, not part by part.

Where it fails: a pair and small groups with classical states; the bath itself touches loosely, a bath tied as strongly as the parts must be put inside the whole; equal uniform balls; the holes' entropy is
calculated, not measured. Does not judge where Tsallis' form is right (cold atoms in light lattices). Not UET-distinct.
"""

from __future__ import annotations

import numpy as np
from scipy.linalg import expm


# ---- a pair: tables p[a, b] and energies ---------------------------------------------------------------------------------------------

def disorder(p):
    p = np.asarray(p, float).ravel()
    p = p[p > 0]
    return float(-(p * np.log(p)).sum())


def usable(p, energy, T):
    """E - T S."""
    return float((np.asarray(p) * energy).sum()) - T * disorder(p)


def rest(energy, T):
    w = np.exp(-(energy - np.min(energy)) / T)
    return w / w.sum()


def together(ua, ub, v):
    return ua[:, None] + ub[None, :] + v


def tie(p, v, T):
    """W = <V> + T I(A:B)."""
    return float((p * v).sum()) + T * (disorder(p.sum(1)) + disorder(p.sum(0)) - disorder(p))


def above(p, q, T):
    """T S(p || q): store measured from the rest state q."""
    p, q = np.asarray(p, float).ravel(), np.asarray(q, float).ravel()
    k = p > 0
    return float(T * (p[k] * np.log(p[k] / q[k])).sum())


def flow(energy, T, touch):
    """Rates of a bath that touches loosely: change one part at a time, touch[k] for part k, odds of up and down exp(-dE/T)."""
    shape = energy.shape
    n = energy.size
    e = energy.ravel()
    where = np.array(np.unravel_index(np.arange(n), shape)).T
    r = np.zeros((n, n))
    for j in range(n):
        for i in range(n):
            differ = np.flatnonzero(where[i] != where[j])
            if len(differ) == 1:
                r[i, j] = touch[differ[0]] / (1 + np.exp((e[i] - e[j]) / T))
    return r - np.diag(r.sum(0))


def later(p, rates, t):
    return (expm(rates * t) @ np.ravel(p)).reshape(np.shape(p))


def used(p, energy, T, rates):
    """P = -dF/dt from the flows between states, each term >= 0."""
    q, e = np.ravel(p), np.ravel(energy)
    total = 0.0
    for i in range(len(q)):
        for j in range(i):
            if rates[i, j] > 0:
                a, b = rates[i, j] * q[j], rates[j, i] * q[i]
                total += T * (a - b) * np.log(a / b)
    return total


def count_again(n, slip, T=1.0):
    """n copies of one two-state thing, each wrong with chance slip in the rest state, now all up: (sum of the parts' stores) / (store of the whole)."""
    part = np.log(2)
    whole = -np.log(0.5 * ((1 - slip) ** n + slip**n))
    return n * part / whole


# ---- when may parts be added -------------------------------------------------------------------------------------------------------------

def share_short(side):
    """Bonds across the face where two cubes of side**3 cells meet, over the bonds inside both (3 a cell)."""
    return side**2 / (2 * 3 * side**3)


def share_gravity(distance):
    """|pull energy| between two equal uniform balls whose middles are that many radii apart, over what holds both: (G M^2/d) / (2 (3/5) G M^2/R)."""
    return 5 / (6 * distance)


def joined_holes(m1, m2):
    """(S of the hole of mass m1 + m2, S of the two), in units where S = M^2."""
    return (m1 + m2) ** 2, m1**2 + m2**2


def main():
    T = 1.0
    ua, ub = np.zeros(2), np.array([1.5, -1.5])
    v = np.array([[1.0, -1.0], [-1.0, 1.0]]) * -1.5
    e = together(ua, ub, v)
    r = flow(e, T, (1.0, 1.0))
    p = np.outer([0.5, 0.5], [0.5, 0.5])
    print("t  F_A above lone rest, F_B, W, whole, P")
    for t in (0, 0.2, 0.5, 1, 2, 5, 40):
        q = later(p, r, t)
        print(t, above(q.sum(1), rest(ua, T), T), above(q.sum(0), rest(ub, T), T), tie(q, v, T), above(q, rest(e, T), T), used(q, e, T, r), "A up/down", q.sum(1))
    print("counted again", [count_again(n, s) for n, s in ((2, 1e-6), (10, 1e-6), (10, 0.1), (10, 0.5))])
    print("shares", share_short(10), share_short(1000), share_gravity(2), 5 / 6 / 0.01)
    print("holes", joined_holes(1, 1), joined_holes(1, 0.01))


if __name__ == "__main__":
    main()
