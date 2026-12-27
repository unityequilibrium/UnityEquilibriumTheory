"""Wave HF1 (core): how do forms that are held by ties begin and end, and what joins a stone, a flame and a body?

Question (left open by wave TI1, C_TIES_COUNTED: a stone's shape is held by ties, a flame's by flow). Our waves on the birth and end of forms (FB1 to KC1) treat forms that are fed. Most things in the universe,
atoms, stones, planets, are held. Do the same rules serve for them, and is there one line from the one kind to the other?

Physics in words, written before the calculation. Two parts that tie give energy away, so a held form begins by losing, not by catching, once the surroundings are cool enough; and what ends it is energy coming
in, or a lucky kick. A fed form is the other way round. A living body is made of ties that would not last by themselves in water but go slowly, so it must feed, but little. Not sure beforehand: whether one number or
two tell the kinds apart. Extremes: ties at rest, nothing to pay; ties that go at once, a flame.

Field. Rates over a hill: Arrhenius, Eyring (textbooks). Least power to keep a state that is not the rest: Horowitz, Zhou and England 2017 (abstract; already used in premise 2). Structures at rest against structures
that must be fed: the field of dissipative self-assembly, for example 'Self-assembling outside equilibrium' and the review of fuel driven assembly (abstracts). Cost of keeping proteins: 'Repair or Degrade' and
'A model of proteostatic energy cost' (abstracts). The field has answered the parts; we reproduce them. Gain if it only matches: premise 1's two scopes (form at rest, form that must be fed) become one balance with
two numbers.

Units: k = 1. A tie is made or gone. G: usable energy given when it is made (G > 0: made is the rest). B: height of the hill on the way out. Rates out = v exp(-B/T), back = out exp(G/T). x: share made.

Results [AI derivation; checked in core/05_tests/physics/test_held_or_fed.py]
1. Birth. With E the energy a tie gives and s the room its parts lose, G = E - T s changes sign at T* = E/s. Cooling makes the tie, with no push and no intake, but only as fast as the energy given can leave: shut in,
   the energy warms the place back and only the share c (T* - T0)/E is made. Water cooled 10 K below freezing turns only 13 % to ice before it is at 0 C again. So a held form is born by loss.
2. End. The same thing done to both, more energy coming in, ends a held form and helps a fed one; the cut of supply does the reverse. That a cold star is ended by intake (C_TOO_HEAVY_TO_REST) is the same rule.
3. Two numbers, not one. The sign of G says whether anything must be paid at all; B/T says how fast. Least power to keep the share x: P = T (out x - back (1 - x)) ln[out x / (back (1 - x))], zero at the rest.
      G > 0, low hill: raindrop, ice in the cold: comes apart and comes back by itself.      G > 0, high hill: stone, atom.
      G < 0, high hill: wood in air, diamond, the stuff of a body: not at rest, but waits.   G < 0, low hill: a flame's shape, a wave: gone as soon as it is not fed.
4. The price. For G < 0 and x well above the rest, P times the time a tie holds by itself is close to a fixed sum, x (|G| + T ln[x/(1 - x)]) a tie: the longer the ties hold, the less it takes, by the factor exp(-B/T).
   At 300 K a tie lasts a second with a hill of 0.76 eV, a year with 1.21 eV, the age of the Earth with 1.78 eV. From a second to the age of the Earth is a factor of only 2.3 in B.
   Warmth raises the price by B/T^2 a degree: from 310 to 320 K with 1 eV, 3.2 times.
5. The last end. In a place of volume Y for each part the room lost by tying is s = ln(Y / l^3), l the thermal length. While the sky cools as space grows, G -> E and held is the rest. If it stops cooling, at the
   warmth of the outer horizon, G < 0 once Y > l^3 exp(E/T): a stone is then no longer a rest either, as in C_HOLE_IS_A_STEP, but waits exp(B/T).

So a body is not a mix of two laws [AI reading]: it is made of ties with G < 0 and high B. It uses energy because its ties are not at rest, and can do with little, and be put to sleep, because the hill is high.

Where it fails: ties that do not help each other (a crystal's ties do: it has a sharp melting point and needs a first seed, C_LUCK_STARTS_ONLY_SMALL_THINGS); one hill; v = k T/h taken for all; the power is a least one, real
upkeep is far larger; that burning also brings new ties about in the right place is not here. The examples are placed by known facts, not measured here. Not UET-distinct.
"""

