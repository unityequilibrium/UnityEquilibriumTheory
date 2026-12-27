"""Wave LL1 (core): how does a star open its fuel with nobody to light it, and why does it not run away as a flame does?

Question (left open by wave KL1, C_KEPT_UNTIL_A_FORM_COMES, which does not hold for stars). A flame opens its own way by heat and needs a push. Here gravity opens the way. What is
different, and what sets the pace at which the fuel is used?

Physics in words, written before the calculation. A ball of gas held by its own weight shrinks when it loses heat, and gets hotter. So it walks up to the bar by its own loss; nobody
need light it. Once lit, too much burning makes it swell and cool, so it burns just what gets out: the way out sets the pace, not the strength of the fuel. But if it is too light, it
becomes so dense that it cannot shrink on before it is hot enough; then it cools. When the fuel is gone it does not go cold as a flame does; it shrinks, heats and opens the next. Not
sure beforehand: whether a dense, cold one turns into wood that waits for a push. Extremes: no loss, no star; no weight, a flame.

Field. Things held by gravity heat when they lose: Lynden-Bell 1998 (cond-mat/9812172, abstract) and our C_L3_GRAVITATING_DIVIDER. Steady burning in gas and flashes in dense matter, and the
highest heat that a shrinking ball reaches: textbook (Kippenhahn and Weigert, not opened). Least mass of a star 0.064 to 0.087 suns: Auddy, Basu and Valluri 2016 (1607.04338, abstract). That the
middle of a star cluster takes what its outside asks, whatever the source: Henon, in our C_CLUSTER_DUMPS_INSIDE. All parts are known. Gain if it only matches: flame and star stand in one balance, and
what tells them apart is one sign.

Setting. One balance, dE/dt = H - L: H what the fuel gives, L what gets out. For a ball of plain gas with the push of crowded electrons added (slower than light),
k T = a M^(2/3) d^(1/3) - c d^(2/3), d the density. With y = d^(1/3) over its value at the greatest heat: T/Tm = y (2 - y), E = -y, H = h y^3 (T/Tm)^n, L = y^g.

Results [AI derivation; checked in core/05_tests/physics/test_lit_by_loss.py]
1. A lit state lasts if H grows more slowly with the energy held than L. The heat capacity is dE/dT = -1/(2 (1 - y)): below zero for y < 1, where losing heats. There more burning means less heat, and
   burning is steady; past y = 1 the sign turns, and with it, at y* = 2 (n + 3 - g)/(2 n + 3 - g), a little past 1, the lasting state is lost. A flame has the other sign from the start.
2. From thin gas, with no push, the loss alone brings it to the fuel if H/L reaches 1 at y*; otherwise it goes past, cools towards y = 2 and is never lit. So there is a least mass, since Tm grows as M^(4/3).
3. Lit, the burning equals the loss. Fuel made f times stronger changes the size by f^(-1/(n + 3 - g)) and the burning by f^(-g/(n + 3 - g)): not at all for g = 0. A heap of fuel in a flame ends f times
   sooner; the star's life does not change.
4. Fuels behind higher and higher bars are opened one after another, with a small overlap, as each runs out and as far as the mass allows. All that gets out is the fuel used plus the energy of shrinking.
5. One that went past, or used what it could, is dense, cools and keeps the rest of its fuel. There losing cools and gaining heats, as in wood: it is lit only if something gives it more than
   y - y2, y2 the second state where H = L. So the same thing changes from one that lights itself to one that waits for a push.
6. Sizes, from the middle of a ball of index 3/2: 0.08 suns reach at most 2.1e6 K. Keeping hydrogen at the 3e6 K where it burns fast enough takes 0.107 suns, against 0.064 to 0.087 in full
   work: the plain sum of the two pressures errs by about a third. The energy lost before the Sun was lit is less than a thousandth of its fuel.

Where it fails: one zone, one power for loss and for each fuel, no change of the kind of particles as fuel is used, electrons slower than light, so neither the greatest mass of a cold star nor
collapse is here. 3e6 K is put in, not derived. A flash inside a star, seen here only as the way back from y2, needs more zones. Reading it as 'losing lights it' is AI. Not UET-distinct.
"""

