"""Two starving types on one pool of their own ash, from the store balance of wave OS1. Sandbox, L0. Written and committed BEFORE the data of doi
10.64898/2026.05.19.726047 (Gough et al. 2026) were opened; its abstract and truncated search passages have been seen (2026-11-30, 2026-12-01).

Balance of OS1 without births: a type with mean own store e loses members at the rate g with   g e = P - c R    (steady shape),
pool (fast):  R sum c N = sum F g N  (F: what one dead member gives back). Same c, F and e for both types (one strain, two histories):
    g_i = G(x) + K (g_i alone - G(x)),   G(x) = x g_1 + (1-x) g_2 (alone, x = share of type 1),   K = 1 + F/e.
So the difference g_2 - g_1 = K (g_2 alone - g_1 alone) at every ratio (while g_1 > 0); the rare fast-burner dies at g_1 + K (g_2 - g_1);
both curves are linear in the share x, that is sigmoid in log(N1/N2); g_1 reaches 0 at x0 = 1 - g_1/[(K - 1)(g_2 - g_1)] if that is above 0."""
import numpy as np

A1, A2 = 1.0, 1.3  # death rates alone (example; not read from anywhere)


def law(x, K, a1=A1, a2=A2):
    G = x * a1 + (1 - x) * a2
    return G + K * (a1 - G), G + K * (a2 - G)


def shape(v, s, E, n=300):
    """Loss rate and mean store of members with drift v, noise s, dead at 0, full at E (cannot hold more), no births."""
    dx = E / n
    x = (np.arange(n) + .5) * dx
    D = s * s / 2
    A = np.zeros((n, n))
    for i in range(1, n):
        l, r = v / 2 + D / dx, v / 2 - D / dx
        A[i - 1, i - 1] -= l / dx; A[i - 1, i] -= r / dx; A[i, i - 1] += l / dx; A[i, i] += r / dx
    A[0, 0] -= 2 * D / dx**2
    w, V = np.linalg.eig(A)
    i = w.real.argmax()
    p = np.abs(V[:, i].real); p /= p.sum()
    return -w[i].real, p @ x


def mixture(x, P1, P2, F, s, E):
    """Solve the pool for R (c = 1) with loss rates from the full shape; returns g1, g2."""
    from scipy.optimize import brentq
    f = lambda R: R - F * (x * shape(R - P1, s, E)[0] + (1 - x) * shape(R - P2, s, E)[0])
    R = brentq(f, 0.0, 20 * max(P1, P2), xtol=1e-9)
    return shape(R - P1, s, E)[0], shape(R - P2, s, E)[0]


if __name__ == "__main__":
    print("law, alone 1.0 and 1.3: share of type 1 -> (g1, g2)")
    for K in (2, 5, 10):
        print(f"  K={K}:", {x: tuple(round(float(max(v, 0)), 2) for v in law(x, K)) for x in (0.01, 0.2, 0.5, 0.8, 0.99)}, " difference", round(K * .3, 2))
    print("full shape (own store diffuses, dead at 0): is the difference the same at every ratio? P1=1, P2=1.3, F=4")
    for s, E in ((1.0, 1.0), (0.7, 1.0), (1.5, 1.0)):
        out = []
        for x in (0.02, 0.2, 0.5, 0.8, 0.98):
            g1, g2 = mixture(x, 1.0, 1.3, 4.0, s, E)
            out.append(tuple(round(float(v), 3) for v in (g1, g2, g2 - g1)))
        a1, a2 = mixture(1.0, 1.0, 1.3, 4.0, s, E)[0], mixture(0.0, 1.0, 1.3, 4.0, s, E)[1]
        print(f"  s={s}: alone {a1:.3f} {a2:.3f} |", out)
