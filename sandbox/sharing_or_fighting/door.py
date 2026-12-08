"""Own stores with a door between them (exchange k towards the mean), each member draws above its own threshold a. Sandbox, L0.
Which k is best when everybody picks a for itself? Simulation with common random numbers, n = 5, g = 1, b = 0.2, F = 1."""
import numpy as np
from sharing import solve

G = np.array([0.0, 0.4, 0.8, 1.2, 1.7, 2.3, 3.0, 4.0], np.float32)


def payoff(a, k, s, M, n=5, g=1.0, b=0.2, reps=3000, dt=0.01, T=22.0, rho=0.0, seed=5):
    """Member 1 uses each threshold in G, the others a. Discounted draw of member 1 (for every G) and its standard error."""
    rng = np.random.default_rng(seed)
    D = len(G)
    x = np.ones((D, reps, n), np.float32)
    al = np.ones_like(x, bool)
    th = np.full((D, 1, n), a, np.float32)
    th[:, 0, 0] = G
    got = np.zeros((D, reps), np.float32)
    ek, sd = np.float32(np.exp(-k * dt)), np.float32(s * np.sqrt(dt))
    for i in range(int(T / dt)):
        z = (np.sqrt(rho) * rng.standard_normal((1, reps, 1), np.float32) + np.sqrt(1 - rho) * rng.standard_normal((1, reps, n), np.float32)).astype(np.float32)
        x += g * dt + sd * z
        np.multiply(x, al, out=x)
        if k > 0:
            m = x.sum(2, keepdims=True) / np.maximum(al.sum(2, keepdims=True), 1)
            x = np.where(al, m + (x - m) * ek, 0)
        u = np.minimum(M * dt, np.maximum(x - th, 0)) * al  # never below the threshold in one step
        got += u[:, :, 0] * np.float32(np.exp(-b * i * dt))
        x -= u
        al &= x > 0
    return got.mean(1), got.std(1) / np.sqrt(reps)


if __name__ == "__main__":
    for s, M, rho in ((2.0, 10, 0.0), (2.0, 10, 0.5)):
        print(f"s={s} M={M} rho={rho}: alone (exact) {solve(1.0, s, .2, M, 1)[1](1.0):.2f}, merged agreed {solve(1.0, s, .2, M, 5, rho, True)[1](5.0):.2f}, merged selfish {solve(1.0, s, .2, M, 5, rho)[1](5.0):.2f}", flush=True)
        for k in (0.0, 0.1, 0.5, 2.0, 10.0):
            sym, best, gain = [], [], []
            for j, a in enumerate(G):
                v, e = payoff(a, k, s, M, rho=rho)
                sym.append(float(v[j])), best.append(float(G[v.argmax()])), gain.append(float(v.max() - v[j]))
            sym, gain = np.array(sym), np.array(gain)
            eq = int(gain.argmin())
            print(f"  k={k:4}: same a for all, value {np.round(sym, 2)}; best answer {best}; nobody-gains a={G[eq]:.1f} value {sym[eq]:.2f} (gain {gain[eq]:.2f}, se {e.max():.2f}); agreed best {sym.max():.2f} at a={G[sym.argmax()]:.1f}", flush=True)
