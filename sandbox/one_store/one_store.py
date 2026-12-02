"""One store equation for layer 3, and what of the earlier pieces comes out of it. Sandbox, L0.

Every system i, on its own clock:
    dF_i = [ c(F_i) R - P(F_i) + sum_j (T_ji - T_ij) + g ] dt + s dW   (T: what passes between systems; R: store of the house)
    dies when F_i = 0 (emptied) or at rate h (hit from outside, its store goes to the hitter or is lost); divides at E (store shared out)
    house: dR = [ S - delta R - sum c(F_i) R + y (store of the dead) ] dt, and the house is itself such a system one level up.
`World.step` below is the only dynamics; each check sets parameters of it and compares with a result obtained earlier another way."""
import numpy as np


class World:
    def __init__(self, F, R=0.0, c=0.0, P=0.0, h=0.0, E=np.inf, k=0.0, g=0.0, s=0.0, S=0.0, delta=0.0, y=0.0, births=0.0, F0=1.0, noise_common=0.0,
                 draw=None, group=None, seed=1, keep=None):
        self.F, self.R, self.t = np.array(F, float), float(R), 0.0
        f = lambda v: v if callable(v) else (lambda e: np.full_like(e, float(v)))
        self.c, self.P = f(c), f(P)
        self.h, self.E, self.k, self.g, self.s, self.S, self.delta, self.y = h, E, k, g, s, S, delta, y
        self.births, self.F0, self.rho, self.draw, self.group, self.keep = births, F0, noise_common, draw, group, keep
        self.rng = np.random.default_rng(seed)
        self.emptied = self.hit = self.born = 0
        self.burnt = self.lost = self.taken = self.hit_store = 0.0

    def step(self, dt):
        F, n = self.F, len(self.F)
        eat, burn = self.c(F) * self.R, self.P(F)
        w = 0.0
        if self.s:
            w = np.sqrt(self.rho) * self.rng.standard_normal() + np.sqrt(1 - self.rho) * self.rng.standard_normal(n)
        take = self.draw(self.t, F) if self.draw else 0.0
        F = F + (eat - burn + self.g - take) * dt + self.s * np.sqrt(dt) * w
        if self.k and n:
            if self.group:  # exchange inside consecutive groups
                m = F[: n - n % self.group].reshape(-1, self.group)
                m = m.mean(1, keepdims=True) + (m - m.mean(1, keepdims=True)) * np.exp(-self.k * dt)
                F[: n - n % self.group] = m.ravel()
            else:
                F = F.mean() + (F - F.mean()) * np.exp(-self.k * dt)
        self.burnt += burn.sum() * dt
        if self.draw:
            self.taken += np.sum(np.minimum(take * dt, np.maximum(self.F, 0)))
        dead0 = F <= 0
        dead1 = ~dead0 & (self.rng.random(n) < self.h * dt) if self.h else np.zeros(n, bool)
        self.emptied += dead0.sum()
        self.hit += dead1.sum()
        self.hit_store += F[dead1].sum()
        R = self.R + (self.S - self.delta * self.R - eat.sum()) * dt + self.y * F[dead1].sum()
        self.lost += self.delta * self.R * dt + (1 - self.y) * F[dead1].sum()
        F = F[~(dead0 | dead1)]
        div = F >= self.E
        self.born += div.sum()
        F = np.concatenate([np.where(div, F / 2, F), F[div] / 2])
        if self.births:
            F = np.concatenate([F, np.full(self.rng.poisson(self.births * dt), float(self.F0))])
        if self.keep and len(F):  # constant number, for growth rates
            F = F[self.rng.integers(0, len(F), self.keep)] if len(F) < self.keep else self.rng.permutation(F)[: self.keep]
        self.F, self.R, self.t = F, R, self.t + dt

    def run(self, T, dt):
        for _ in range(int(round(T / dt))):
            self.step(dt)
        return self


