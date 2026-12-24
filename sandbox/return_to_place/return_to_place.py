"""What does it take to go back to the same place in the universe? (sandbox, L0, no claim)

The author's words (2026-12-24): what cannot be returned to is not a spot on Earth but the real position in space;
to go back there the Earth would have to come back too.

Physics in words
    Leaving a place is free: a thing that drifts leaves it without using anything. Going back is not. A system
    with nothing outside it cannot shift itself from within: whatever its parts do, its centre of energy goes on
    at c^2 P/U. That is the law Einstein used in 1906 to show that energy has inertia: if light in a box carried
    none, the box could move itself by a cycle that leaves no other change. So a whole can only go back if it
    hands its motion to something else, which then does not go back.

    There is no absolute place in relativity. "Place" here means at rest in a frame that must be named; for the
    universe the frame in which the old light (CMB) looks the same all round. The event (that place, then) is
    never regained.

[AI derivation], c = 1. M moves at speed v from the place and must be brought to rest there. It has a partner mu
moving along with it (mu = 0: light only) and usable energy F, all in one lump of rest energy W = M + mu + F.
Afterwards M is at rest and the partner carries all the momentum:
        (g W - M)^2 - (g v W)^2 = mu^2      =>      F = (g - 1) M + sqrt(mu^2 + (g v M)^2) - mu
    partner far heavier than M :  F -> (g - 1) M            its own energy of motion, the least there is
    no partner, light only     :  F -> M (e^eta - 1)        about M v c: far more energy, but the least mass lost
    slow motion                :  F -> (1/2) M v^2 (1 + M/mu)
This only stops M. To come back over a distance as well, add the trip; however slow the trip, F is never less.

Known pieces: centre-of-energy theorem (Einstein 1906; Boyer 0812.1017), two-body kinematics, photon rocket.

Run: python sandbox/return_to_place/return_to_place.py   (a few seconds)
"""
import numpy as np

C = 299792458.0
V_SUN = 369.82e3          # Sun against the CMB, Planck 2018 (1807.06205)
M_EARTH, M_MOON = 5.972e24, 7.35e22
L_SUN, YEAR = 3.828e26, 3.156e7


def need(M, mu, v):
    """Usable energy (units of mass, c = 1) to stop M, handing its motion to a partner mu."""
    g = 1 / np.sqrt(1 - v * v)
    gm1 = g * g * v * v / (g + 1)
    p = g * v * M
    return gm1 * M + p * p / (np.sqrt(mu * mu + p * p) + mu)


def need_by_search(M, mu, v):
    """Same thing without the formula: least W for which the leftovers can make a partner of rest mass mu."""
    g = 1 / np.sqrt(1 - v * v)
    f = lambda W: np.sqrt(max((g * W - M) ** 2 - (g * v * W) ** 2, 0.0)) - mu
    lo, hi = g * M * (1 + 1e-15), 10 * (M + mu + 1)
    lo = M * g * (1 + v)
    if mu == 0:
        return lo - M
    for _ in range(200):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if f(mid) < 0 else (lo, mid)
    return hi - M - mu


def box_shift(kappa, E, cycles=1000, M=1.0, L=1.0):
    """Einstein's box: light E flies from A to B, then is carried back; kappa = inertia of energy in units E/c^2.

    Flight: the box recoils at u with M u = E (momentum of light, known without any inertia of energy) and the
    light meets the far end after L/(1 + u). Carrying back a load of mass kappa E over L moves a box of mass M by
    kappa E L/(M + kappa E) the other way. Nothing is put in to make the two agree.
    """
    x = 0.0
    for _ in range(cycles):
        u = E / M
        x -= u * L / (1 + u)
        x += kappa * E * L / (M + kappa * E)
    return x


def pushed_from_inside(rng, n=6, steps=2000, dt=0.01, drift=0.3):
    """Parts of a closed system push each other at random. Returns how far one part and the whole left free drift."""
    m = rng.uniform(1, 5, n)
    x = rng.normal(size=n)
    x0, c0 = x.copy(), (m @ x) / m.sum()
    v = np.full(n, drift)
    for _ in range(steps):
        i, j = rng.choice(n, 2, replace=False)
        q = rng.normal() * 0.1
        v[i] += q / m[i]
        v[j] -= q / m[j]
        x += v * dt
    free = drift * steps * dt
    return x[0] - x0[0] - free, (m @ x) / m.sum() - c0 - free


if __name__ == "__main__":
    rng = np.random.default_rng(3)
    print("1. Einstein's box after 1000 cycles, in units of 1000 E L/Mc^2")
    for k in (0.0, 0.5, 1.0, 1.5):
        print(f"   inertia of energy = {k:.1f} E/c^2 : box has moved itself " + ", ".join(
            f"{box_shift(k, E) / (1000 * E):+.6f} (E/Mc^2 = {E:.0e})" for E in (1e-2, 1e-4)))

    print("2. Formula for the energy to stop, against a search that does not use it")
    worst = 0.0
    for _ in range(5000):
        M, mu, v = 1.0, 10 ** rng.uniform(-3, 3), rng.uniform(0.01, 0.99)
        a, b = need(M, mu, v), need_by_search(M, mu, v)
        worst = max(worst, abs(a - b) / a)
    print(f"   largest relative difference in 5000 cases: {worst:.1e}")

    v = V_SUN / C
    g1 = 0.5 * V_SUN ** 2
    print(f"3. How far the chair has gone (against the CMB, {V_SUN/1e3:.0f} km/s)")
    print(f"   in one second {V_SUN/1e3:.0f} km, one minute {V_SUN*60/1e3:.3g} km, one hour {V_SUN*3600/1e3:.3g} km"
          f" ({V_SUN*3600/3.844e8:.1f} times the way to the Moon)")

    print("4. To bring back a person of 60 kg, and the whole Earth (stopping only)")
    for name, M in (("person", 60.0), ("Earth ", M_EARTH)):
        least = need(1.0, 1e9, v) * M * C ** 2
        light = need(1.0, 0.0, v) * M * C ** 2
        print(f"   {name}: pushing off something far heavier {least:.3g} J ({least/4.184e12:.2g} kt TNT, "
              f"{least/L_SUN/YEAR:.2g} yr of the Sun); alone, by light {light:.3g} J, "
              f"mass turned to light {light/C**2:.3g} kg")
    lost = need(1.0, 0.0, v) * M_EARTH
    print(f"   Earth alone: {lost/M_EARTH*100:.3f} % of its mass, {lost/M_MOON:.2f} of the Moon")

    print("5. Partner size (Earth-size M, slow motion): energy in units of its own energy of motion")
    for r in (0.01, 0.1, 1.0, 10.0, 1e6):
        print(f"   partner/M = {r:8g} : {need(1.0, r, v)/need(1.0, 1e12, v):.3f}")

    print("6. Usable energy per kg of common stores against what stopping needs per kg "
          f"({g1:.2e} J/kg)")
    for name, e in (("food fat", 3.8e7), ("petrol", 4.6e7), ("uranium fission", 8.0e13), ("hydrogen fusion", 6.4e14)):
        print(f"   {name:16s} {e:.1e} J/kg : {e/g1:.3g} of the need")

    print("7. What tells those inside that they have moved: the old light is warmer ahead")
    print(f"   T0 v/c = {2.7255 * v * 1e3:.2f} mK")

    print("8. Parts pushing each other from inside 2000 times: shift beyond free drift")
    for _ in range(3):
        one, whole = pushed_from_inside(rng)
        print(f"   one part {one:+.2f}, the whole {whole:+.1e}")
