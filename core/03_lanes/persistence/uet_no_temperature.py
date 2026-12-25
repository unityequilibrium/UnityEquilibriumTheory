"""Wave NT1 (paper 1): do the premises hold for things that have no temperature?

Question (the last one left open by wave PL1; the author said to go on). Wind, laser light, a gas so thin that its particles hardly meet, a set of
atoms pumped upwards: none of them has a temperature of its own. The premises speak of usable energy and results 7 and 10 divide by a
temperature. Whose temperature is needed?

Physics first. A temperature says how energy is spread when everything has had time to share. Without sharing one must give the spread itself.
Usable energy is how far a thing is from its surroundings, so it needs the spread in the thing and the temperature of the place where
waste goes, not a temperature of the thing. Guesses made before the calculation: (a) the premises still hold; (b) putting in an average
temperature gives too little usable energy; (c) it breaks when the surroundings have no single temperature. All three held, (c) with
a repair that was already in the paper: count the warmer part of the surroundings as a source.

Results (k_B = 1, spread q over states of energy e, dump at T0) [AI derivation; core/05_tests/physics/test_no_temperature.py]
N1. F = sum q (e + T0 ln q) + T0 ln sum exp(-e/T0) = T0 D(q || thermal at T0) >= 0. No temperature of the thing appears.
N2. Of all spreads with the same energy the thermal one has the least F. An average temperature therefore gives F too small, never too large; for
    wind of 10 m/s by a factor of more than eight thousand. So limits on life computed from it are too short, and "it lived longer than
    its store allows, so it was fed" may be wrong.
N3. The balance holds for surroundings with several temperatures T_j and any spread:
        dF/dt = sum_j (1 - T0/T_j) q_j - T0 (disorder made per time),    disorder made >= 0,
    q_j the heat coming in from part j. With T0 the coldest part every heat that comes in from a warmer part is an intake. With one temperature
    and nothing coming in F never grows, for any spread. With two, F can grow from zero, and at rest there is still a burn.
N4. Without a place to dump, less can be got: only what comes from putting the most filled states lowest, W = sum q e - sum q(sorted) e(sorted) <= F. A
    thing can hold much and give nothing. For a thin gas with T1 across and T2 along a magnetic field W = T1 + T2/2 - (3/2)(T1^2 T2)^(1/3)
    per particle. This is the "what can be drawn in time" of assumption 9 with sharing switched off.
N5. Light: with n photons per mode the disorder is (1+n) ln(1+n) - n ln n per mode. Laser light is usable in full to one part in 10^9 or better.
    Sunlight scattered by a white cloud keeps its energy and loses part of its use, though nothing was absorbed.
N6. Trace (premise 6) and results 7 and 10: burn/T is the disorder left outside; T is that of the dump. For a user without a temperature the
    disorder it makes is counted directly; the limit of result 10 is a sum of such amounts and does not change.

Field. Relative entropy as the most work from any state: Procaccia and Levine 1976, Hasegawa and others 2010, Esposito and Van den Broeck 2011; work without
a dump: ergotropy (Allahverdyan and others 2004), Gardner 1963 for plasmas, never above the Helmholtz free energy (Helander and Mackenbach 2024);
light without a temperature: Landsberg and Tonge 1980; attempts to define a temperature away from equilibrium: Puglisi and others 2017. The field already answers the question.
Gain if it only matches: the premises are free of a hidden assumption, and the paper says which temperature is meant. Not UET-distinct.

Left out: star clusters, held by a pull of long reach that has no outside to dump into; coherence between quantum states; surroundings that
remember (wave PL1, M1); one single run of a small thing (wave SM1).
"""

from __future__ import annotations

import numpy as np
from scipy.integrate import quad
from scipy.optimize import brentq

H_OVER_K = 4.799243073e-11     # s K
H_PLANCK = 6.62607015e-34
SUN_DILUTION = 2.165e-5        # share of the sky's light-gathering that the Sun's disc fills, sin^2 of its angular radius


