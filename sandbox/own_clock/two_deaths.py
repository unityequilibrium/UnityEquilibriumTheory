"""Two ways to die. Sandbox, L0. Author 2026-12-01: death by chance is not the store running out; it can come from outside, and we only see
the end. The AI had guessed the two are one thing on two time scales. Question: does a fresh look at the store remove the hazard?"""
import numpy as np
from scipy.stats import norm

rng = np.random.default_rng(1)


def own_hazard(E, m, s, age):
    """Chance per time that a diffusing store (E, drift -m, noise s) seen `age` ago empties now, given it has not yet."""
    f = E / (s * np.sqrt(2 * np.pi * age**3)) * np.exp(-((E - m * age) ** 2) / (2 * s * s * age))
    S = norm.cdf((E - m * age) / (s * np.sqrt(age))) - np.exp(2 * m * E / s**2) * norm.cdf((-E - m * age) / (s * np.sqrt(age)))
    return f / S


def refilled(mean, n=3000, dt=0.004, look=0.5, tmax=3000.0):
    """Store that refills fast, dE = (mean - E) dt + dW, dead at 0: life, and the store `look` before death."""
    e, life, before = np.full(n, mean), np.full(n, np.nan), np.full(n, np.nan)
    L = int(look / dt)
    buf, alive, i = np.full((L, n), mean), np.ones(n, bool), 0
    while alive.any() and i * dt < tmax:
        buf[i % L] = e
        e = np.where(alive, e + (mean - e) * dt + np.sqrt(dt) * rng.standard_normal(n), e)
        dead = alive & (e <= 0)
        life[dead], before[dead] = i * dt, buf[(i + 1) % L][dead]
        alive &= ~dead
        i += 1
    return life, before


def mean_rel_speed(v, u):
    """Own speed v, others with speed u in all directions."""
    return v + u * u / (3 * v) if v >= u else u + v * v / (3 * u)


if __name__ == "__main__":
    print("1. hazard now against age of the look: own store (E=1, m=0.1, s=0.2); outside rate 0.1 whatever the age")
    for t in (0.02, 0.05, 0.1, 0.5, 1, 2, 5, 20, 60):
        print(f"  age {t:5}: own {own_hazard(1, .1, .2, t):.3e}   outside 1.0e-01")
    n, dt, x, al, a0 = 200000, 0.002, np.ones(200000), np.ones(200000, bool), 1
    for i in range(2000):
        x = np.where(al, x - 0.1 * dt + 0.2 * np.sqrt(dt) * rng.standard_normal(n), x)
        al &= x > 0
        if i == 1799:
            a0 = al.sum()
    print("  simulated at age 3.8:", round((a0 - al.sum()) / a0 / 0.4, 5), "formula", round(float(own_hazard(1, .1, .2, 3.8)), 5))
    print("2. store that refills fast (relaxation time 1): CV of life 1 = looks like chance")
    for mean in (0.5, 1, 1.5, 2.0):
        l, b = refilled(mean)
        ok = ~np.isnan(l)
        thr = np.quantile(b[ok], 0.9)
        live = norm.cdf(thr, mean, np.sqrt(0.5))
        print(f"  mean {mean}: life {l[ok].mean():7.2f} CV {l[ok].std()/l[ok].mean():.2f}; 90% of the dead were below {thr:.2f} half a time before; of the living {live:.2f} (stationary) ; unfinished {(~ok).sum()}")
    print("3. nothing random: x -> 4x(1-x), dead in a small window")
    x = np.sin(np.pi * rng.random(400000) / 2) ** 2
    al, w, s = np.ones(x.size, bool), (0.30, 0.31), []
    for i in range(600):
        al &= ~((x > w[0]) & (x < w[1]))
        x = 4 * x * (1 - x)
        s.append(al.sum())
    mu = 2 / np.pi * (np.arcsin(np.sqrt(w[1])) - np.arcsin(np.sqrt(w[0])))
    print("  decay rate at three times", [round(-np.log(s[j + 100] / s[j]) / 100, 5) for j in (50, 200, 400)], "window", round(mu, 5))
    for eps in (1e-3, 1e-6, 1e-9, 1e-12):
        a = np.sin(np.pi * rng.random(20000) / 2) ** 2
        b = np.clip(a + eps * rng.standard_normal(a.size), 0, 1)
        t, ok = np.zeros(a.size), np.ones(a.size, bool)
        for i in range(60):
            ok &= np.abs(a - b) < 0.005
            t += ok
            a, b = 4 * a * (1 - a), 4 * b * (1 - b)
        print(f"  look of precision {eps:.0e}: foretold {t.mean():.1f} steps, ln(0.005/eps)/ln2 = {np.log(.005/eps)/np.log(2):.1f}; mean life {1/mu:.0f}")
    print("4. meeting rate n sigma <v_rel>: own speed v, others u")
    for v, u in ((10, 1), (3, 1), (1, 1), (1, 3), (0.1, 3)):
        d = rng.standard_normal((200000, 3))
        d /= np.linalg.norm(d, axis=1)[:, None]
        mc = np.linalg.norm(u * d - np.array([v, 0, 0]), axis=1).mean()
        print(f"  v={v} u={u}: {mean_rel_speed(v, u):.4f} (simulated {mc:.4f}); left if I stop {u/mean_rel_speed(v, u):.2f}")
    print("  pull of Earth, 1+(v_esc/v)^2, v_esc 11.19 km/s:", [(v, round(1 + (11.19 / v) ** 2, 2)) for v in (5, 11.19, 20, 40)])
