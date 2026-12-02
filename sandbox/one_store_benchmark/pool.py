"""Pooled against single starvation: the amplification law of R9 for many types, and what hides it. Sandbox, L0, invented numbers."""
import numpy as np

rng = np.random.default_rng(1)


def pooled(g_alone, share, K):
    G = (share * g_alone).sum()
    return G + K * (g_alone - G)


if __name__ == "__main__":
    n, K = 60, 4.0
    for spread_c in (0.0, 0.1, 0.3):
        for err in (0.05, 0.15):
            slopes, r2 = [], []
            for _ in range(400):
                g = np.exp(0.2 * rng.standard_normal(n)); share = np.full(n, 1 / n)
                c = np.exp(spread_c * rng.standard_normal(n))
                # general law: g_i e = P_i - c_i R ; alone g_i = P_i/(F+e) -> P_i = g_i (F+e), K = 1 + F/e, e = 1, F = K - 1
                F = K - 1; P = g * (F + 1)
                R = F * (share * P).sum() / ((share * c).sum() + F * (share * c).sum() / 1.0)  # pool: R sum c = F sum g, g = P - cR
                gp = P - c * R
                x, y = g * (1 + err * rng.standard_normal(n)), gp + err * rng.standard_normal(n)
                s = np.polyfit(x, y, 1)[0]
                slopes.append(s); r2.append(np.corrcoef(x, y)[0, 1] ** 2)
            print(f"uptake spread {spread_c}, error {err}: slope {np.mean(slopes):.2f} +- {np.std(slopes):.2f} (true {K}), r2 {np.mean(r2):.2f}")
