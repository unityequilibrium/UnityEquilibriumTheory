"""A group that looks only at itself drifts as one, and nobody inside can tell (sandbox, L0, no claim)

Joins R19-R21 (order, brake, custom) to R22 (the place we cannot return to).

Physics in words
    If everything inside a system depends only on differences between its parts, then shifting all parts alike
    changes nothing inside. From that one symmetry two things follow together:
        nothing inside can SEE the shift   (no inside measurement shows it), and
        nothing inside can UNDO the shift  (pushes come in pairs, the centre keeps its motion).
    What cannot be returned to and what cannot be observed are two faces of the same symmetry. Only a message
    from outside shows the shift, and only a hold on something outside undoes it.

    The same holds for people who go by one another. b_i is how strict person i is. K: how strongly each goes by
    the others. v: the slow letting go of R20 (v = r e). Of the N, n also look at a mark outside the group with
    strength c, by news of age d.
        db_i/dt = K (mean b - b_i) - v  [ - c (b_i(t - d) - B)  for the n who look out ]  + s x noise

[AI derivation]
    1. Rank: with inside pushes and inside measurements only, the centre and its speed are neither reachable nor
       visible; the missing direction is the same vector (1, ..., 1).
    2. n = 0: the spread settles at s sqrt((1 - 1/N)/(2K)) and the mean goes at -v for every K. Going by one
       another keeps people together, not in place.
    3. n > 0: the mean stands at  B - v [ 1/(f c) + 1/(f K) - 1/K ],  f = n/N.
    4. v = 0: the mean wanders; it is off by A after a time N (A/s)^2, only in proportion to N. The exponential
       life of R21 needs a choice with a gap (keep it or not); a custom of degree has none.
    5. Old news: with K large the hold on the mark swings when f c d > pi/2 (R19).

Known pieces: relativity of uniform motion; momentum and translation (Noether); relative and absolute feedback
(Bamieh et al. 1112.4011: "the mean mode is unobservable"); free modes of a broken continuous symmetry (Toner and
Tu cond-mat/9804180); few informed animals steer many (Couzin et al. 2005).

Run: python sandbox/return_to_place/drift_together.py   (about 40 s; "a" or "b" runs one half)
"""
import sys

import numpy as np


def hold(N, n, K, c, v, B=0.0):
    f = n / N
    return B - v * (1 / (f * c) + 1 / (f * K) - 1 / K)


def group(N, n, K, c, v, s, rng, t_end, dt=0.01, B=0.0, d=0.0, runs=1, stop=None):
    """Euler-Maruyama. Returns times, mean of the group, spread; or first time |mean - B| > stop."""
    b = np.full((runs, N), B, dtype=float)
    lag = int(round(d / dt))
    past = [b[:, :n].copy()] * (lag + 1)
    steps, means, spread = int(t_end / dt), [], []
    out = np.full(runs, np.nan)
    for i in range(steps):
        m = b.mean(axis=1, keepdims=True)
        db = K * (m - b) - v
        if n:
            db[:, :n] -= c * (past[0] - B)
        b = b + db * dt + s * np.sqrt(dt) * rng.normal(size=b.shape)
        if n:
            past = past[1:] + [b[:, :n].copy()]
        if stop is not None:
            hit = np.isnan(out) & (np.abs(b.mean(axis=1) - B) > stop)
            out[hit] = (i + 1) * dt
            if not np.isnan(out).any():
                break
        elif i % 10 == 0:
            means.append(b.mean(axis=1).copy())
            spread.append(b.std(axis=1).copy())
    return out if stop is not None else (np.array(means), np.array(spread))


def ranks(N, rng):
    """N bodies on a line, random masses, pushes only in pairs, measurements only of differences."""
    m = rng.uniform(1, 3, N)
    A = np.block([[np.zeros((N, N)), np.eye(N)], [np.zeros((N, 2 * N))]])
    pairs = [(i, j) for i in range(N) for j in range(i + 1, N)]
    push = np.zeros((2 * N, len(pairs)))
    look = np.zeros((len(pairs), 2 * N))
    for k, (i, j) in enumerate(pairs):
        push[N + i, k], push[N + j, k] = 1 / m[i], -1 / m[j]
        look[k, i], look[k, j] = 1, -1
    reach = np.linalg.matrix_rank(np.hstack([push, A @ push]))
    see = np.linalg.matrix_rank(np.vstack([look, look @ A]))
    one = np.r_[np.ones(N), np.zeros(N)]
    centre = np.r_[m, np.zeros(N)]
    return reach, see, 2 * N, np.abs(np.vstack([look, look @ A]) @ one).max(), np.abs(centre @ np.hstack([push, A @ push])).max()


