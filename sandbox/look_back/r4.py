"""R4: what the pieces so far can and cannot do for topics 0.1 and 0.3. Sandbox, L0. Sizes against what is needed."""
import numpy as np
from math import exp, log, log10, pi

KPC, GYR = 3.0857e16, 3.15576e16  # km, s


def orbits(R_kpc, v, age=13.8):
    return v * age * GYR / (2 * pi * R_kpc * KPC)


def left(x):
    """Store left at death, death rate h, life of the whole store tau, x = h tau: (share emptied, mean share of store left over all deaths)."""
    return exp(-x), 1 - (1 - exp(-x)) / x


def simulate_left(x, n=400000, seed=0):
    t = np.random.default_rng(seed).exponential(1 / x, n)
    return (t >= 1).mean(), np.maximum(1 - t, 0).mean()


def starve(T, y=1.0):
    """Gas store with use rate 1 (time in depletion times), steady before: inflow keeps gas 1 and metallicity y. Supply cut for T, then the
    rest is taken away. Mass and metal of the stars made after the cut, closed box: Z_gas = y (1 + t)."""
    t = np.linspace(0, T, 20001)
    sfr = np.exp(-t)
    m = np.trapezoid(sfr, t)
    return m, np.trapezoid(sfr * y * (1 + t), t) / m if T > 0 else y


if __name__ == "__main__":
    print("0.1: settled? orbits in 13.8 Gyr at 220 km/s:", {R: round(orbits(R, 220), 1) for R in (8, 30, 100, 292, 494)})
    R = 30
    print("     light across 30 kpc against an orbit:", (R * 3261.6) / (2 * pi * R * KPC / 220 / GYR * 1e9))
    print("     speed error of 10 and 20 percent is", [round(1 - (1 - x) ** 2, 2) for x in (0.1, 0.2)], "of the mass; needed at 5 times the seen mass:", 0.8)
    need = 5 * log10(73.04 / 67.4)
    print("0.3: H0 73.04 against 67.4 needs", round(need, 3), "mag; at 0.030 mag/Gyr age difference", round(need / 0.030, 1), "Gyr")
    print("     all star-forming calibrators against half passive Hubble flow (2.2 and 6.0 Gyr):", 0.03 * 3.8 * 0.5, "mag, H0", round(73.04 * 10 ** (-0.03 * 3.8 * 0.5 / 5), 1))
    print("store left at death by h tau:", {x: (tuple(round(v, 3) for v in left(x)), tuple(round(float(v), 3) for v in simulate_left(x))) for x in (0.1, 0.5, 1, 2, 5)})
    print("starving galaxy: T (depletion times), extra stars / gas, their metallicity over y:", {T: tuple(round(float(v), 2) for v in starve(T)) for T in (0.01, 0.5, 1, 2, 4)})
    for f in (0.5, 1.0, 2.0):  # gas over stars at the cut; stars before have mean metallicity 0.8 y as an example
        print("   gas/stars at the cut", f, "rise of stellar metallicity (dex):", {T: round(log10((0.8 + f * starve(T)[0] * starve(T)[1]) / (1 + f * starve(T)[0]) / 0.8), 3) for T in (0.01, 0.5, 1, 2, 4)})
