"""What picks the edge of a system? Sandbox, L0 (topic 0.14; opened by R3C). Candidate: parts that share their store faster than they burn
it are one system; n(T) = number of slow modes of the exchange seen over a time T; a plateau of n(T) is an edge nobody has to choose."""
import numpy as np
from math import exp, sqrt, log

rng = np.random.default_rng(2)


def nested(rates=(1.0, 1e-2, 1e-4), b=3):
    """Exchange rates between b^len(rates) stores: `rates[l]` with partners that meet at level l."""
    n = b ** len(rates)
    K = np.zeros((n, n))
    for i in range(n):
        for j in range(n):
            if i != j:
                l = next(l for l in range(len(rates)) if i // b ** (l + 1) == j // b ** (l + 1))
                K[i, j] = rates[l] / b ** (l + 1)
    return K


def chain(n=27, d=1.0):
    K = np.zeros((n, n))
    for i in range(n - 1):
        K[i, i + 1] = K[i + 1, i] = d
    return K


def slow_modes(K, T):
    lam = np.linalg.eigvalsh(np.diag(K.sum(1)) - K)
    return int((lam * T < 1).sum())


def death_times(K, F, P, steps=4000):
    """Stores with burn P each and exchange K, dead at 0 (then out of the exchange)."""
    F, n = F.copy(), len(F)
    tau, t, d, alive = F.mean() / P, 0.0, np.full(len(F), np.nan), np.ones(len(F), bool)
    while alive.any():
        h = min(tau / steps, 0.02 / (K.sum(1).max() + 1e-300)) if K.sum(1).max() * tau < 4000 else tau / steps
        idx = np.where(alive)[0]
        L = K[np.ix_(idx, idx)]
        L = np.diag(L.sum(1)) - L
        w, V = np.linalg.eigh(L)
        E = (V * np.exp(-w * h)) @ V.T
        while True:  # exact exchange over h, then burn
            F[idx] = E @ F[idx] - P * h
            t += h
            dead = idx[F[idx] <= 0]
            if len(dead):
                d[dead], alive[dead] = t, False
                break
    return d


def survive_one(g, F, s):
    return 1 - exp(-2 * g * F / s**2)


def survive_pool(g, F, s, n, rho):
    return 1 - exp(-2 * n * g * F / (s**2 * (1 + (n - 1) * rho)))


def sim_pool(g, F, s, n, rho, k, T, dt=0.005, reps=4000):
    """Fraction of members alive at T when n stores exchange at rate k (k = inf: one store)."""
    x, alive = np.full((reps, n), float(F)), np.ones((reps, n), bool)
    for _ in range(int(T / dt)):
        z = sqrt(rho) * rng.standard_normal((reps, 1)) + sqrt(1 - rho) * rng.standard_normal((reps, n))
        x = np.where(alive, x + g * dt + s * sqrt(dt) * z, 0.0)
        m = alive.sum(1, keepdims=True)
        mean = x.sum(1, keepdims=True) / np.maximum(m, 1)
        x = np.where(alive, mean + (x - mean) * (0.0 if np.isinf(k) else exp(-k * dt)), 0.0)
        alive &= x > 0
    return alive.mean()


if __name__ == "__main__":
    print("1. number of systems seen over a time T")
    Ts = [10.0**p for p in np.arange(-1, 6.01, 0.5)]
    print("   T       ", *[f"{T:8.2g}" for T in Ts])
    print("   nested  ", *[f"{slow_modes(nested(), T):8d}" for T in Ts])
    print("   even    ", *[f"{slow_modes(chain(), T):8d}" for T in Ts])
    print("2. who dies together? share of the spread of death times left inside a group (0 = one system, about 1 = separate)")
    K = nested()
    for P in (1.0, 1e-1, 1e-2, 1e-3, 1e-4, 1e-5, 1e-6):
        a = []
        for _ in range(12):
            F = np.exp(0.3 * rng.standard_normal(27))
            d, d0 = death_times(K, F, P) * P, F
            # spread of death times inside a group relative to the spread without exchange
            a.append([np.mean([d[i:i + g].std() for i in range(0, 27, g)]) / np.mean([d0[i:i + g].std() for i in range(0, 27, g)]) for g in (3, 9, 27)])
        a = np.mean(a, 0)
        print(f"   life F/P {1/P:8.0e}: groups of 3 {a[0]:.2f}  of 9 {a[1]:.2f}  all 27 {a[2]:.2f}   slow modes {slow_modes(K, 1/P)}")
    print("3. two stores, half-difference 0.5 of the mean: how far apart they die against k * life (1 = as without exchange)")
    for kt in (0.01, 0.1, 0.3, 1, 3, 10, 100):
        d = death_times(np.array([[0, kt / 2], [kt / 2, 0]]), np.array([1.5, 0.5]), 1.0)
        print(f"   k life {kt:6}: gap {(d.max()-d.min()):.3f}")
    print("4. surplus g=0.1, store 1, noise 0.5: chance to last for ever (one, then n sharing at once), by common part rho of the shocks")
    g, F, s = 0.1, 1.0, 0.5
    print("   alone", round(survive_one(g, F, s), 3))
    for rho in (0, 0.1, 0.5, 1):
        print(f"   rho {rho}:", {n: round(survive_pool(g, F, s, n, rho), 3) for n in (2, 3, 10, 100)}, "limit", round(1 - exp(-2 * g * F / (s**2 * rho)), 3) if rho else 1)
    T = 60.0
    print("   simulated to T=60, n=3:", {(rho, k): round(float(sim_pool(g, F, s, 3, rho, k, T)), 3) for rho in (0, 0.5) for k in (0.0, 0.03, 0.1, 0.3, 1.0, 10.0, np.inf)})
    print("5. no surplus (g=-0.1): members alive at T (store 1 lasts 10 on average)")
    for T in (5, 10, 20, 30):
        print(f"   T={T}: alone {sim_pool(-.1, F, s, 3, 0, 0.0, T):.3f}  sharing 3 {sim_pool(-.1, F, s, 3, 0, np.inf, T):.3f}")
    print("6. edges that fields already draw, as two equal times")
    GMe, GMs, au = 3.986004418e14, 1.32712440018e20, 1.495978707e11
    rH = au * (GMe / GMs / 3) ** (1 / 3)
    print(f"   Hill: GM/r^3 = 3 Omega^2 -> Earth {rH/1e9:.3f} million km; inner period / year = {1/sqrt(3):.3f}; at 0.5 rH {sqrt(.125/3):.2f}, at 0.7 rH {sqrt(.343/3):.2f}")
    for n, r in (("Moon", 384400e3),):
        print(f"   {n}: {r/rH:.2f} rH, inner/outer period {sqrt((r/rH)**3/3):.3f}")
