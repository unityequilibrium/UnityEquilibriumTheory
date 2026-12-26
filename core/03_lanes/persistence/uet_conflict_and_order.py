"""Wave CO1 (core): does conflict press order into being, and where does the conflict go?

Question (author, 2026-12-23, confirmed): conflict squeezes out order, and that order leads to new conflict. FB4 let members join without any quarrel.

Physics in words, written before the calculation. Forms on one supply can use energy to take from each other. What is used so is lost to all. A
common rule that stops it saves that loss but takes energy to keep. Guess: order pays, and the quarrel moves up to the next level. Not sure
beforehand: whether a few can start it. Extremes: a single one has nobody to fight; one group of all has no fight left at that level.

Field. The contest is Tullock's (1980): each takes a share of the supply in proportion to the effort it burns. That mergers pay only when most join
is Salant, Switzer and Reynolds 1983 for firms (both from textbooks, originals not opened); the 'alliance puzzle' in contests is the same matter (Ehrlich and others 2020,
abstract). Stopping quarrels within makes groups the ones that compete: Frank 1995, Reeve and Hoelldobler 2007 (abstracts). So both halves of the
author's sentence are known in biology; the map of 2026-12-23 had missed the second.
Gain if it only matches: conflict, order and birth in one count of energy.

Model. Supply V per unit time; m contestants burn x_i and get V x_i/sum x. Each changes its effort in the direction that leaves it more.

Results [AI derivation; checked in core/05_tests/physics/test_conflict_and_order.py]
1. At rest each burns V (m - 1)/m^2 on the quarrel and keeps V/m^2. Of the supply the part (m - 1)/m is burnt: ten contestants burn nine tenths.
2. Order pays for all together: M members in m groups that do not quarrel within, each group fighting as one, burn V (m - 1)/m instead of V (M - 1)/M. The quarrel is
   not gone, it is between groups; only one group of all ends it. With few groups much is saved, with many almost nothing.
3. But a few cannot start it. If k of M join and the others do not, the k keep V/(M - k + 1)^2 together, less than their k V/M^2 before unless most join: 8 of
   10, 91 of 100 at least. The rest gain without joining. So conflict makes order worth having and does not make it begin.
4. This is result 1 of FB1 again: a least size and a push. What can lift it is a saving of another kind, as a shared floor (FB4): with a saving s per member, small
   groups begin when k s > k V/M^2 - V/(M - k + 1)^2.
5. If keeping the rule takes more than the quarrel burns, order does not pay: for a rule that takes c per member, order of all pays while c < V (M - 1)/M^2.

Where it fails: equal contestants, a share in proportion to effort, efforts that settle where nobody gains by changing: this needs forms that adjust (living or learning), so stones and
flames are outside. No repeated dealings, kinship or memory, which can start order among few. Whether groups quarrel within again is left out. Not UET-distinct.
"""

from __future__ import annotations

from math import sqrt

import numpy as np
from scipy.integrate import solve_ivp


def effort(m, supply=1.0):
    """What each of m contestants burns on the quarrel at rest."""
    return supply * (m - 1) / m**2


def kept(m, supply=1.0):
    """What each of m contestants keeps."""
    return supply / m**2


def burnt_share(m):
    """Part of the supply burnt on the quarrel."""
    return (m - 1) / m


def settle(m, supply=1.0, start=None, span=400.0):
    """Efforts after each contestant has long followed its own gain, from any start."""
    def rate(_, x):
        x = np.maximum(x, 1e-12)
        total = x.sum()
        return x * (supply * (total - x) / total**2 - 1.0)
    x0 = np.full(m, 0.1 * supply / m) if start is None else np.asarray(start, float)
    return solve_ivp(rate, (0.0, span), x0, method="LSODA", rtol=1e-10, atol=1e-13).y[:, -1]


def gain_of_joining(k, m, supply=1.0, saving=0.0):
    """What k of m contestants gain together by fighting as one; saving is what each member saves in another way."""
    return kept(m - k + 1, supply) - k * kept(m, supply) + k * saving


def gain_of_the_rest(k, m, supply=1.0):
    """What each of the others gains when k join."""
    return kept(m - k + 1, supply) - kept(m, supply)


def least_to_start(m, supply=1.0, saving=0.0):
    """Fewest members for whom joining pays; None if never."""
    for k in range(2, m + 1):
        if gain_of_joining(k, m, supply, saving) > 0.0:
            return k
    return None


def dearest_rule(m, supply=1.0):
    """Most a rule may take per member for order of all to pay."""
    return supply / m - kept(m, supply)


def least_to_start_formula(m):
    """Real k with sqrt(k) (m - k + 1) = m on the upper branch: joining pays above it."""
    # s = sqrt(k): s^3 - (m + 1) s + m = 0 has the root s = 1; the others solve s^2 + s - m = 0
    return ((-1.0 + sqrt(1.0 + 4.0 * m)) / 2.0) ** 2
