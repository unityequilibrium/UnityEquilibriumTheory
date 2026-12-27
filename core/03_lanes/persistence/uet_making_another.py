"""Wave MC1 (core): what must a form burn and hold to make another of its kind?

Question (left open by wave EC1, C_FED_FORM_ENDS_WITHOUT_AGEING; the author: more research first). A kind goes on if each member starts more than one
other before it ends. EC1 took the copies as given. What do they ask of premise 1, the balance of store?

Physics in words, written before the calculation. A new one must start above the least size or it dies (wave FB1). What lifts it there is its maker,
out of the maker's own store, and the maker must stay above the least size too. So the maker must be about twice the least size. Guess: some forms can
live but can never make another; a kind needs a stronger difference than one member does, and the gap stays even if nothing ever strikes.
Extremes: a form without a least size can divide at will; one that wastes all it puts into the copy never makes one.

Field. Droplets kept by chemical energy grow and divide (Zwicker and others 2016, 1603.01571, abstract). Size against number of young: Smith and Fretwell 1974; energy
budgets of growth and young: Kooijman (textbooks). How a cell's mass is dealt out limits the ways it can multiply (Pichugin and Traulsen 2022, abstract). Growth against
deaths in a population of dividing members: Euler and Lotka. The least heat of copying of England 2013 is NOT used: Kolchinsky 2024 (abstract) disputes its reading as a
general bound. The inequality of result 1 was not found stated in this form, in one short search; it is a few lines and no claim of priority is made.
Gain if it only matches: the kind, like the member, gets its condition from the balance of premise 1.

Results [AI derivation; checked in core/05_tests/physics/test_making_another.py]
1. Let net(F) be catch less burn, concave in F, below zero under the least size F_min and above it up to F*. A part 1/y of the store given is needed for each unit that
   arrives in the copy (y <= 1). Then a form can make another out of itself only if F* > F_min (1 + 1/y): at least twice the least size.
   Feeding the copy slowly while it is too small does not go round this: of two with the sum Z the net is at most 2 net(Z/2), which is below zero as long as Z < 2 F_min.
2. For the form with a floor of wave FB1 the ratio F*/F_min reaches rho at the gain fade + floor/full + (1 + rho)/sqrt(rho) sqrt(floor fade/full); rho = 1 is the least
   gain on which one lives at all, rho = 1 + 1/y the least on which it can make another. Between the two are forms that live and leave none.
3. A form that divides evenly each time it reaches the size X needs the time T(X) = integral of dF/net from X/rho to X. The quickest X has net(X) = rho net(X/rho).
4. Struck at a rate h whatever its size, the kind goes on only if h T < ln 2. So its least gain lies above that of result 2, and falls to it, not to that of one
   member, as h goes to zero.
5. If members draw down one common difference, their number grows until h T = ln 2: each leaves one on average. Then catch = burn + h (mean store) + waste of copying:
   the flow through the kind keeps the living and replaces the dead. What stays of the difference is what the kind needs, more than one member needs.

Where it fails: a net that is not concave (catch that grows faster than the form), copies that share the floor of the maker while they are made (wave FB4), makers that join to
make one, material other than energy, a store of instructions that must be copied (Landauer's price is far below these stores for all but the smallest). Luck of
wave EC1 is left out: near F_min a copy dies by chance half the time or so, so real copies must start larger. Even division. Reading a kind as a system
made of systems is AI. Not UET-distinct.
"""

from __future__ import annotations

from math import exp, log, sqrt

from scipy.integrate import quad
from scipy.optimize import brentq


def net(f, gain, full, floor, fade):
    return gain * f / (1.0 + f / full) - floor - fade * f


def sizes(gain, full, floor, fade):
    """(least size, size it settles at)."""
    a, b = fade / full, fade + floor / full - gain
    d = sqrt(b * b - 4 * a * floor)
    return (-b - d) / (2 * a), (-b + d) / (2 * a)


def need(useful):
    """Store a maker needs, in least sizes, when the part useful of what it gives arrives in the copy."""
    return 1.0 + 1.0 / useful


def gain_for_ratio(rho, full, floor, fade):
    """Gain at which the settled size is rho times the least size."""
    return fade + floor / full + (1.0 + rho) / sqrt(rho) * sqrt(floor * fade / full)


def can_make_another(gain, full, floor, fade, useful=1.0):
    if gain <= gain_for_ratio(1.0, full, floor, fade):
        return False
    lo, hi = sizes(gain, full, floor, fade)
    return hi > need(useful) * lo


def round_time(size, form, useful=1.0):
    """Time from one even division at the given size to the next, in closed form."""
    _, full, _, fade = form
    lo, hi = sizes(*form)
    at = lambda f: (1.0 + lo / full) * log(f - lo) - (1.0 + hi / full) * log(hi - f)
    return (at(size) - at(size / need(useful))) * full / (fade * (hi - lo))


def quickest(form, useful=1.0):
    """(size at division, time between divisions) of the quickest maker."""
    lo, hi = sizes(*form)
    rho = need(useful)
    # rho net(X/rho) - net(X) goes from below to above zero between the two ends
    size = brentq(lambda x: rho * net(x / rho, *form) - net(x, *form), rho * lo, hi, xtol=1e-14, rtol=1e-14)
    return size, round_time(size, form, useful)


def least_gain_of_kind(blow, full, floor, fade, useful=1.0):
    """Least gain on which the kind goes on when members are struck at the rate blow."""
    low = gain_for_ratio(need(useful), full, floor, fade)
    short = lambda g: blow * quickest((g, full, floor, fade), useful)[1] - log(2.0)
    a, b = low * (1 + 1e-9), 2 * low
    while short(b) > 0:
        b *= 2
    return brentq(short, a, b, xtol=1e-13) if short(a) > 0 else low


def budget(blow, form, useful=1.0):
    """Per member of a kind that just holds its number: (catch, burn, h times mean store, waste of copying); form at its least gain for this blow."""
    gain, full, floor, fade = form
    size, _ = quickest(form, useful)
    rho = need(useful)
    # members per unit of store: at a steady number the count falls as exp(-h age), age(f) = int df/net
    age = lambda f: quad(lambda g: 1.0 / net(g, *form), size / rho, f, limit=200)[0]
    mean = lambda q: quad(lambda f: q(f) * exp(-blow * age(f)) / net(f, *form), size / rho, size, limit=200)[0]
    count = mean(lambda f: 1.0)
    caught = mean(lambda f: gain * f / (1.0 + f / full)) / count
    burnt = mean(lambda f: floor + fade * f) / count
    lost = blow * mean(lambda f: f) / count
    # divisions per time and member: exp(-h T) = 1/2 of the births reach the size; births balance deaths
    waste = blow * (size - 2.0 * size / rho)
    return caught, burnt, lost, waste
