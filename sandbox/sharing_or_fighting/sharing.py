"""Sharing a store against fighting over it. Sandbox, L0 (topic 0.14, after R2C/HS1 and R3D).

n members, each brings store F, surplus g, noise s (common part rho); one merged store x with drift n g and variance n s^2 (1 + (n-1) rho);
the whole ends at 0 or by chance at rate b. Each can draw at most M. A member that only thinks of itself draws where its own V'(x) < 1; a
group that agrees draws where the sum n V has slope 1, so V' = 1/n. Both are one threshold a with
  below a: V = A (e^(p x) - e^(-q x)), drift n g;   above a: V = M/b - B e^(-r (x-a)), drift n (g - M)."""
import numpy as np
from math import exp, sqrt, log
from scipy.optimize import brentq

rng = np.random.default_rng(3)


def merged_var(s, n, rho):
    return n * s * s * (1 + (n - 1) * rho)


def rates(mu, var, b):
    q = sqrt(mu * mu + 2 * b * var)
    return (q - mu) / var, (q + mu) / var  # growing, decaying


def solve(g, s, b, M, n, rho=0.0, agree=False):
    """Threshold a and value function of one member."""
    var = merged_var(s, n, rho)
    p, q = rates(n * g, var, b)
    r = rates(n * (g - M), var, b)[1]
    slope = 1 / n if agree else 1.0
    # above: V'(a) = B r = slope; V(a) = M/b - slope/r ; below: V'(a)/V(a) = h(a)
    Va = M / b - slope / r
    if Va <= 0:
        a = 0.0
    else:
        h = lambda a: (p * exp(p * a) + q * exp(-q * a)) / (exp(p * a) - exp(-q * a))
        f = lambda a: h(a) - slope / Va
        hi = 1e-9
        while f(hi) > 0 and hi < 1e6:
            hi *= 1.5
        a = brentq(f, 1e-12, hi) if hi < 1e6 else np.inf
    if a == 0.0:
        return a, (lambda x: M / b * (1 - exp(-r * x)))
    A = Va / (exp(p * a) - exp(-q * a))
    return a, (lambda x: A * (exp(p * x) - exp(-q * x)) if x <= a else M / b - slope / r * exp(-r * (x - a)))


def simulate(a, x0, g, s, b, M, n, rho, dt=0.001, reps=20000, dev=None):
    """Mean discounted draw of member 1 when all use threshold a (member 1 uses dev if given)."""
    x, got, sd = np.full(reps, float(x0)), np.zeros(reps), sqrt(merged_var(s, n, rho) * dt)
    for i in range(int(8 / b / dt)):
        on = x > 0
        u, u1 = M * (x > a), M * (x > (a if dev is None else dev))
        got += on * u1 * dt * exp(-b * i * dt)
        z = rng.standard_normal(reps)
        x = np.where(on, x + (n * g - (n - 1) * u - u1) * dt + sd * z, 0.0)
        x = np.maximum(x, 0)
    return got.mean(), got.std() / sqrt(reps)


def exchange_fate(F, P, k, dt=1e-4):
    """Two stores, flow k (F_i - F_j)/2 from the larger (k > 0) or to the larger (k < 0); returns both death times."""
    F, d, t = np.array(F, float), np.full(2, np.nan), 0.0
    while np.isnan(d).any():
        al = np.isnan(d)
        fl = k * (F[1] - F[0]) / 2 * dt if al.all() else 0.0
        F[0] += fl
        F[1] -= fl
        if al.all() and F.min() < 0:  # nothing can be taken beyond what is there
            j = F.argmin()
            F[1 - j] += F[j]
            F[j] = 0
        F = np.where(al, F - P * dt, 0)
        t += dt
        d[(F <= 1e-12) & al] = t
    return d


if __name__ == "__main__":
    g, b, F = 1.0, 0.2, 1.0
    print("g=1, b=0.2, F=1 (gam = 5). value per member: alone | agreed | each for itself; threshold of the merged store")
    for s in (0.3, 1.0, 2.0, 3.0):
        for M in (1.5, 3, 10):
            v1 = solve(g, s, b, M, 1)[1](F)
            row = []
            for n, rho in ((2, 0), (5, 0), (20, 0), (5, .5), (5, 1)):
                ac, Vc = solve(g, s, b, M, n, rho, True)
                ar, Vr = solve(g, s, b, M, n, rho)
                row.append(f"n{n} rho{rho}: {Vc(n*F)/v1:.2f}/{Vr(n*F)/v1:.2f} (a {ac:.1f}/{ar:.1f})")
            print(f" s={s} M={M:4}: alone {v1:.2f}(a {solve(g,s,b,M,1)[0]:.1f}) | " + " | ".join(row))
    print("check by simulation: n=5 s=2 M=3 rho=0")
    for agree in (True, False):
        a, V = solve(g, 2.0, b, 3, 5, 0, agree)
        print("  agree" if agree else "  self ", round(V(5), 3), "simulated", np.round(simulate(a, 5, g, 2.0, b, 3, 5, 0), 3))
    a, V = solve(g, 2.0, b, 3, 5, 0)
    print("  nobody gains alone:", {round(f * a, 2): np.round(simulate(a, 5, g, 2.0, b, 3, 5, 0, dev=f * a)[0], 3) for f in (0.2, 0.6, 1, 1.5, 2.5)}, "a", round(a, 2))
    print("largest M at which a merged store of selfish members beats living alone (s, n, rho):")
    for s in (0.5, 1, 2, 3):
        out = []
        for n, rho in ((2, 0), (5, 0), (20, 0), (5, .5)):
            f = lambda M: solve(g, s, b, M, n, rho)[1](n * F) - solve(g, s, b, M, 1)[1](F)
            Ms = np.geomspace(1.01, 1000, 160)
            pos = [m for m in Ms if f(m) > 0]
            out.append(f"n{n} rho{rho}: {max(pos):.1f}{'+' if max(pos) > 990 else ''}" if pos else f"n{n} rho{rho}: none")
        print(f"  s={s}: ", "; ".join(out))
    print("buffer the agreed group keeps, total, for large M (de Finetti): private a, merged a by rho")
    for s in (1, 2):
        ab = lambda n, rho: (lambda p, q: 2 / (p + q) * log(q / p))(*rates(n * g, merged_var(s, n, rho), b))
        print(f"  s={s}: private {ab(1,0):.2f};", {(n, rho): round(ab(n, rho), 2) for n in (2, 5, 20) for rho in (0, .5, 1)})
    print("two stores 1.5 and 0.5, burn 1: death times by exchange k (k<0 goes to the larger); sum = total store / burn")
    for k in (50, 1, 0, -1, -50):
        d = exchange_fate((1.5, .5), 1.0, k)
        print(f"  k={k}: {d.round(3)} sum {d.sum():.3f}")
