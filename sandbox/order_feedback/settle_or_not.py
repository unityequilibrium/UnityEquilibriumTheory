"""When does order made by the parts settle, lock in, or never settle? (sandbox, L0, no claim)

Physics in words
    Parts make an order (rolls in water, power among monkeys, a price trend, a city's traffic). The order lives
    on a support (heat difference, fights not worth picking, money still to be spent, free road). The order
    acts back on that support. Four numbers decide what follows, near the state where both could stand still:
        h  how fast the order helps itself on (h > 0) or brakes itself (h < 0)
        g  how strongly the support feeds the order (g > 0)
        u  how strongly the order uses the support up (u > 0) or builds it (u < 0)
        k  how fast the support comes back by itself (k > 0)
    and one more: d, how old the news about the support is when the order reacts to it.

        da/dt = h a + g s(t - d)          ds/dt = -u a - k s        (small departures from standing still)

Known mathematics (trace and determinant; activator and inhibitor; delayed negative feedback). Nothing here is
special to UET. SW5 (C_SW5_SELF_SUPPLY) is the case h = -inv_k E, u = c - a s'(E)/tau, k = 1/tau.

[AI derivation]
    d = 0:  the standing state holds exactly when  h < k  and  h k < g u.
            h k > g u : a saddle; it leaves for another state and stays there (lock-in, two states)
            h k < g u and h > k : pushed away while turning; if growth is bounded it never settles
    d > 0:  (l - h)(l + k) + g u exp(-l d) = 0. On the edge l = i w:
                (w^2 + h^2)(w^2 + k^2) = (g u)^2,   tan(w d) = w (k - h)/(w^2 + h k)
            Old news acts as self-help: for small d the edge is  h + g u d = k (first order in d).
            If the order brakes itself and |h| k > g u, no age of news can unsettle it.

Run: python sandbox/order_feedback/settle_or_not.py   (about 10 s)
"""
import numpy as np


def kind(h, k, gu):
    """What the linear law says at d = 0."""
    if h * k > gu:
        return "lock-in"
    return "settles" if h < k else "never settles"


def critical_delay(h, k, gu):
    """Smallest age of news that unsettles a state which is stable at d = 0; inf if none does."""
    b, c = h * h + k * k, h * h * k * k - gu * gu
    if c >= 0:
        return np.inf
    w = np.sqrt((-b + np.sqrt(b * b - 4 * c)) / 2)
    return np.arctan2(w * (k - h), w * w + h * k) / w


def run(h, k, g, u, d=0.0, t_end=400.0, dt=0.005, a0=0.01):
    """The same law with a bounded order (-a^3). Returns the order's path (midpoint rule, delay by table)."""
    n, m = int(t_end / dt), int(round(d / dt))
    a, s = np.empty(n + 1), np.empty(n + 1)
    a[0], s[0] = a0, 0.0

    def old(i):
        return s[i - m] if i >= m else 0.0

    for i in range(n):
        so = old(i) if m else s[i]
        ka, ks = h * a[i] + g * so - a[i] ** 3, -u * a[i] - k * s[i]
        am, sm = a[i] + dt / 2 * ka, s[i] + dt / 2 * ks
        so = 0.5 * (old(i) + old(i + 1)) if m else sm
        a[i + 1] = a[i] + dt * (h * am + g * so - am ** 3)
        s[i + 1] = s[i] + dt * (-u * am - k * sm)
    return a


def seen(a):
    """Read the last quarter; a swing that is still shrinking (slow settling) is not counted as never settling."""
    q = len(a) // 4
    tail, before = a[-q:], a[-2 * q:-q]
    if np.ptp(tail) > 1e-3 and np.ptp(tail) > 0.9 * np.ptp(before):
        return "never settles"
    held = abs(tail.mean()) > 1e-3 and np.ptp(tail) < 0.1 * abs(tail.mean())
    return "lock-in" if held else "settles"


def lorenz_edge(sigma, b=8 / 3, r_max=2000.0):
    """First r at which the steady rolls of Lorenz 1963 lose stability, from eigenvalues; inf if none."""
    for r in np.concatenate([np.linspace(1.01, 60, 1200), np.geomspace(60, r_max, 400)]):
        x = np.sqrt(b * (r - 1))
        j = [[-sigma, sigma, 0], [1, -1, -x], [x, x, -b]]
        if np.linalg.eigvals(j).real.max() > 1e-9:
            return r
    return np.inf


if __name__ == "__main__":
    rng = np.random.default_rng(23)

    print("1. Rule against eigenvalues, 20000 random systems")
    wrong = 0
    for h, k, gu in zip(rng.uniform(-2, 2, 20000), rng.uniform(0.01, 2, 20000), rng.uniform(-3, 3, 20000)):
        ev = np.linalg.eigvals([[h, 1.0], [-gu, -k]])
        truth = "settles" if ev.real.max() < 0 else ("lock-in" if ev.real.min() < 0 else "never settles")
        wrong += truth != kind(h, k, gu)
    print(f"   disagreements: {wrong}")

    print("2. Rule against the full bounded law, started from a small push")
    for name, h, k, g, u in [
        ("brakes itself, uses support    ", -0.5, 0.3, 1.0, 1.0),
        ("helps itself slower than return", 0.2, 0.5, 1.0, 1.0),
        ("helps itself faster than return", 0.5, 0.2, 1.0, 1.0),
        ("helps itself more than it uses ", 1.0, 0.8, 1.0, 0.3),
        ("brakes itself, builds support  ", -0.2, 0.3, 1.0, -0.5),
    ]:
        print(f"   {name} h={h:+.1f} k={k:.1f} gu={g * u:+.1f}  rule: {kind(h, k, g * u):13s} run: {seen(run(h, k, g, u))}")

    print("3. Old news: exact edge, first-order edge (k - h)/gu, and the full law just below and above")
    for h, k, gu in [(-0.5, 0.3, 1.0), (0.2, 0.5, 1.0), (0.0, 0.1, 1.0), (-0.5, 0.3, 0.14)]:
        dc = critical_delay(h, k, gu)
        if np.isinf(dc):
            print(f"   h={h:+.1f} k={k:.1f} gu={gu:.2f}  no age unsettles it; run at d=20: {seen(run(h, k, 1.0, gu, d=20.0))}")
            continue
        lo, hi = seen(run(h, k, 1.0, gu, d=0.9 * dc)), seen(run(h, k, 1.0, gu, d=1.1 * dc))
        print(f"   h={h:+.1f} k={k:.1f} gu={gu:.2f}  edge {dc:.3f}, first order {(k - h) / gu:.3f};"
              f" 10% younger: {lo}; 10% older: {hi}")

    print("4. Rolls in Lorenz 1963: does slow flow (small sigma) unsettle them, as in real fluids?")
    for sigma in (0.02, 0.7, 3.0, 5.0, 10.0):
        r = lorenz_edge(sigma)
        b = 8 / 3
        f = sigma * (sigma + b + 3) / (sigma - b - 1) if sigma > b + 1 else np.inf
        print(f"   sigma={sigma:5.2f}  steady rolls lost at r = {r:.2f}  (formula {f:.2f})")

    print("5. Direct numerical/30-mode study of Mishra et al. 2010, table 1: range of steady rolls against Prandtl number")
    p = np.array([0.02, 0.005, 0.002, 0.0002])
    rt = np.array([1.01139, 1.000683, 1.00012, 1.000018]) - 1
    print("   (r_t - 1)/P^2 =", np.round(rt / p ** 2, 1), " their text: about 30")
