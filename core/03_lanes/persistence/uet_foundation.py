"""Wave FN1 (core, all six statements of core/UET_THEORY.md): do the six hold together, and is each one needed?

Question (author, chat 2026-12-21: the first paper must show 'the consistency, the strength and the completeness of the logic'). The six
statements were written as separate waves. Which premises do they really use, can all hold at once, does any follow from the others, and
what was assumed without being said?

Physics first. Everything is one account: what is in the store now is what was there, plus what came in, minus what was burnt and lost. A
part of a system and the whole system keep the same account, so the law is the same at every level. A thing that must burn at least p to
keep its shape and is older than its first store could pay for must have been fed: being there is evidence of a process, not of good
management. A picture is as old as its journey, and tells about the present only for as long as the store in it could last.

Premises [AI ordering of the author's statements].
P1 account   dF_i/dt = S_i - P_i - l_i + sum_j (J_ji - J_ij); nothing is made from nothing.
P2 need      while it stands, P_i >= p_i > 0. The second law gives only P >= 0; p > 0 is what 'must burn to keep its shape' means (see N8).
P3 end       it is gone when its store is empty, or when it is struck. F counts from the least store it needs.
P4 paths     0 <= J_ij <= K_ij, finite.
P5 news      what is known of another system is a time a > 0 old.
P6 trace     burning leaves entropy P/T per unit time outside, and it is through what burning gives off that a system is seen.

Results [AI derivation; checked in core/05_tests/physics/test_foundation.py]
N1. Same law at every level. Summed over any group, transfers inside it cancel and P1 keeps its form with S, P, l summed and only the paths
    across its edge left. So 'part' and 'whole' are not two laws (statements 2 and 4).
N2. Older than its store means fed. With G the net intake over the life (what came in minus what it passed on), F(t) = F0 + G - B - L and B >= p t, so what still stands at age t has
        G >= p t - F0 ,
    whatever its history. Without intake it ends by F0/p (statements 1 and 3).
N3. Open or closed is a comparison with a time. If the burn does not fall as the store grows, taking a system fed at up to g for a closed one
    misses its store by at most g t. It is closed to within a share d of its store up to t = d F/g, and open beyond (statement 2). By N2 a
    thing cannot be closed on times longer than F0/p and still stand.
N4. Enough on average is not enough. It lives to t if and only if F0 exceeds the largest running deficit of burn and loss over intake up to t.
    The threshold on averages is necessary for lasting; the store has to cover the gaps.
N5. What a picture says about now. A picture a old shows a store F; let the net drain since lie between d1 and d2. Barring hits it still stands
    for sure if a < F/d2, is gone for sure if d1 > 0 and a > F/d1, and in between the picture does not decide. If intake is unknown then
    d1 <= 0 and no age of the news proves the end (statement 5).
N6. The trace of a life at a fixed temperature is Sigma = B/T = N F0/T, N the rounds of its store (statements 3 and 6). Remains that grow with
    the energy burnt are therefore seen with kappa = 1.
N7. All six hold together in one worked case (two members, one road, one far observer), every number of which can be redone by hand; and leaving
    out any one premise takes away at least one conclusion, so none is idle and none follows from the rest.

N8. The need p is not a free number for a shape held against a bath by an added drive. The least burn is the rate at which the free energy of
    the shape would fall if the drive were cut, p = -dF_shape/dt at that shape (Horowitz, Zhou and England 2017, eq. 11 and 13; restated and
    checked here for a two-state shape, not new). So p can be measured by cutting the supply. p = 0 where the shape is a rest state: one paid
    for once by changing the energies (a stone), or held by stored motion that is not drained (Allahverdyan and Khalafyan 2022).

Said nowhere before, now premises or limits:
- A burn that fades with the store (P = k F) never empties it. 'One round' needs the least store F_min: the life is ln(F0/F_min)/k and
  the rounds 1 - F_min/F0.
- Stores add only for parts that dump at one temperature, and leave out the store of the pair, T I (C_PAIR_STORE).
- The whole universe has no larger system to feed it. The theory speaks of parts; structures bound by gravity need no burn to keep their
  shape and are outside P2.

Field. Exergy balance, Prigogine; P1 without paths is the free energy balance of Ge and Qian (1106.2564, eq. 5a), and running down on a fuel
store is modelled by Liverpool et al. (2507.14294); ruin of a reservoir (Moran's dam, largest running deficit) for N4; Gale 1957 for groups; near-decomposability
(Simon and Ando) for N3; retarded observation for N5. Each step is elementary and known in its field. Gain if it only matches: the premises can
be counted, each has a stated job, and a reader can check the whole without running anything. Not UET-distinct.

Left out: what sets S, P, l, K and T; burn that adapts; systems whose edge is not clear; noise in the account.
"""

from __future__ import annotations

from math import inf

import numpy as np

PREMISES = ("account", "need", "end", "paths", "news", "trace")


