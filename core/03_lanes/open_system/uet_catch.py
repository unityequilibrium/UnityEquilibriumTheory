"""Wave CM1 (topic 0.26, page R28): how much of what arrives can the later one catch?

Question (left open by the main equation dF/dt = c(F) R - P(F) - ..., page R27; author 2026-12-24: 'หากฎต่อ'): c and P were put in by hand.
What fixes the share c that a thing without life catches of what others send out?

Physics first. To catch, a thing must be open; the opening that lets energy in lets it out. What gets in must be burnt, or it fills the
thing and later energy is turned back. Burnt too fast, nothing builds up for the arriving wave to work on, and it is turned back as
well. So openness and burning together fix the share. If what arrives comes in step (a tone, a swell, a tide), the store must swing
along before it can take much. If it comes out of step (heat), an empty thing takes the most.

Field (it has the pieces; read before writing): a resonator with one opening takes 4 k g/(k + g)^2, all of it when loss equals opening
(critical coupling, coupled-mode theory of Haus; used so by Zhu and others 2018, Sci. Rep. 8, and Wang and others 2026, passages read);
impedance matching for engines, circuits, muscle; one body in the open absorbs at most as much as it scatters, lambda^2/4 pi for a
round wave (Miroshnichenko and Tribelsky 2018, 1603.03513, abstract). Mapping opening = openness, loss = burning, stored energy = F: AI,
from the field's own model. Gain: c and P of the main equation are no longer two free functions; two rates give share, store and life.

A thing with one swing of amplitude a, stored energy F = |a|^2; k opening toward the source, o all other openings, g burning rate
(P = g F), L = k + o, K = L + g; arriving power R, off its own pace by `detune`, spread `spread` (linewidth; also the rate at which a
source that dies away as e^(-spread t) fades).
        da/dt = -(i detune + K/2) a + sqrt(k) s,   |s|^2 = R

Results [AI derivation; checked in core/05_tests/physics/test_catch.py]
1. Share burnt: c = (4 k g/K) (K + spread)/((K + spread)^2 + 4 detune^2). In step and in tune 4 k g/K^2.
2. Best burning for a given opening: g* = sqrt(L (L + spread)). In step: burn as fast as you are open. The rougher what arrives, the faster.
   Then c = k/L at most: all of it with one opening, half with two equal ones. A body in the open: at most as much as it throws about.
3. The c(F) of the main equation. In step: net intake c(F) R = 2 sqrt(k F R) - L F. Nothing at F = 0, most (k/L of R) at F = k R/L^2, nothing
   again at F = 4 k R/L^2, when what comes in goes straight out. Out of step, from surroundings holding W per swing: k (W - F): most when
   empty, nothing when as full as the surroundings.
4. Three wishes, one pair of rates: store most, g -> 0 (F -> 4 k R/L^2); use most, g = L; last longest after the source ends, life 1/K, both small.
   No thing has all three.
5. The same share works both ways: between two warmths the flow is k g/(k + g) times the difference, zero when equal. A good catcher is a good
   sender. k g/(k + g) is the openness of C_L3_OPENNESS_ORDER: two contacts in a row.

Where it fails: one swing, linear, rates that do not change with F or history (living bodies and kept paths, C_KEPT_PATHS, do change them).
Many swings together can take more than one (a black body takes all). k and g themselves come from matter (k = lam^2/4 pi per unit mass for
the field of C_HORIZON_LEDGER). It does not say why a thing should be matched: matching is what catches most, not what must happen.
Not UET-distinct.
"""

from __future__ import annotations

import numpy as np


def share(k, g, other=0.0, detune=0.0, spread=0.0):
    """Part of the arriving energy that is burnt."""
    K = k + other + g
    return 4 * k * g / K * (K + spread) / ((K + spread) ** 2 + 4 * detune ** 2)


def best_burning(k, other=0.0, spread=0.0):
    L = k + other
    return np.sqrt(L * (L + spread))


def store(R, k, g, other=0.0):
    """Steady store, in step and in tune."""
    return 4 * k * R / (k + other + g) ** 2


def intake(F, R, k, other=0.0):
    """Net intake c(F) R of the main equation when what arrives is in step and in tune."""
    return 2 * np.sqrt(k * F * R) - (k + other) * F


def intake_of_heat(F, W, k):
    """Net intake when what arrives is out of step: surroundings holding W per swing."""
    return k * (W - F)


def life(k, g, other=0.0):
    """Time in which the store falls e times once nothing arrives."""
    return 1 / (k + other + g)


def openness(k, g):
    """Flow of heat through the thing per difference of energy per swing."""
    return k * g / (k + g)


def in_the_open(wave_number, k, g):
    """(area it burns from, area it throws about) for a round wave, in tune."""
    a = np.pi / wave_number ** 2
    return a * share(k, g), a * (2 * k / (k + g)) ** 2
