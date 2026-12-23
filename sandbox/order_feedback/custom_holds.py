"""What holds the custom that holds the brake? (sandbox, L0, no claim; follows brake_let_go.py)

Physics in words
    A brake that is kept only because trouble is seen is let go in calm. A custom is kept because the others
    keep it. z is the share who keep it. To keep it is a burden e. What pulls a person to keep it is the share
    who already do (strength s). Keepers also put breakers right, and that takes effort only when there are
    breakers: a (1 - z). People leave and new ones come at rate nu; a newcomer is taught the custom with
    chance th. Nothing here looks at trouble, so calm cannot wear it down. What wears it down is newcomers
    who were not taught.

        dz/dt = k z (1 - z) [s z - e - a (1 - z)]  -  nu (1 - th) z

[AI derivation]
    1. Without turnover both "all keep" and "nobody keeps" hold; the divide is z_c = (e + a)/(s + a) (needs s > e).
    2. With turnover the custom holds exactly when  s > e  and  nu (1 - th) <= k (s - e)^2 / (4 (s + a)).
    3. At the edge the share is (1 + z_c)/2, more than half: it falls while most people still keep it.
    4. In a group of N the custom is lost by chance after a time that grows like exp(N x barrier).
    5. Joined to trouble X and brake b = B z (R20): trouble can lift z over the divide once; after that the calm
       no longer needs trouble to be seen.

Known pieces: Boyd, Gintis, Bowles and Richerson 2003 (cost of putting breakers right vanishes when they are
rare; fixed costs do not); two stable shares and a divide are standard in models of convention; lifetimes that
grow exponentially with size are standard for one-step processes (and for magnets).

Run: python sandbox/order_feedback/custom_holds.py   (about 15 s)
"""
import numpy as np
from scipy.integrate import solve_ivp
from scipy.special import logsumexp


def edge(k, s, e, a):
    """Largest loss through untaught newcomers, nu (1 - th), that the custom survives."""
    return k * (s - e) ** 2 / (4 * (s + a)) if s > e else 0.0


def end_share(k, s, e, a, loss, z0=1.0, t=1e5):
    f = lambda _, z: k * z * (1 - z) * (s * z - e - a * (1 - z)) - loss * z
    return solve_ivp(f, (0, t), [z0], method="LSODA", rtol=1e-10, atol=1e-13).y[0, -1]


def rates(N, k, s, e, a, nu, th):
    """One-step process: pairs meet and copy, more often the better off; leavers are replaced by newcomers."""
    n = np.arange(N + 1)
    z = n / N
    d = s * z - e - a * (1 - z)
    up = N * z * (1 - z) * k * (1 + d) / 2 + nu * N * (1 - z) * th * z
    dn = N * z * (1 - z) * k * (1 - d) / 2 + nu * N * z * (1 - th * z)
    return up, dn


def log_loss_time(N, **p):
    """ln of the mean time from everyone keeping it to nobody keeping it (exact sum for a one-step process)."""
    up, dn = rates(N, **p)
    lu, ld = np.log(up[1:N]), np.log(dn[1:N + 1])
    terms = []
    for i in range(1, N + 1):                      # time to go from i to i-1, summed over i
        c = np.concatenate([[0.0], np.cumsum(lu[i - 1:] - ld[i:])]) if i < N else np.array([0.0])
        terms.append(logsumexp(c) - ld[i - 1])
    return logsumexp(terms)


def simulate_loss(N, runs, rng, **p):
    up, dn = rates(N, **p)
    n, t = np.full(runs, N), np.zeros(runs)
    while (n > 0).any():
        live = n > 0
        u, d = up[n[live]], dn[n[live]]
        t[live] += rng.exponential(1 / (u + d))
        n[live] += np.where(rng.random(live.sum()) < u / (u + d), 1, -1)
    return t.mean(), t.std() / np.sqrt(runs)


