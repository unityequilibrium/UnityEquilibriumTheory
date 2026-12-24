"""One body is done; the energy is not: what those who come later can still use (sandbox, L0, no claim)

The author (2026-12-24): energy only changes; when a mass has decayed away its energy is still in the universe and
what interacts later can still use it; going up against gravity can draw on energy from elsewhere.

Physics in words
    "Usable" is not a property of the energy alone. It says how far the energy is from what surrounds the one who
    would use it. Light from the Earth is useless on the Earth, where all is as warm as that light, and nearly all of
    it is usable to someone in cold space. So what is over for one is a source for another, later and elsewhere.
    Each passing-on keeps all the energy; what stops being usable is the heat it leaves, T_c for each unit of disorder
    made, T_c the coldest place that can take the waste.
    A body holds place by its energy (held_place.py), so when another takes the energy up, the place goes with it.

    usable share of light of temperature T among surroundings T_c :  1 - (4/3) x + (1/3) x^4,  x = T_c/T  (Petela 1964)
    used by all, one after another, + T_c x disorder made = usable at the start      (only if users KEEP the work they gain;
        users that burn it hand it on as heat and it is used again: core/03_lanes/persistence/uet_passed_on.py, result 4)
    place: A loses E/(2 rho_L c^2), B gains the same when it takes E up; light on the way holds for itself, and fades

Run: python sandbox/return_to_place/passed_on.py   (a few seconds)
"""
import numpy as np
from scipy.integrate import quad

from usable_falls import MID, SITE, T, at, energy, usable


def share(Th, Tc):
    x = Tc / Th
    return 1 - 4 * x / 3 + x ** 4 / 3


def share_from_photons(Th, Tc):
    """The same share without the formula: T_c times the relative entropy of the photon gas, over its energy."""
    n = lambda x, t: np.exp(-x / t) / -np.expm1(-x / t)
    def d(x):
        a, b = n(x, Th), n(x, Tc)
        if a < 1e-290:
            return 0.0
        lr = -x / Th - np.log1p(-np.exp(-x / Th)) + x / Tc + np.log1p(-np.exp(-x / Tc))     # ln(a/b)
        lq = np.log1p(-np.exp(-x / Tc)) - np.log1p(-np.exp(-x / Th))                          # ln((1+a)/(1+b))
        return x * x * (a * lr - (1 + a) * lq)
    D = quad(d, 0, 60 * Th, limit=500, points=[Tc, Th])[0]
    return Tc * D / quad(lambda x: x ** 3 * n(x, Th), 0, 60 * Th, limit=500)[0]


def main():
    sun, earth, sky = 5772.0, 255.0, 2.725
    print("1. how much of the light is usable, and to whom")
    for name, Th in (("sunlight", sun), ("light the Earth sends out", earth)):
        for who, Tc in (("on the Earth, 255 K", earth), ("in cold space, 2.725 K", sky)):
            chk = share_from_photons(Th / Tc, 1.0) if Th > Tc else 0.0
            print(f"   {name:<26} {who:<24} {share(Th, Tc):8.2%}   (counted photon by photon {chk:8.2%})")
    P = 1361 * (1 - 0.306) * np.pi * 6.371e6 ** 2
    print(f"   the Earth takes up and sends out {P:.3g} W")

    print("\n2. one after another: heat handed down through users who waste at random")
    rng = np.random.default_rng(5)
    worst, shares = 0.0, []
    for _ in range(20000):
        k = rng.integers(1, 7)
        temps = np.concatenate([[1.0], np.sort(rng.uniform(0.05, 1, k))[::-1], [0.05]])
        Q, used, S = 1.0, [], 0.0
        for a, b in zip(temps[:-1], temps[1:]):
            w = rng.random() * Q * (1 - b / a)
            S += (Q - w) / b - Q / a
            used.append(w)
            Q -= w
        worst = max(worst, abs(sum(used) + 0.05 * S - 0.95))
        shares.append(sum(used[1:]) / 0.95)
    print(f"   used by all + T_c x disorder = usable at the start: worst miss {worst:.1e};"
          f" the later ones got {np.mean(shares):.0%} of it on average, up to {max(shares):.0%}")

    print("\n3. the pulse of usable_falls.py, seen by two who each reach 30 sites round themselves")
    x0, p0 = np.exp(-((SITE - MID) / 5.0) ** 2 / 2), np.zeros(SITE.size)
    E = energy(x0, p0)
    A, B = SITE[abs(SITE - MID) < 30], SITE[abs(SITE - MID - 75) < 30]
    for t in (0, 25, 50, 75, 90):
        s = at(x0, p0, t)
        print(f"   time {t:>3}: sender {usable(A, *s) / E:.3f}   the later one {usable(B, *s) / E:.3f}")

    print("\n4. going up on energy from elsewhere")
    g, c = 9.81, 299792458.0
    print(f"   1 kg of water, 1 km up: {g * 1000:.0f} J, taken from sunlight, usable again on the way down;")
    print(f"   turning it to vapour takes {2.45e6:.3g} J, {2.45e6 / (g * 1000):.0f} times more, given back as heat where the rain forms")
    print(f"   place that goes with one joule, from the one who sends to the one who takes: {1 / (2 * 5.845e-27 * c * c) / 1e9:.2f} cubic km")


if __name__ == "__main__":
    main()
