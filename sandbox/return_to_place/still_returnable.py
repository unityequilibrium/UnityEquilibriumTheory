"""What is left to burn, where one can still go back to, and what one sees: one law (sandbox, L0, no claim)

Physics in words
    A body that nothing feeds changes its four-momentum p only by what it sends out:  D p / d tau = -k,
    k the four-momentum sent out per unit of its own time (light, or slower). In the body's own frame
        -dm/dtau = energy sent out          (Einstein: the mass that goes is the energy that leaves)
        m * acceleration = momentum sent out, never more than the energy sent out
    So  integral of acceleration <= ln(M/M0): all the turning, stopping and coming back a body can still do is
    fixed by how much it can still burn. The same k is the light by which others see it.
    M: rest energy now. M0: what cannot be burnt. F = M - M0: what can (an upper bound on usable energy).

In space that expands at a constant rate H (de Sitter; c = 1) motion against the background dies out as 1/a, so
stopping is free, but home drifts off. [AI derivation] A body at rest far from home, all burnt at once to rapidity y:
        farthest place it can still reach, as a proper distance now   d = tanh(y/2) / H
    alone, sending out light only : y = ln(M/M0)     =>  d = q / H           q = F / (F + 2 M0)
    pushing on something far heavier: cosh y - 1 = F/M0  =>  d = sqrt(q) / H
    any partner lies between. Light itself: d = 1/H, the event horizon.
Home is seen with redshift z = H d. So home is still within reach only while  z < q  (alone), z < sqrt(q) (pushed).
No later burning does better: V = x + tanh((y + Y)/2)/(H a), Y the rapidity still to be had, never grows, because
tanh y <= tanh(y + Y). That holds for any direction of the burning (speed and Y bound the way).

Known pieces: rocket equation and least fuel in curved spacetime (Ackeret 1946; Henriques & Natario 1105.5235, first
part: burn, fall freely, burn), reach with unlimited fuel (Heyl astro-ph/0509268; Ord 2104.01191).

Run: python sandbox/return_to_place/still_returnable.py   (about ten seconds; more on a busy machine)
"""
import numpy as np
from scipy.integrate import quad
from scipy.optimize import brentq

from return_to_place import need

C = 299792458.0
GLY = 9.4607e24
H0 = 67.4e3 / 3.0857e22                 # Planck 2018
OM = 0.315
OL = 1 - OM
M_SUN, L_SUN, YEAR = 1.989e30, 3.828e26, 3.156e7


# ---- 1. the law: burning bounds the change of motion
def random_burn(rng, n=60, aimed=False):
    """A body in empty space sends out random bundles of light and slow matter; returns (rapidity gained, ln M/M0)."""
    p = np.array([1.0, 0, 0, 0])
    for _ in range(n):
        m = np.sqrt(p[0] ** 2 - p[1:] @ p[1:])
        e = m * rng.uniform(0, 0.05)                      # energy sent out, body frame
        d = rng.normal(size=3) + np.array([rng.uniform(0, 3), 0, 0])
        k3 = e * np.array([1.0, 0, 0]) if aimed else e * rng.uniform(0, 1) * d / np.linalg.norm(d)
        u = p / m                                          # boost k into the frame we started in
        kk = u[1:] @ k3
        k0 = u[0] * e + kk
        k = np.concatenate([[k0], k3 + u[1:] * (kk / (u[0] + 1) + e)])
        p = p - k
    m = np.sqrt(p[0] ** 2 - p[1:] @ p[1:])
    return np.arccosh(max(p[0] / m, 1.0)), -np.log(m)


# ---- 2. reach in expanding space
def reach(y, E, a1=np.inf):
    """Comoving distance (a = 1 now, units of c/H0) fallen through from rapidity y; E(a) = H/H0."""
    s = np.sinh(y)
    # b = 1/a : dx = s db / (E sqrt(1/b^2 + s^2))
    return quad(lambda b: s * b / (E(1 / b) * np.sqrt(1 + (s * b) ** 2)), 1 / a1 if np.isfinite(a1) else 0, 1,
                epsabs=0, epsrel=1e-11, limit=400)[0]


def fly(schedule, dirs, Y, steps=10000, amax=400.0):
    """Follow a body in de Sitter space (H = 1) that spends rapidity budget Y by `schedule` over ln a, in 2 directions."""
    ln = np.linspace(0, np.log(amax), steps)
    h = ln[1] - ln[0]
    w = np.zeros(2)                                        # sinh(rapidity) vector
    x = np.zeros(2)
    for i in range(steps - 1):
        dY = Y * schedule[i]
        if dY > 0:
            g = np.sqrt(1 + w @ w)
            n = dirs[i]
            # add a boost of rapidity dY along n in the body frame
            wn = w @ n
            w = w * np.cosh(dY) + n * np.sinh(dY) + w * (wn / (g + 1)) * np.sinh(dY) if (w @ w) > 0 else n * np.sinh(dY)
        a = np.exp(ln[i] + h / 2)
        wm = w * np.exp(-h / 2)
        x += wm / np.sqrt(1 + wm @ wm) / a * h
        w = w * np.exp(-h)
    a = amax
    return np.linalg.norm(x), np.tanh(np.arcsinh(np.linalg.norm(w)) / 2) / a