def _xlogx(q):
    q = np.asarray(q, float)
    return np.where(q > 0, q * np.log(np.where(q > 0, q, 1.0)), 0.0)


def thermal(e, T):
    w = -np.asarray(e, float) / T
    w = np.exp(w - w.max())
    return w / w.sum()


def usable(q, e, T0):
    e = np.asarray(e, float)
    a = -e / T0
    return float(np.dot(q, e) + T0 * _xlogx(q).sum() + T0 * (a.max() + np.log(np.exp(a - a.max()).sum())))


def average_temperature(q, e):
    """Temperature of the thermal spread with the same energy; negative if more than half way up."""
    e = np.asarray(e, float)
    E, span = np.dot(q, e), np.ptp(e)
    b = brentq(lambda b: np.dot(thermal(e, 1 / b) if b else np.full(len(e), 1 / len(e)), e) - E, -600 / span, 600 / span, xtol=1e-14)
    return 1 / b


def without_dump(q, e):
    return float(np.dot(q, e) - np.dot(np.sort(q)[::-1], np.sort(e)))


def rates(e, speed, T):
    """Jumps b -> a at speed[a, b] (symmetric), driven by surroundings at T."""
    e = np.asarray(e, float)
    W = speed * np.exp(-(e[:, None] - e[None, :]) / (2 * T))
    np.fill_diagonal(W, 0)
    return W


def balance(q, e, parts, T0):
    """parts: list of (T_j, speed_j). Returns dq/dt, intake, burn."""
    e = np.asarray(e, float)
    dq, intake, made = np.zeros(len(e)), 0.0, 0.0
    for T, speed in parts:
        W = rates(e, speed, T)
        J = W * q[None, :]
        net = J - J.T
        flow = net.sum(axis=1)
        dq += flow
        intake += (1 - T0 / T) * np.dot(flow, e)
        on = W > 0
        made += 0.5 * np.sum(net[on] * np.log(J[on] / J.T[on]))
    return dq, intake, T0 * made


def two_way_gas_without_dump(T1, T2):
    return T1 + T2 / 2 - 1.5 * (T1 * T1 * T2) ** (1 / 3)


def two_way_gas_usable(T1, T2, T0):
    f = lambda T: 0.5 * (T - T0 - T0 * np.log(T / T0))
    return 2 * f(T1) + f(T2)


def wind_usable(v):
    return v * v / 2


def warmth_usable(energy, T0, cv=718.0):
    """The same energy per kilogram, held as warmth of still air."""
    d = energy / cv
    return cv * (d - T0 * np.log1p(d / T0))


def light_disorder(n):
    n = np.asarray(n, float)
    seen = n > 1e-300
    m = np.where(seen, n, 1.0)
    return np.where(seen, np.log1p(m) + m * np.log1p(1 / m), 0.0)


def beam(power, frequency, width, T0):
    """One polarization, one direction: photons per mode, temperature of a black body as bright, share of the energy that is not usable."""
    n = power / (H_PLANCK * frequency * width)
    x = H_OVER_K * frequency
    n0 = 1 / np.expm1(x / T0)
    free = lambda m: m * x - T0 * light_disorder(m)
    return n, x / np.log1p(1 / n), 1 - (free(n) - free(n0)) / ((n - n0) * x)


def scattered_light_share(T, dilution, T0):
    """Usable share of black-body light of T with its photons per mode thinned by `dilution`, where it outshines the surroundings at T0."""
    def mode(y):                                    # y = h f / k T
        n, z = dilution / np.expm1(y), y * T / T0
        n0 = np.exp(-z) / -np.expm1(-z)
        if n <= n0:
            return 0.0
        a = lambda m: m * y - (T0 / T) * light_disorder(m)
        return y * y * (a(n) - a(n0))
    F = quad(mode, 1e-6, 60, limit=500, points=[0.1, 0.5, 1, 3, 10])[0]
    return F / (dilution * np.pi**4 / 15)
