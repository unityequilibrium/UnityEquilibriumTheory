"""Wave BL1 (paper 1): things seen by the light of others. Who pays, and what does the sight tell about lasting?

Question (author, chat 2026-12-26, spoken: if a stone does not burn, it leaves no trace; how then can it be seen? Item 2 of
core/RESEARCH_DESIGN_TH_2026-12-26.md). Premise 6 counts only things seen by what they give off themselves.

Physics first. Put a stone in a closed box where walls, air and stone have one temperature. All of them glow. The stone sends out its own glow
and bounces the rest, and the two add up to just what the wall behind it sends. It cannot be seen. To be seen it must differ from what is behind
it, and that difference is usable energy that somebody provided. Guesses made before the calculation: (a) the evidence that a thing is there is
the usable energy of the light that arrives; (b) a thing that only bounces light never adds to it; (c) what such light tells is size and
whiteness, nothing about burning. All three held; (a) was partly known.

Setting. Light is counted in modes with n photons on average, of the chaotic kind (Bose spread). A thing that bounces the share r and is at the
temperature To sends n = r n_in + (1 - r) n_o. The background is at Tb with n_b. `evidence` is D = n ln(n/n_b) - (1 + n) ln((1 + n)/(1 + n_b)) per mode.

Results [AI derivation; core/05_tests/physics/test_borrowed_light.py]
B1. Two ways to be seen: n - n_b = (n_o - n_b) + r (n_in - n_o): by its own warmth, or by borrowed light. If all is at one temperature both are zero
    for every r and the thing cannot be told from the wall.
B2. Evidence is usable energy. With M modes the chance that the bare background passes for the thing falls as e^(-M D), the best any test can do (Stein), and
    k Tb D is the usable energy of that light among surroundings at Tb (wave NT1). So  evidence = usable energy received / (k Tb). Summed over
    colours and directions it is Petela's formula over k Tb. A shadow counts too: less light than the background is also usable energy.
B3. Who pays. For a thing at the temperature of the surroundings the light sent on never holds more usable energy than came in; the rest is burnt at the
    thing (sunlight that warms a stone). The stone uses energy of the Sun, not its own, and has no need of it. A stone
    that bounces 30 percent of direct sunlight among surroundings at 300 K sends on 23 percent of the usable energy and burns 77; even a white one burns 21, by scattering. So: whatever is seen by light, usable
    energy was spent somewhere, by the thing, by a lamp, or by whoever keeps it warmer or colder than its surroundings.
B4. What it tells. Borrowed light goes as (area) x (whiteness r) x (light that falls on it). The thing's burn, store and intake do not enter, so
    brightness says nothing about them. That it was there when the light bounced is all; its end is by hits or slow wear.
B5. How the seen lean. Lit by a far lamp near us (as far things in the solar system are, flux ~ r R^2/d^4) the weight in space is (r R^2)^(3/4); lit by its own
    star it is (r R^2)^(3/2). If bigger things last longer, life ~ R^q, with equal births per size, the seen go as life^(1 + 2 k/q), k = 3/4 or 3/2: they lean
    to the LONG-lived. Result 8 has the opposite lean for things seen by a burn that shortens life. Which way sight misleads depends on who pays.

Field. No sight in a box at one temperature: Kirchhoff, Gabor, Brillouin 1951 (through the Stanford Encyclopedia); no copies from light that comes evenly from all
sides, and some 10^8 copies of its place from a dust grain of one micrometre after a microsecond of sunlight: Riedel and Zurek 2010. Stein's lemma; Petela 1964;
size and whiteness bias of asteroid counts: Luu and Jewitt 1989, Mainzer and others 2011 (seen in search only). Every step is known or elementary. Gain if it
only matches: premise 6 gets its missing half with an equation, and the author's question gets an answer. Not UET-distinct.

Left out: seeing by pull or by touch (there the record at the viewer still needs a change that cannot be undone, Rovelli 2022, cited and not shown
here), laser light, colour and pattern, the viewer's own warmth, things that shine and bounce at once in different colours.
"""

from __future__ import annotations

import numpy as np
from scipy.integrate import quad

H_PLANCK, K_B, C_LIGHT, SIGMA = 6.62607015e-34, 1.380649e-23, 2.99792458e8, 5.670374419e-8


def photons(x):
    """Mean number per mode of black-body light, x = h f / k T."""
    x = np.asarray(x, float)
    return np.exp(-x) / -np.expm1(-x)


def sent(r, n_in, n_own):
    return r * n_in + (1 - r) * n_own


def evidence(n, z):
    """Nats per mode for telling light with n photons per mode from a background at Tb, z = h f / k Tb. The same as the usable energy of the
    mode over k Tb: (energy - k Tb x disorder) of n less that of the background."""
    n = np.asarray(n, float)
    m = np.where(n > 0, n, 1.0)
    disorder = np.where(n > 0, (1 + m) * np.log1p(m) - m * np.log(m), 0.0)
    return n * z - disorder - np.log(-np.expm1(-np.asarray(z, float)))


def flow(per_mode, T, dilution=1.0):
    """Sum of a per-mode quantity over all colours and one half-space of directions, per area and second (two polarizations).
    per_mode takes x = h f / k T; dilution is the share of the directions that is filled."""
    f = lambda x: x * x * per_mode(x)
    total = sum(quad(f, a, b, limit=400)[0] for a, b in zip((1e-9, 1, 5, 20), (1, 5, 20, 80)))
    return dilution * 2 * np.pi * (K_B * T / H_PLANCK) ** 3 / C_LIGHT**2 * total


def warm_body_evidence(T, Tb):
    """Nats per area and second from a black surface at T before a background at Tb."""
    return flow(lambda x: evidence(photons(x), x * T / Tb), T)


def petela(T, Tb):
    """Usable part of the light of a black surface at T among surroundings at Tb, per area and second."""
    return SIGMA * (T**4 - 4 / 3 * Tb * T**3 + Tb**4 / 3)


def stone(r, T_lamp, share, Tb):
    """A stone at the surrounding temperature Tb under a lamp of T_lamp that fills `share` of its sky; it scatters evenly over the half-space.
    Usable energy per area and second: (that comes in, that is sent on by bouncing, burnt at the stone)."""
    back = lambda x: photons(x * T_lamp / Tb)
    came = K_B * Tb * flow(lambda x: evidence(photons(x), x * T_lamp / Tb), T_lamp, share)
    falls = lambda x: share * photons(x) + (1 - share) * back(x)              # averaged over the stone's sky
    out = K_B * Tb * flow(lambda x: evidence(sent(r, falls(x), back(x)), x * T_lamp / Tb), T_lamp)
    return came, out, came - out


def seen_weight(R, r, lit_by_own_star, room=3):
    """Weight in a sample limited by faintness, for bounced light: farthest distance to the power `room`."""
    return (r * R * R) ** (room / (2 if lit_by_own_star else 4))
