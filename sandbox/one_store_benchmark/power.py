"""How well would the criteria of the R9 card tell the laws apart? Invented rates and errors; no data. Sandbox, L0."""
import numpy as np
from scipy.optimize import minimize_scalar

rng = np.random.default_rng(6)
A1, A2 = 1.0, 1.3


def os1(x, K):
    G = x * A1 + (1 - x) * A2
    return np.maximum(G + K * (A1 - G), 0), G + K * (A2 - G)


def linear_ratio(x, K):  # prediction A of LT1 with c1 = c2, capped at K A2; winner stops dying
    r = x / (1 - x)
    return A1 / (1 + (1 - x) / x), np.minimum(A2 * (1 + r), K * A2)


def birth(x, K):  # B: saturating between alone and a limit
    return A1 * x + 0.3 * A1 * (1 - x), A2 + (K - 1) * A2 * x / (x + 0.1)


def none(x, K):
    return np.full_like(x, A1), np.full_like(x, A2)


def chi(y, m, e):
    return float((((y - m) / e) ** 2).sum())


def verdict(x, y1, y2, rel, extra):
    """K from the loser's curve alone, then the winner's curve and the difference are foretold."""
    e1, e2 = np.hypot(rel * np.maximum(y1, .1), extra * np.abs(A2 - A1)), np.hypot(rel * y2, extra * np.abs(A2 - A1))
    K = minimize_scalar(lambda K: chi(y2, os1(x, K)[1], e2), bounds=(1, 60), method="bounded").x
    m1, m2 = os1(x, K)
    n = len(x)
    c_lose, c_win = chi(y2, m2, e2) / (n - 1), chi(y1, m1, e1) / n
    return K, c_lose, c_win


if __name__ == "__main__":
    for n in (4, 6, 9):
        x = 1 / (1 + 10 ** np.linspace(1.5, -1.5, n))
        for rel in (0.05, 0.10, 0.2):
            out = {}
            for name, f, K in (("OS1", os1, 6), ("linear+cap", linear_ratio, 4), ("birth", birth, 3), ("none", none, 1)):
                ok = 0
                for _ in range(400):
                    a, b = f(x, K)
                    y1, y2 = a * (1 + rel * rng.standard_normal(n)), b * (1 + rel * rng.standard_normal(n))
                    k, cl, cw = verdict(x, y1, y2, rel, 0.0)
                    ok += (cl < 2.5) and (cw < 2.5) and k > 1.5
                out[name] = ok / 400
            print(f"n={n} error {rel:.2f}: chance to pass", {k: round(v, 2) for k, v in out.items()})