from __future__ import annotations

import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq

G, K_B, M_U, M_SUN = 6.6743e-11, 1.380649e-23, 1.66054e-27, 1.989e30
CROWDED = 1.0036e7  # pressure of cold electrons over (density per electron)^(5/3), SI


# ---- one ball, measured by its state of greatest heat ----------------------------------------------------------------------------

def heat(y):
    return y * (2.0 - y)


def burn(y, h, n):
    return h * y**3 * heat(y) ** n


def loss(y, g):
    return y**g


def heat_capacity(y):
    """Energy gained for each rise of the heat (binding over greatest heat)."""
    return -1.0 / (2.0 * (1.0 - y))


def turn(n, g):
    """State where burning over loss is greatest; lit states last below it only."""
    return 2.0 * (n + 3.0 - g) / (2.0 * n + 3.0 - g)


def least_fuel(n, g):
    """Least strength h with which a shrinking ball is lit."""
    y = turn(n, g)
    return loss(y, g) / burn(y, 1.0, n)


def lit_states(h, n, g):
    """The two states where burning equals loss (lasting, not lasting), or None."""
    if h <= least_fuel(n, g):
        return None
    f = lambda y: np.log(burn(y, h, n)) - np.log(loss(y, g))
    y = turn(n, g)
    return brentq(f, 1e-9, y, xtol=1e-14), brentq(f, y, 2.0 - 1e-12, xtol=1e-14)


def follow(y0, span, fuels, g, kept=None):
    """Follow a ball. fuels: (strength, n, amount) each, amount inf for one that does not end; kept: shares of them still there.

    Returns times, y, shares left, and what has got out."""
    k = len(fuels)
    amounts = np.array([f[2] for f in fuels], float)

    def rhs(_, s):
        y = min(max(s[0], 1e-9), 2.0 - 1e-12)
        used = np.array([burn(y, h, n) for h, n, _ in fuels]) * np.clip(s[1 : 1 + k], 0.0, None)
        out = loss(y, g)
        return np.concatenate([[out - used.sum()], -used / amounts, [out]])

    end = lambda _, s: s[0] - 1.999
    end.terminal, end.direction = True, 1.0
    start = np.concatenate([[y0], np.ones(k) if kept is None else kept, [0.0]])
    r = solve_ivp(rhs, (0.0, span), start, method="LSODA", rtol=1e-9, atol=1e-12, events=end)
    return r.t, r.y[0], r.y[1 : 1 + k], r.y[1 + k]


# ---- real sizes -------------------------------------------------------------------------------------------------------------------

def middle_pressure(index):
    """B in P = B G M^(2/3) d^(4/3) for the middle of a ball of that index."""
    x0 = 1e-6
    end = lambda _, s: s[0]
    end.terminal = True
    r = solve_ivp(lambda x, s: [s[1], -max(s[0], 0.0) ** index - 2.0 * s[1] / x], (x0, 20.0), [1.0, -x0 / 3.0], events=end, rtol=1e-11, atol=1e-13)
    x, slope = r.t_events[0][0], r.y_events[0][0][1]
    return (4.0 * np.pi) ** (1.0 / 3.0) / ((index + 1.0) * (-(x**2) * slope) ** (2.0 / 3.0))


def greatest_heat(suns, weight, per_electron, index=1.5):
    """Highest temperature (K) in the middle of a shrinking ball; weight: mean mass of a particle, per_electron: mass for each electron, both in u."""
    pull = middle_pressure(index) * G * (suns * M_SUN) ** (2.0 / 3.0)
    return weight * M_U / K_B * pull**2 / (4.0 * CROWDED * per_electron ** (-5.0 / 3.0))


def mass_for(kelvin, weight, per_electron):
    """Mass (suns) whose greatest heat is that."""
    return (kelvin / greatest_heat(1.0, weight, per_electron)) ** 0.75
