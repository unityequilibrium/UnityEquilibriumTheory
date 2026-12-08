# level: L0_SPECULATIVE (sandbox; not citable as a claim)
"""House store with noise: dE = (g - draw) dt + s dW, dies at E = 0 or with hazard b (=1). g = 1, so the stock unit is g/b. Start F = 1/gam.
Occupant sees E(t - tau). Knowing: adds its own draws and g since then (barrier on the estimate). Naive: treats the old value as current, top draw M g.
tau = 0 knowing is de Finetti's dividend problem (closed form below). Value = expected total taken before death, hazard as discount."""
import numpy as np

def definetti(s, F):
    q = np.sqrt(1 + 2 * s**2); t1, t2 = (-1 + q) / s**2, (1 + q) / s**2
    a = 2 / (t1 + t2) * np.log(t2 / t1); f = lambda x: np.exp(t1 * x) - np.exp(-t2 * x); df = t1 * np.exp(t1 * a) + t2 * np.exp(-t2 * a)
    return a, (f(F) / df if F <= a else f(a) / df + F - a)
def barrier_value(s, F, a):
    q = np.sqrt(1 + 2 * s**2); t1, t2 = (-1 + q) / s**2, (1 + q) / s**2
    f = lambda x: np.exp(t1 * x) - np.exp(-t2 * x); df = t1 * np.exp(t1 * a) + t2 * np.exp(-t2 * a); return f(F) / df if F <= a else f(a) / df + F - a
def fixed(s, F):
    c = np.concatenate([np.linspace(.001, 5, 5000), np.geomspace(5, 5000, 2000)]); th = ((1 - c) + np.sqrt((1 - c)**2 + 2 * s**2)) / s**2; y = c * (1 - np.exp(-F * th)); return c[y.argmax()], max(y.max(), F)
def bm(N, n, dt, seed):
    return np.random.default_rng(seed).standard_normal((n, N)).astype(np.float32) * np.sqrt(dt)

def knowing(s, F, taus, As, dt=2e-3, T=7., N=20000, seed=3):
    n = int(T / dt); dW = bm(N, n, dt, seed); t = dt * np.arange(n + 1); out = np.zeros((len(taus), len(As))); err = out.copy(); shift = .5826 * s * np.sqrt(dt)
    X = F + t[:, None].astype(np.float32) + s * np.concatenate([np.zeros((1, N), np.float32), np.cumsum(dW, 0)])
    disc = np.exp(-t)[:, None].astype(np.float32)
    for i, tau in enumerate(taus):
        k = int(round(tau / dt)); Xd = X - (t[:, None].astype(np.float32))  # noise part + F
        Z = np.concatenate([np.full((k, N), F, np.float32), Xd[: n + 1 - k]]) + t[:, None].astype(np.float32); Mx = np.maximum.accumulate(Z, 0); del Z, Xd
        for j, a in enumerate(As):
            L = np.maximum(Mx - a, 0); dead = (X - L) <= shift
            alive = ~np.maximum.accumulate(dead, 0); dL = np.diff(L, axis=0, prepend=np.zeros((1, N), np.float32))
            # a lump cannot exceed what is there: the last draw at death takes only the stock present
            first = dead.argmax(0); has = dead.any(0); pay = (disc * dL * alive).sum(0)
            idx = np.where(has)[0]; f = first[idx]; prevL = np.where(f > 0, L[np.maximum(f - 1, 0), idx], 0); pay[idx] += disc[f, 0] * np.clip(np.minimum(dL[f, idx], X[f, idx] - prevL), 0, None)
            out[i, j] = pay.mean(); err[i, j] = pay.std() / np.sqrt(N)
    return out, err
def naive(s, F, taus, As, Mtop, dt=2e-3, T=7., N=8000, seed=4):
    n = int(T / dt); dW = bm(N, n, dt, seed); out = np.zeros((len(taus), len(As))); shift = .5826 * s * np.sqrt(dt)
    for i, tau in enumerate(taus):
        k = int(round(tau / dt))
        for j, a in enumerate(As):
            H = np.empty((k + 1, N), np.float32); H[:] = F; E = np.full(N, F, np.float32); al = np.ones(N, bool); pay = np.zeros(N)
            for m in range(n):
                seen = H[m % (k + 1)] if k else E
                d = np.where(seen > a, Mtop, 0.) * al; pay += d * dt * np.exp(-m * dt)
                E = np.where(al, E + (1 - d) * dt + s * dW[m], E); al &= E > shift
                if k: H[m % (k + 1)] = E
            out[i, j] = pay.mean()
    return out

if __name__ == "__main__":
    np.set_printoptions(precision=3, suppress=True, linewidth=170)
    gam = 2.; F = 1 / gam; taus = [0, .01, .03, .1, .3, 1.]
    for s in (.2, .4, .8):
        a0, v0 = definetti(s, F); cf, vf = fixed(s, F); As = np.r_[.05, .1, .2, .3, .4, .5, .6, .8, 1.0, 1.3, 1.7, 2.2]
        K, e = knowing(s, F, taus, As)
        print(f"\nnoise s {s}: no delay closed form barrier {a0:.3f} value {v0:.4f}; best fixed draw {cf:.2f} g value {vf:.4f}; ceiling F+1 = {F+1}")
        print("  closed-form value per barrier ", np.array([barrier_value(s, F, a) for a in As])); print("  simulation tau 0               ", K[0], " err", e[0].max().round(3))
        for i, tau in enumerate(taus):
            j = K[i].argmax(); print(f"  tau {tau:5}: knowing best barrier {As[j]:.2f} value {K[i, j]:.3f} +- {e[i, j]:.3f}  loss vs no delay {1-K[i, j]/K[0].max():.3f}  s*sqrt(tau) {s*np.sqrt(tau):.3f}  | value at the no-delay barrier {np.interp(a0, As, K[i]):.3f}")
    print("\nnaive (no own-draw correction), s=.2, top draw 3g and 10g")
    for Mtop in (3., 10.):
        As = np.r_[.1, .2, .3, .4, .6, .8, 1.2, 1.8, 2.6]; Q = naive(.2, F, taus, As, Mtop)
        for i, tau in enumerate(taus): j = Q[i].argmax(); print(f"  M {Mtop} tau {tau:5}: best barrier {As[j]:.2f} value {Q[i, j]:.3f}  (M-1)tau {(Mtop-1)*tau:.2f}  value at the no-delay barrier {Q[i, Q[0].argmax()]:.3f}")