# --- N1, N2: the account of a group -------------------------------------------------------------------------------
def run(F0, intake, burn, loss, routing, dt, steps):
    """Euler run of P1 for n members; members at zero stop for good. Returns stores (steps+1, n) and the summed flows
    in, burnt, lost (steps+1, n) and moved (steps+1, n, n), moved[t, i, j] from i to j."""
    F = np.asarray(F0, float).copy()
    n = len(F)
    alive = np.ones(n, bool)
    out = {"F": [F.copy()], "in": [np.zeros(n)], "burnt": [np.zeros(n)], "lost": [np.zeros(n)], "moved": [np.zeros((n, n))]}
    for k in range(steps):
        t = k * dt
        S, P, l = (np.where(alive, f(F, t), 0.0) * dt for f in (intake, burn, loss))
        J = np.where(np.outer(alive, alive), routing(F, t), 0.0) * dt
        np.fill_diagonal(J, 0.0)
        new = F + S - P - l + J.sum(0) - J.sum(1)
        F = np.where(alive, new, F)
        alive &= F > 0
        for key, x in (("in", S), ("burnt", P), ("lost", l), ("moved", J)):
            out[key].append(out[key][-1] + x)
        out["F"].append(F.copy())
    return {k: np.array(v) for k, v in out.items()}


def account(r, group):
    """The account of a group as one system: start, own intake, net transfer across its edge, burnt, lost, end."""
    g = list(group)
    o = [j for j in range(r["F"].shape[1]) if j not in g]
    m = r["moved"][-1]
    return {"start": r["F"][0][g].sum(), "in": r["in"][-1][g].sum(), "across": m[np.ix_(o, g)].sum() - m[np.ix_(g, o)].sum(),
            "burnt": r["burnt"][-1][g].sum(), "lost": r["lost"][-1][g].sum(), "end": r["F"][-1][g].sum()}


def least_fed(age, F0, p):
    """N2: the least net intake (what came in minus what it passed on) of anything that stands at this age; negative while
    the first store alone can still pay."""
    return p * age - F0


# --- N3: open or closed over a time ------------------------------------------------------------------------------
def closed_until(share, F, g):
    """Longest time over which a system fed at up to g may be taken for a closed one, to within a share of its store."""
    return inf if g == 0 else share * F / g


# --- N4: gaps ----------------------------------------------------------------------------------------------------
def largest_deficit(net):
    """Largest running deficit of a series of net intakes (one per step)."""
    return float(max(0.0, -np.min(np.cumsum(net))))


# --- N5: what a picture says about now ---------------------------------------------------------------------------
def picture(F_seen, a, d_least, d_most):
    """'stands', 'gone' or 'open', barring hits, for a net drain known to lie in [d_least, d_most]."""
    if d_most <= 0 or a < F_seen / d_most:
        return "stands"
    if d_least > 0 and a > F_seen / d_least:
        return "gone"
    return "open"


# --- N6 ----------------------------------------------------------------------------------------------------------
def trace(rounds, F0, T):
    return rounds * F0 / T


# --- N8: the least burn that holds a shape ------------------------------------------------------------------------
def least_burn(x, up, down, T):
    """Rate at which the free energy of a two-state shape (share x in the upper state) falls when nothing drives it."""
    J = down * x - up * (1 - x)
    return T * J * np.log(down * x / (up * (1 - x)))


def burn_with_drive(x, up, down, T, back):
    """Total burn when an added path with rate `back` out of the upper state, and the rate in that keeps x steady, holds the shape."""
    J = down * x - up * (1 - x)
    into = (J + back * x) / (1 - x)
    return T * J * (np.log(down / up) + np.log(into / back))


# --- N7: one worked case, and the same case with one premise left out --------------------------------------------
def worked_case(leave_out=None, K=2.0, news_age=15.0):
    """A farm (store 100, takes in 10, burns 3) sends by one road of capacity K to a town (store 20, burns 4, no intake). A hermit has the
    town's store and burn and no road. All dump at T = 300. A far observer's news is `news_age` old; two kinds of lamp, one burning 100 times
    more, get the same supply and are seen in space (kappa = 3/2). All rates constant, so every number is one division or product."""
    if leave_out is not None and leave_out not in PREMISES:
        raise ValueError(leave_out)
    farm, town, food, farm_burn, need, T, kappa = 100.0, 20.0, 10.0, 3.0, 4.0, 300.0, 1.5
    if leave_out == "need":
        need = 0.0
    if leave_out == "paths":
        K = inf
    if leave_out == "news":
        news_age = 0.0
    if leave_out == "trace":
        kappa = 0.0
    made = need if leave_out == "account" else 0.0          # store out of nothing, just enough
    sent = min(K, need)
    drain = need - sent - made
    end = town / drain if drain > 0 and leave_out != "end" else inf
    hermit_drain = need - made
    hermit = town / hermit_drain if hermit_drain > 0 and leave_out != "end" else inf
    c = {"road needed": need, "hermit ends": hermit, "town ends": end, "seen until": end + news_age,
         "kinds present": 1 / 100, "kinds seen": 100.0**kappa / 100}
    if end < inf:
        got = sent * end
        c |= {"total at the end": farm + town + (food - farm_burn - need) * end, "town took in": got, "town burnt": need * end,
              "rounds": need * end / town, "trace": need * end / T, "least fed": least_fed(end, town, need)}
    c["says"] = {"alone it ends": hermit < inf, "a part ends while the total grows": end < inf and food > farm_burn + need,
                 "seen after it is gone": end < inf and news_age > 0, "seen is not present": abs(c["kinds seen"] - c["kinds present"]) > 1e-12}
    return c