def growth(R, dt=0.005, T=60.0, burn_in=20.0, n=4000, **kw):
    """Growth rate at fixed pool R, and the store balance (E[c] R - E[P] - h E[e]) / E[e]."""
    w = World(np.random.default_rng(0).uniform(0.5, 1, n) * kw["E"], R=R, keep=n, **kw)
    acc = np.zeros(4)
    S0 = w.S
    for i in range(int(T / dt)):
        Rk = w.R
        n0, b0, d0 = len(w.F), w.born, w.emptied + w.hit
        F = w.F
        bal = np.array([w.c(F).mean(), w.P(F).mean(), F.mean()])
        w.step(dt)
        w.R = Rk
        if i * dt >= burn_in:
            acc[:3] += bal
            acc[3] += np.log(max(n0 + w.born - b0 - (w.emptied + w.hit - d0), 1) / n0) / dt
    acc /= (T - burn_in) / dt
    return acc[3], (acc[0] * R - acc[1] - w.h * acc[2]) / acc[2], acc[:3]


def threshold(lo, hi, **kw):
    for _ in range(9):
        m = (lo + hi) / 2
        lo, hi = (m, hi) if growth(m, **kw)[0] < 0 else (lo, m)
    m = (lo + hi) / 2
    c, P, e = growth(m, **kw)[2]
    return m, (P + kw.get("h", 0) * e) / c, e