from __future__ import annotations

import numpy as np
from scipy.optimize import brentq

EV, HBAR, H = 8.617333e-5, 1.054571817e-34, 6.62607015e-34  # k in eV/K; J s; J s
K_SI, YEAR = 1.380649e-23, 3.15576e7


# ---- one kind of tie -----------------------------------------------------------------------------------------------------------------------

def rates(gives, hill, T, v=1.0):
    """(out, back): made -> gone, gone -> made."""
    out = v * np.exp(-hill / T)
    return out, out * np.exp(gives / T)


def rest(gives, T):
    return 1 / (1 + np.exp(-gives / T))


def change(x, gives, hill, T, v=1.0):
    """dx/dt with no supply."""
    out, back = rates(gives, hill, T, v)
    return back * (1 - x) - out * x


def usable(x, gives, T):
    """Usable energy a tie holds above rest."""
    r = rest(gives, T)
    return T * (x * np.log(x / r) + (1 - x) * np.log((1 - x) / (1 - r)))


def least_power(x, gives, hill, T, v=1.0):
    """Least power a tie to keep the share x made."""
    out, back = rates(gives, hill, T, v)
    a, b = out * x, back * (1 - x)
    return T * (a - b) * np.log(a / b)


def hill_for(seconds, T):
    """Hill (eV) over which a tie holds that long by itself at T (K), tries k T/h a second."""
    return EV * T * np.log(seconds * K_SI * T / H)


# ---- birth ----------------------------------------------------------------------------------------------------------------------------------

def turns(energy, room):
    """Temperature below which made is the rest."""
    return energy / room


def share_shut_in(energy, heat, start, turning):
    """Sharp change at `turning`: share made before the energy given has warmed the place back to it."""
    return min(1.0, heat * (turning - start) / energy)


def shut_in(energy, room, heat, start):
    """(share, T) where ties without help from each other come to rest in a closed place that began at `start` with none made."""
    f = lambda x: rest(energy - (start + energy * x / heat) * room, start + energy * x / heat) - x
    x = brentq(f, 0.0, 1.0, xtol=1e-14)
    return x, start + energy * x / heat


# ---- the last end ---------------------------------------------------------------------------------------------------------------------------

def gives_in_space(energy, place, T, length_at_one=1.0):
    """G of a tie when each part, if free, has a place of that volume; thermal length ~ T^(-1/2)."""
    return energy - T * np.log(place / (length_at_one**3 * T**-1.5))


def fed_share(supply, need):
    """A fed form that catches g x (supply - x) and burns need x: the size it keeps. More supply, more form."""
    return max(0.0, supply - need)


def main():
    print("hill eV for 1 s, 1 yr, 4.5e9 yr at 300 K", [hill_for(t, 300) for t in (1, YEAR, 4.5e9 * YEAR)])
    print("ice", share_shut_in(334e3, 4186, -10, 0))
    print("ten degrees at 310 K, 1 eV", np.exp(1 / EV * (1 / 310 - 1 / 320)), np.exp(10 / EV / 310**2))
    for name, g, b in (("ice", 2, 3), ("stone", 40, 70), ("body", -5, 45), ("flame", -5, 1)):
        o = rates(g, b, 1.0)[0]
        print(name, "rest", rest(g, 1.0), "holds", 1 / o, "power for 0.99", least_power(0.99, g, b, 1.0), "power x time", least_power(0.99, g, b, 1.0) / o)
    print("shut in", shut_in(5, 10, 2, 0.3), "open", rest(5 - 0.3 * 10, 0.3))
    print("space: cooling sky", [gives_in_space(1, a**3, 0.1 / a) for a in (1, 1e3, 1e9)], "steady", [gives_in_space(1, a**3, 0.1) for a in (1, 10, 1e3)])


if __name__ == "__main__":
    main()
