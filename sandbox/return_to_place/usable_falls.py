"""Why does usable energy only fall, when energy itself never does? (sandbox, L0, no claim)

Physics in words
    Energy that has left is still there, all of it. It can be used again only by whoever can still get at it. Take the
    region from which something can still come back to a body before it is too late. As time goes on that region only
    shrinks: whatever can still be done later could have been planned now, by waiting. So what can be used only falls.
    It really falls, and for good, when the region does shrink, and that takes one of the three things that made a place
    unreachable in R24: space expands, the body must burn to live and so has an end, or it is running away.
    With none of them, and walls that send everything back, nothing is lost for good.

Usable energy of a state in a region R against surroundings at temperature T: F = T D(state in R || thermal in R), D the
relative entropy. D never grows when the region gets smaller (Lindblad, Uhlmann); that is all the proof needs.
    end of life at time L            region |x - x0| < L - t
    expanding space, for ever        region |x - x0| < conformal time left, 1/(a H): the same shape as an end of life
    running away close to light      region x > x0 + t

Model: a chain of masses and springs between two walls (speed of sound 1 = "light"), at temperature T, with a pulse on
top. Everything is Gaussian, so F is worked out exactly with no sampling. A check of a known theorem in a known model.

Known pieces: horizon second law by the same step (Wall 1105.3445; Casini 0804.2182); second law from limited access
(Duncan & Semura cond-mat/0703235; Druilhe, Entropy 28, 704, 2026); a region of access that only shrinks (Buchholz &
Roberts; Frohlich 1912.00726).

Run: python sandbox/return_to_place/usable_falls.py   (well under a minute)
"""
import numpy as np

N, T = 240, 0.3
K = 2 * np.eye(N) - np.eye(N, k=1) - np.eye(N, k=-1)       # walls: ends held still
W2, U = np.linalg.eigh(K)
W = np.sqrt(W2)
COTH = 0.5 / np.tanh(W / (2 * T))
XX = (U * (COTH / W)) @ U.T
PP = (U * (COTH * W)) @ U.T
SITE = np.arange(N)
MID = N // 2


def usable(R, x, p):
    """F = T D for the pulse (x, p) seen only through the sites R."""
    R = np.asarray(R)
    if R.size == 0:
        return 0.0
    X, P = XX[np.ix_(R, R)], PP[np.ix_(R, R)]
    e, V = np.linalg.eigh(X)
    A, Ai = (V * np.sqrt(e)) @ V.T, (V / np.sqrt(e)) @ V.T
    s, O = np.linalg.eigh(A @ P @ A)
    nu = np.sqrt(s)
    g = np.log((nu + 0.5) / (nu - 0.5)) / (2 * nu)
    a, b = O.T @ (Ai @ x[R]), O.T @ (A @ p[R])
    return T * float(a @ (s * g * a) + b @ (g * b))


def at(x, p, t):
    a, b = U.T @ x, U.T @ p
    return U @ (a * np.cos(W * t) + b * np.sin(W * t) / W), U @ (b * np.cos(W * t) - a * W * np.sin(W * t))


def energy(x, p):
    return float(p @ p + x @ K @ x) / 2


def main():
    x0, p0 = np.exp(-((SITE - MID) / 5.0) ** 2 / 2), np.zeros(N)
    E = energy(x0, p0)
    ball = lambda r: SITE[np.abs(SITE - MID) < r]
    cases = {
        "for ever, reaches all": lambda t: SITE,
        "for ever, reaches 30": lambda t: ball(30),
        "end of life at 100": lambda t: ball(100 - t),
        "running away": lambda t: SITE[SITE > MID - 20 + t],
    }
    times = (0, 20, 40, 60, 80, 99, 160, 240)
    print("total energy (never changes):", " ".join(f"{energy(*at(x0, p0, t)) / E:.6f}" for t in times[::3]))
    print("\nusable energy / total energy at time")
    print(" " * 24 + "".join(f"{t:>8}" for t in times))
    for name, reg in cases.items():
        print(f"{name:<24}" + "".join(f"{usable(reg(t), *at(x0, p0, t)) / E:8.4f}" for t in times))

    print("\nsmall steps: largest rise from one step to the next (share of the total)")
    for name, reg in cases.items():
        f = [usable(reg(t), *at(x0, p0, t)) / E for t in range(0, 241, 4)]
        print(f"   {name:<24}{max(np.diff(f)):+.1e}")

    rng = np.random.default_rng(3)
    worst, n = -1.0, 0
    for _ in range(60):                                    # any pulse, any region shrinking at least as fast as light
        k = rng.integers(2, 25)
        x = U[:, :k] @ (rng.normal(size=k) / W[:k])
        p = U[:, :k] @ rng.normal(size=k)
        e, t, lo, hi, last = energy(x, p), 0, 0, N, None
        while hi - lo > 12:
            f = usable(np.arange(lo, hi), *at(x, p, t)) / e
            worst, last, n = max(worst, f - last) if last is not None else worst, f, n + 1
            dt = int(rng.integers(2, 25))
            t, lo, hi = t + dt, lo + dt + int(rng.integers(0, 6)), hi - dt - int(rng.integers(0, 6))
    print(f"\n60 random pulses, regions shrinking at random but never slower than light: {n} looks, largest rise {worst:+.1e}")


if __name__ == "__main__":
    main()