def trouble(K, n, N=12, c=0.1, B=2.0, m=1.0, r=0.05, w=1.0, e=1.0, T=10.0, D=1e-4, t_end=3000.0, dt=0.01):
    """R20's trouble, with a brake that is the mean of N people going by one another. Followed in ln X."""
    b = m + np.linspace(-0.3, 0.3, N)
    lx, y, tot, top, late = np.log(1.2), 1.0, 0.0, 0.0, 0
    steps = int(t_end / dt)
    for i in range(steps):
        x = np.exp(lx)
        mean = b.mean()
        db = K * (mean - b) + r * (w * y - e)
        db[:n] += c * (B - b[:n])
        lx += dt * (2 * (m - mean) + D / x)
        y += dt * (x - y) / T
        b = b + dt * db
        if i > steps // 3:
            tot, top, late = tot + x, max(top, x), late + 1
    return tot / late, top, b.max() - b.min()


if __name__ == "__main__":
    rng = np.random.default_rng(5)
    part = sys.argv[1] if len(sys.argv) > 1 else "all"

    if part in ("all", "a"):
        print("1. Bodies pushing in pairs and measuring only differences")
        for N in (3, 6, 10):
            a, b, full, x, y = ranks(N, rng)
            print(f"   N={N:2d}: reachable {a} of {full}, visible {b} of {full}; shift of all parts alike seen inside: {x:.0e}; "
                  f"pull on the centre from inside: {y:.0e}")

        print("2. Going by one another (v = 0.1, s = 0.3, nobody looks out)")
        for K in (0.5, 2.0, 8.0):
            mean, sp = group(200, 0, K, 0, 0.1, 0.3, rng, 60.0)
            print(f"   K={K:3.1f}: spread {sp[len(sp)//2:].mean():.3f} (law {0.3*np.sqrt((1-1/200)/(2*K)):.3f});"
                  f"  the whole went {mean[-1, 0]:+.2f} in 60 (law {-0.1*60:+.2f})")

        print("3. Some look at a mark outside (N = 200, K = 2, c = 1, v = 0.1)")
        for n in (0, 2, 10, 20, 100):
            mean, _ = group(200, n, 2.0, 1.0, 0.1, 0.0, rng, 1500.0 if n == 2 else 400.0, dt=0.02)
            law = "never stops" if n == 0 else f"{hold(200, n, 2.0, 1.0, 0.1):+.3f}"
            print(f"   {n:3d} of 200 look out: stands at {mean[-1, 0]:+.3f}   (law {law})")

        print("4. No drift, only noise (s = 1): time until the whole is off by 1")
        for N in (5, 10, 20, 40):
            t = group(N, 0, 2.0, 0, 0.0, 1.0, rng, 4000.0, dt=0.01, stop=1.0, runs=300)
            print(f"   N={N:3d}: {np.nanmean(t):6.1f} +- {np.nanstd(t)/np.sqrt(300):.1f}   (law {N})")

    if part in ("all", "b"):
        print("5. Old news from the mark (everyone looks out, K = 20, c = 1): edge at age pi/2 = 1.571")
        for d in (1.4, 1.75):
            b = 0.1
            hist = [b] * (int(d / 0.005) + 1)
            tops = []
            for i in range(int(200 / 0.005)):
                b -= 0.005 * hist[0]
                hist = hist[1:] + [b]
                tops.append(abs(b))
            print(f"   age {d}: largest swing late {max(tops[-4000:]):.2e} (began at 0.1)")

        print("6. R20 again: the brake is the mean of 12 people (average trouble without a mark should be e/w = 1)")
        for K, n in ((1.0, 0), (20.0, 0), (1.0, 4), (1.0, 8), (1.0, 12)):
            a, top, sp = trouble(K, n)
            law = hold(12, n, K, 0.1, 0.05, B=2.0) if n else float("-inf")
            print(f"   K={K:4.1f}, {n:2d} look at the mark: average {a:7.4f}, largest {top:7.2f}, people differ by {sp:.2f};"
                  f"  calm brake by the law {law:.2f} (needs > 1)")