def three_layers(s, loss=1e-6, w=1.0, e=1.0, a=0.2, k=0.05, B=2.0, m=1.0, D=1e-4, c=0.02, T=10.0, z0=0.45, t_end=6000.0):
    """Trouble X, memory of it Y, custom z that is itself the brake (b = B z). z is followed as l = logit z."""
    def f(t, q):
        lx, y, l = q
        x, z = np.exp(lx), 1 / (1 + np.exp(-l))
        return [2 * (m - B * z) - c * x + D / x, (x - y) / T,
                k * (w * y + s * z - e - a * (1 - z)) - loss * (1 + np.exp(l))]
    return solve_ivp(f, (0, t_end), [np.log(D), 0.0, np.log(z0 / (1 - z0))], method="LSODA", rtol=1e-8,
                     atol=1e-10, dense_output=True)


def tell(sol):
    t = np.linspace(0, sol.t[-1], 200001)
    x = np.exp(sol.sol(t)[0])
    z = 1 / (1 + np.exp(-sol.sol(t)[2]))
    late = t > 0.5 * t[-1]
    out = int(((x[1:-1] > x[:-2]) & (x[1:-1] >= x[2:]) & (x[1:-1] > 0.5)).sum())
    return f"outbreaks {out:3d}   late average trouble {x[late].mean():8.5f}   late share keeping {z[late].min():.2f} to {z[late].max():.2f}"


if __name__ == "__main__":
    rng = np.random.default_rng(11)
    print("1. Edge of holding, 200 random customs, loss 2 % under and 2 % over the formula")
    bad = 0
    for _ in range(200):
        e = rng.uniform(0.05, 1)
        s, a, k = e + rng.uniform(0.2, 2), rng.uniform(0, 1), rng.uniform(0.2, 2)
        L = edge(k, s, e, a)
        zc = (e + a) / (s + a)
        bad += not (end_share(k, s, e, a, 0.98 * L) >= (1 + zc) / 2 - 1e-6)
        bad += not (end_share(k, s, e, a, 1.02 * L) < 1e-3)
    print("   wrong:", bad)

    p = dict(k=1.0, s=0.6, e=0.2, a=0.1, nu=0.05, th=0.5)
    L = edge(p["k"], p["s"], p["e"], p["a"])
    print(f"2. How long a group keeps it by chance (loss {p['nu'] * (1 - p['th']):.3f}, edge {L:.3f})")
    Ns = np.array([10, 20, 40, 80, 160, 320, 640])
    lt = np.array([log_loss_time(N, **p) for N in Ns])
    for N, l in zip(Ns, lt):
        extra = ""
        if N <= 40:
            m, se = simulate_loss(N, 2000, rng, **p)
            extra = f"   by direct simulation {m:.0f} +- {se:.0f}"
        print(f"   N={N:4d}  mean time {np.exp(l):.3g}{extra}")
    print("   added ln(time) per person, last three steps:", np.round(np.diff(lt)[-3:] / np.diff(Ns)[-3:], 4))
    q = dict(p, nu=0.1)
    print(f"   with twice the newcomers (loss {0.05:.3f}):", ", ".join(f"N={N}: {np.exp(log_loss_time(N, **q)):.3g}" for N in (40, 160, 640)))

    print("3. Three layers: trouble, brake, custom (burden e = 1; 45 % keep it at the start, divide at 55 % for s = 2)")
    for name, kw in [("no mutual pull, s = 0            ", dict(s=0.0)),
                     ("pull weaker than burden, s = 0.8 ", dict(s=0.8)),
                     ("pull stronger, s = 2             ", dict(s=2.0)),
                     ("same, trouble not cared about, 60%", dict(s=2.0, w=0.0, z0=0.6)),
                     ("same, too many untaught newcomers", dict(s=2.0, loss=1.3 * edge(0.05, 2.0, 1.0, 0.2)))]:
        print(f"   {name} {tell(three_layers(**kw))}")