def main():
    rng = np.random.default_rng(1)
    r = np.array([random_burn(rng) for _ in range(5000)])
    print("1. rapidity gained <= ln(M/M0): broken in", int((r[:, 0] > r[:, 1] + 1e-9).sum()), "of 5000 random burns;"
          " largest share used", round(float((r[:, 0] / r[:, 1]).max()), 3))
    y, b = random_burn(rng, aimed=True)
    print(f"   all light, all one way: share used {y / b:.9f}")

    ds = lambda a: 1.0
    print("\n2. farthest place still reachable, units of c/H (constant H)")
    print("   F/M0      alone: integral      q          big partner: integral   sqrt(q)")
    for f in (1e-3, 0.1, 1.0, 10.0, 1e3):
        q = f / (f + 2)
        print(f"   {f:<8g}  {reach(np.log(1 + f), ds):.9f}  {q:.9f}   {reach(np.arccosh(1 + f), ds):.9f}  {np.sqrt(q):.9f}")
    worst = 0
    for _ in range(2000):                                  # any partner lies between q and sqrt(q)
        f, mu = 10 ** rng.uniform(-3, 2), 10 ** rng.uniform(-4, 4)
        v = np.tanh(brentq(lambda y: need(1.0, mu, np.tanh(y)) - f, 1e-12, 12))
        d = np.tanh(np.arctanh(v) / 2)
        q = f / (f + 2)
        worst = max(worst, q - d, d - np.sqrt(q))
    print("   2000 partners of any size: worst step outside [q, sqrt q] =", f"{worst:.1e}")

    print("\n3. is burning all at once the best? spend the same budget in other ways (H = 1)")
    n = 10000
    for Y in (0.2, 1.0, 3.0):
        best = 0.0
        for j in range(12):
            sch = np.zeros(n)
            if j == 0:
                sch[0] = 1
            else:
                idx = rng.integers(0, int(n * rng.uniform(0.02, 0.5)), size=rng.integers(1, 40))
                np.add.at(sch, idx, rng.random(len(idx)))
                sch /= sch.sum()
            ang = np.zeros(n) if j % 2 == 0 else rng.normal(0, 0.6, n)
            dirs = np.stack([np.cos(ang), np.sin(ang)], 1)
            x, rest = fly(sch, dirs, Y)
            if j == 0:
                first = x + rest
            else:
                best = max(best, x + rest)
        print(f"   budget {Y}: law {np.tanh(Y / 2):.5f}  all at once {first:.5f}  best of 11 other ways {best:.5f}")

    print("\n4. the window shuts without burning: at rest at distance d0, time left = ln(d/d0)/H")
    for f, d0 in ((1.0, 0.1), (0.1, 0.01)):
        q = f / (f + 2)
        print(f"   F/M0 = {f}, d0 = {d0} c/H: {np.log(q / d0):.2f}/H")

    print("\n5. our universe (matter and a constant dark energy, Planck 2018)")
    E = lambda a: np.sqrt(OM / a ** 3 + OL)
    unit = C / H0 / GLY
    dist = lambda z: quad(lambda s: 1 / np.sqrt(OM * (1 + s) ** 3 + OL), 0, z, epsabs=0, epsrel=1e-10)[0]
    seen = lambda d: brentq(lambda z: dist(z) - d, 0, 5)
    light = quad(lambda b: 1 / E(1 / b), 0, 1)[0]
    print(f"   light: {light * unit:.2f} billion light years, redshift {seen(light):.2f}")
    sun = L_SUN * 1e10 * YEAR / (M_SUN * C ** 2)
    for name, f in (("oil, 4.5e7 J/kg", 4.5e7 / C ** 2), ("Sun, ten billion years of light", sun),
                    ("half of it can be burnt", 1.0), ("all but a thousandth", 999.0)):
        al, pu = reach(np.log1p(f), E), reach(np.arccosh(1 + f) if f > 1e-6 else np.sqrt(2 * f), E)
        q = f / (f + 2)
        print(f"   {name}: F/M0 = {f:.3g}; alone {al * unit * 1e3:.4g} million ly, z {seen(al):.3g} (q = {q:.3g});"
              f" big partner {pu * unit * 1e3:.4g} million ly, z {seen(pu):.3g} (sqrt q = {np.sqrt(q):.3g})")
    print(f"   Sun: top speed from its own light {np.tanh(np.log1p(sun)) * C / 1e3:.0f} km/s; it moves at 370 km/s")

    print("\n6. a body that must burn at least p to stay whole, empty space, slow: farthest place reached alive")
    print("   units F^2/(2 M0 p); Q = share of F burnt at once on top of the needed burning")
    for Q in (0.0, 0.25, 0.5, 0.75):
        T = 1 - Q
        t = np.linspace(0, T, 200001)
        aimed = np.trapezoid(Q + t, t) * 2                 # needed burning aimed backwards too
        lost = np.trapezoid(np.full_like(t, Q), t) * 2     # needed burning goes out all round
        print(f"   Q = {Q}: aimed {aimed:.4f} (1 - Q^2 = {1 - Q * Q:.4f}),  not aimed {lost:.4f}")


if __name__ == "__main__":
    main()
