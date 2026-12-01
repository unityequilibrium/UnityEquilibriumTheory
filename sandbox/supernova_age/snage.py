# level: L0_SPECULATIVE (sandbox; not citable as a claim)
"""R3 sandbox: does the supernova age correction depend on the delay law? Published inputs only.
Childress+ 2014 (1409.2951) eqs 1-2, 4-9 and mass function; Behroozi+ 2013 (1207.6105) eq F1 table 6; Wiseman+ 2026 (2601.13785) eq 5, beta/tp pairs."""
import numpy as np
from scipy.integrate import cumulative_trapezoid, quad
from scipy.special import erf

H0, OM = 70.0, 0.3
TH = 977.792 / H0  # Gyr
zg = np.concatenate([np.linspace(0, 12, 12001), np.linspace(12, 60, 3000)[1:]])
lb = TH * cumulative_trapezoid(1 / ((1 + zg) * np.sqrt(OM * (1 + zg) ** 3 + 1 - OM)), zg, initial=0)
T0 = 2 / 3 * TH / np.sqrt(1 - OM) * np.arcsinh(np.sqrt((1 - OM) / OM))
zlb = lambda t: np.interp(t, lb, zg)
lbz = lambda z: np.interp(z, zg, lb)
csfh = lambda z: 0.180 / (10 ** (-0.997 * (z - 1.243)) + 10 ** (0.241 * (z - 1.243)))

def ages(tp, tmax, n=6000):
    e = np.geomspace(tp, tmax, n); return np.sqrt(e[1:] * e[:-1]), np.diff(e)

def weights(psi_of_lookback, t_look, tp, beta):
    """progenitor age grid and normalised weights for an epoch at lookback t_look"""
    a, d = ages(tp, T0 - t_look - 1e-3)
    w = a**beta * d * psi_of_lookback(t_look + a)
    return a, w

def summ(a, w, thr):
    c = np.cumsum(w) / w.sum()
    return np.sum(a * w) / w.sum(), np.interp(0.5, c, a), [np.sum(w[a > x]) / w.sum() for x in thr]

def tracks(dt=0.005, sig=1.5, alt=False):
    out = []
    for tf in np.concatenate([np.arange(0.5, 10, 0.1), np.arange(10, 13.0, 0.025)]):
        n = int(tf / dt); look = tf - dt * np.arange(n); z = zlb(look)
        MQ = np.where(z <= 1.5, 10.43 + 0.9 * np.log10(1 + z), 8.56 + 5.6 * np.log10(1 + z))
        if alt: MQ = 10.077 + 0.636 * z
        g = 2.0 * np.exp(1.33 * z) if not alt else 36.4 * np.exp(1.9 * z) / (np.exp(1.7 * z) + np.exp(0.2 * z))
        psi = np.zeros(n); M = 1e6
        fml = 0.046 * np.log(dt * 1e3 * np.arange(n + 1) / 0.276 + 1); dfm = np.diff(fml)
        for i in range(n):
            p = 0.5 * (1 - erf((np.log10(M) - MQ[i]) / sig))
            psi[i] = p * g[i] * (M / 1e10) ** 0.7
            lost = np.dot(psi[:i][::-1], dfm[:i]) * dt * 1e9 if i else 0.0
            M += psi[i] * dt * 1e9 - lost
        out.append((tf, np.log10(M), look, psi))
    return out

def schechter(lm):
    f = lambda al, ms, ph: np.log(10) * ph * 10 ** ((al + 1) * (lm - ms)) * np.exp(-(10 ** (lm - ms)))
    return f(-1.42, 11.12, 1.39e-3) + f(-0.45, 10.66, 6.57e-3)

def hosts(tr, tp, beta, thr, zobs=0.0, lo=1.5, hi=8.0):
    t_look = lbz(zobs); rows = []
    lms = np.array([x[1] for x in tr]); o = np.argsort(lms); dl = np.gradient(lms[o])
    for k, j in enumerate(o):
        tf, lm, look, psi = tr[j]
        if not 8.5 < lm < 12.2: continue
        f = lambda t: np.interp(t, look[::-1], psi[::-1], left=0, right=0)
        tt = np.linspace(t_look, tf, 3000); p = f(tt)
        host = np.sum(p * (tt - t_look)) / np.sum(p)
        a, w = weights(f, t_look, tp, beta)
        m, md, fr = summ(a, w, thr)
        rows.append([lm, host, m, md, w.sum() * schechter(lm) * abs(dl[k]), *fr])
    r = np.array(rows); s = (r[:, 1] > lo) & (r[:, 1] < hi)
    return r, s

def slope(x, y, w):
    xm = np.average(x, weights=w); return np.sum(w * (x - xm) * y) / np.sum(w * (x - xm) ** 2)

if __name__ == "__main__":
    import sys
    thr = [0.1, 0.5, 1.0, 2.0, 3.0, 5.0]
    laws = [(-1.0, 0.300), (-1.13, 0.040), (-1.0, 0.040), (-1.13, 0.300)]
    print("T0", round(T0, 3), "lookback z=1", round(float(lbz(1.0)), 3))
    for alt in (False,):  # eq 10 as printed gives 18.2 (not 2.0) Msun/yr at z=0, so the alternate tracks are not used
        tr = tracks(alt=alt); lms = np.array([x[1] for x in tr]); print("alt SFH" if alt else "nominal SFH", "mass range", lms.min().round(2), lms.max().round(2))
        for beta, tp in laws:
            c = lambda t: csfh(zlb(t))
            m0 = summ(*weights(c, 0.0, tp, beta), thr); m1 = summ(*weights(c, lbz(1.0), tp, beta), thr)
            r, s = hosts(tr, tp, beta, thr)
            w = r[s, 4]
            for wt, lab in ((w, "SN-weighted"), (np.ones(s.sum()), "equal")):
                sm, smd = slope(r[s, 1], r[s, 2], wt), slope(r[s, 1], r[s, 3], wt)
                st = [slope(r[s, 1], r[s, 5 + i], wt) for i in range(len(thr))]
                dm = (m0[0] - m1[0]) / sm; dmd = (m0[1] - m1[1]) / smd; ds = [(m0[2][i] - m1[2][i]) / st[i] for i in range(len(thr))]
                print(f"beta {beta} tp {tp:5.3f} {lab:11s} dMean {m0[0]-m1[0]:.2f} dMedian {m0[1]-m1[1]:.2f} | slopes mean {sm:.2f} med {smd:.2f} | correction in host-Gyr: mean {dm:.2f} median {dmd:.2f} steps", np.round(ds, 2))
            print("   host ages used", r[s, 1].min().round(2), r[s, 1].max().round(2), "n", s.sum(), "mean host age SN-w", round(float(np.average(r[:, 1], weights=r[:, 4])), 2))
