"""Sandbox (L0): the law of near layers against published numbers that had been seen before. No claim, no verdict.

Wright et al. 2001 (PNAS 98, 14027), Table 1 and text: own period tau, imposed day T, observed period of those who were not held, 1.5 lux.
Roenneberg et al. 2007, as quoted in Front. Physiol. 10, 944 (2019), Fig. 3: delay of sleep on free days per degree of longitude in one time zone.
"""

import importlib
import sys

import numpy as np
from scipy.optimize import minimize_scalar

sys.path.insert(0, ".")
ny = importlib.import_module("core.03_lanes.persistence.uet_near_layers")
HELD = {"18G6": 23.88, "1814": 23.92, "1983": 24.06, "19A4": 24.12}                              # T = 24.0
SLIP = {"18G1": (24.0, 24.36, 24.27), "1916": (24.6, 23.77, 23.87), "18J5": (24.6, 23.93, 24.02), "1922": (24.6, 24.16, 24.34),
        "19A9": (24.6, 24.20, 24.34), "1947": (24.6, 24.23, 24.40)}
SLOPE = 11.12                                                                                    # h of phase per h of own period


def w(T):
    return 2 * np.pi / T


def pull_from_slope(tau=np.array(list(HELD.values()))):
    """K (rad/h) for which the straight line through asin(d/K) at the four held people has the published slope."""
    lo, hi = np.abs(w(tau) - w(24)).max() * 1.0001, 0.05
    for _ in range(80):
        K = (lo + hi) / 2
        s = -np.polyfit(tau, ny.lead(w(tau) - w(24), K) * 24 / (2 * np.pi), 1)[0]
        lo, hi = (K, hi) if s > SLOPE else (lo, K)
    return K


if __name__ == "__main__":
    K = pull_from_slope()
    print("K = %.4f rad/h; largest difference of period it holds at T = 24: +- %.3f h" % (K, K * 24**2 / (2 * np.pi)))
    miss, null = [], []
    for name, (T, tau, seen) in SLIP.items():
        d = w(tau) - w(T)
        law = 2 * np.pi / (w(T) + ny.slip(d, K))
        miss.append(seen - law)
        null.append(seen - tau)
        print(name, "T", T, "own", tau, "seen", seen, "law %.2f" % law, "held?" if ny.held(d, K) else "")
    print("rms miss: law %.3f h, 'own period unchanged' %.3f h" % tuple(np.sqrt(np.mean(np.square(v))) for v in (miss, null)), "| without 18G1: %.3f, %.3f" % tuple(np.sqrt(np.mean(np.square(v[1:]))) for v in (miss, null)))
    def off(H, who=SLIP):
        k = H * 2 * np.pi / 24**2
        return np.sqrt(np.mean([(seen - 2 * np.pi / (w(T) + ny.slip(w(tau) - w(T), k))) ** 2 for T, tau, seen in (SLIP[n] for n in who)]))

    H = minimize_scalar(off, bounds=(0, 0.355), method="bounded").x
    k = H * 2 * np.pi / 24**2
    tau = np.array(list(HELD.values()))
    print("set on the six who slipped: holds +- %.2f h, rms miss %.3f h; slope for the held then %.1f (published %.1f)" % (H, off(H), -np.polyfit(tau, ny.lead(w(tau) - w(24), k) * 24 / (2 * np.pi), 1)[0], SLOPE))
    for place, s in (("country", 3.8), ("town 300-500 thousand", 2.6), ("large city", 1.5)):
        x = s / 4
        print(place, "weight of the Sun %.2f, society pulls %.2f times the Sun" % (x, (1 - x) / x), "| if society itself moves 2.3 min per degree: weight %.2f" % ((s - 2.3) / (4 - 2.3)))