if __name__ == "__main__":
    out = lambda name, got, want, note="": print(f"{name:58s} got {got:9.4f}  expected {want:9.4f}  {note}")
    # 1 N = b tau
    w = World([], P=0.5, births=400, F0=1.0).run(6, 0.002)
    out("1  N = b F/P (Little)", len(w.F), 400 * 2)
    # 2 burn law, abundance per ln F ~ F^(1-m)
    w = World([], P=lambda e: e**2, births=3000, F0=1.0).run(12, 0.002)
    q = [((w.F > a) & (w.F < a * 1.3)).sum() for a in (0.1, 0.3)]
    out("2  P = F^2: number per ln F falls as F^-1 (AG1)", q[0] / q[1], 3.0)
    # 3 store closure threshold and starvation
    kw = dict(c=1.0, P=0.5, E=1.0)
    r, f, e_ = threshold(0.3, 0.9, s=0.1, **kw)
    out("3a R* = P/c with noise (SC1)", r, 0.5)
    r, f, e_ = threshold(0.3, 1.2, h=0.2, s=0.1, **kw)
    out("3b R* = (P + h e)/c (SC1), e measured", r, f)
    x = np.random.default_rng(2).random(200000)
    e = -np.log2(1 - x / 2) / 1.0  # density ~ 2^(-2x) on [1/2,1]: inverse of F(x)=2(1-2^{-(2x-1)})
    e = (e + 1) / 2
    w = World(e, P=1.0).run(0.75, 0.0005)
    out("3c starvation survivors at PT = 3E/4 (SC1)", len(w.F) / 200000, 2 ** (2 - 1.5) - 1)
    # 4 registered layer 3: all loss from outside, no own burn
    ro, bal, av = growth(0.8, c=1.0, P=0.0, h=0.3, E=1.0, s=0.1)
    out("4  P -> hits: growth = a R - 1/tau, a = c/e (registered)", ro, 0.8 / av[2] - 0.3)
    w = World(np.random.default_rng(1).uniform(.5, 1, 20000), c=0.0, h=1.0).run(1, 0.002)
    out("4b registered starvation exp(-T/tau)", len(w.F) / 20000, np.exp(-1))
    # 5 ripening
    P, c = (lambda e: 1.0 * e ** 0.3), (lambda e: e**0.6)
    for name, p, qx, sign in (("P~e^0.3 c~e^0.6: difference grows (RP1)", 0.3, 0.6, 1), ("P~e^0.6 c~e^0.3: difference shrinks (RP1)", 0.6, 0.3, -1)):
        w = World([1.01, 0.99], R=1.0, c=lambda e, q=qx: e**q, P=lambda e, p=p: e**p)
        for _ in range(2000):
            b = w.P(w.F).sum() * 0.0005
            w.step(0.0005)
            w.R += b  # closed pool: what is burnt returns
        out(f"5  {name}", np.log((w.F[0] - w.F[1]) / 0.02), qx - p, "rate over t=1: -c dR*/de")
    # 6 sharing and eating: total life
    w = World([1.5, 0.5], P=1.0, k=1.0)
    life = 0
    while len(w.F):
        life += len(w.F) * 1e-4
        w.step(1e-4)
    out("6  sum of lives = total store / burn (R3E)", life, 2.0)
    # 7 house: occupant of a store, fixed draw (HS1)
    b, g = 0.2, 0.3
    best = []
    for u in (0.3, 1.0, 2.0):
        T = u / b
        w = World(np.ones(40000), g=g, h=b, draw=lambda t, F, C=g + 1 / T: np.full_like(F, C), seed=4)
        while len(w.F):
            w.step(0.005)
        best.append(w.taken / 40000)
        out(f"7  house with draw emptying at bT={u} (HS1)", w.taken / 40000, (1 / u + g / b) * (1 - np.exp(-u)))
    # 8 gambler's ruin and pooling (R3D)
    al = World(np.ones(20000), g=0.1, s=0.5).run(60, 0.005)
    out("8  alone, surplus (R3D; step bias about +0.015)", len(al.F) / 20000, 1 - np.exp(-0.8))
    # 9 recycling after supply stops (SA1)
    # one type, store of the dead kept by the living, burn P: decays as exp(-P/F t) when births balance is off; check the store ledger instead
    w = World(np.random.default_rng(3).uniform(.5, 1, 2000), R=400.0, c=0.001, P=0.2, h=0.1, E=1.0, S=50.0, delta=0.05, y=0.6, s=0.05)
    tot0 = w.F.sum() + w.R
    w.run(20, 0.002)
    out("9  ledger: store + burnt + lost - supplied", w.F.sum() + w.R + w.burnt + w.lost - 50 * 20, tot0, "(noise leaves a few units)")
    # 10 new: does sharing change the threshold?
    print("10 threshold R* with and without sharing inside groups of 10 (k=3), noise 0.3; burn P = 0.5 (e/0.7)^m, same at e = 0.7")
    for m in (0.0, 0.5, 2.0, 4.0):
        row = []
        for k in (0.0, 3.0):
            r, f, e_ = threshold(0.2, 1.5, c=1.0, P=lambda e, m=m: 0.5 * (np.maximum(e, 1e-9) / 0.7) ** m, E=1.0, s=0.3, k=k, group=10)
            row.append((round(r, 3), round(f, 3), round(e_, 2)))
        print(f"   m={m}: alone R* {row[0][0]} (balance {row[0][1]}, mean store {row[0][2]});  sharing R* {row[1][0]} (balance {row[1][1]}, mean store {row[1][2]})")
    # 11 sharers and loners on one pool
    for m, who in ((2.0, "burn convex"), (0.5, "burn concave")):
        P_ = lambda e, m=m: 0.5 * (np.maximum(e, 1e-9) / 0.7) ** m
        kw = dict(c=1.0, P=P_, E=1.0, s=0.3, group=10)
        A, B = World(np.full(1500, 0.7), k=3.0, seed=7, **kw), World(np.full(1500, 0.7), k=0.0, seed=8, **kw)
        R, S, delta, dt, a0 = 0.5, 900.0, 0.05, 0.005, []
        for i in range(int(300 / dt)):
            A.R = B.R = R
            eat = R * (len(A.F) + len(B.F))
            A.step(dt), B.step(dt)
            R += (S - eat) * dt / 3000 - delta * R * dt
            if i % int(60 / dt) == 0:
                a0.append((len(A.F), len(B.F)))
        print(f"11 {who} (m={m}): (sharers, loners) every 60:", a0, (len(A.F), len(B.F)), "pool", round(R, 3))
    # 12 EQ1's distance to balance on the store closure, all in step with each other
    h = lambda x, y: x - y - y * np.log(x / y)
    for name, F in (("in step", np.full(2000, 0.7)), ("spread", None)):
        e = -np.log2(1 - np.random.default_rng(2).random(2000) / 2)
        w = World(F if F is not None else (e + 1) / 2, R=0.6, c=0.001, P=0.5 * 0.001 * 1000 * 0.2, h=0.3, E=1.0, S=600.0, delta=0.05)
        w.R, eb = 250.0, 1 / (2 * np.log(2))
        Rs = (0.1 + 0.3 * eb) / 0.001
        ns = (600 / Rs - 0.05) / 0.001
        V = []
        for i in range(6000):
            w.step(0.005)
            V.append(h(w.R, Rs) + eb * h(len(w.F), ns))
        V = np.array(V)[::20]
        print(f"12 distance of EQ1, {name}: share of intervals where it rises {np.mean(np.diff(V) > 0.02 * V[0]):.2f}; start {V[0]:.1f}, largest later rise {max(np.max(V[i:] ) - V[i] for i in range(len(V))):.1f}")
