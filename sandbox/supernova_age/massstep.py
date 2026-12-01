# level: L0_SPECULATIVE (sandbox; not citable as a claim)
"""Ratio (cosmic age correction z=0->1)/(host mass step at z=0): the brightness-per-age slope cancels.
Recipe: Park+ 2026 (2605.12596) appendix A, Childress+ 2014 (1409.2951), Behroozi+ 2013; mass functions at z>0 Tomczak+ 2014 (1309.5972) table 2."""
import numpy as np, snage as s
from scipy.stats import norm

LN10 = np.log(10)
def dsch(p):
    m, a1, f1, a2, f2 = p
    return lambda x: LN10 * np.exp(-10 ** (x - m)) * 10 ** (x - m) * (10 ** (f1 + (x - m) * a1) + 10 ** (f2 + (x - m) * a2))
TOM = {0.35: (10.78, -.98, -2.54, -1.90, -4.29), 0.625: (10.70, -.39, -2.55, -1.53, -3.15), 0.875: (10.66, -.37, -2.56, -1.61, -3.39), 1.125: (10.54, .30, -2.72, -1.45, -3.17)}
TOM1 = {0.35: (11.05, -1.35, -2.96), 0.625: (11.00, -1.35, -2.93), 0.875: (11.16, -1.38, -3.17), 1.125: (11.09, -1.33, -3.19)}
def ssch(p):
    m, a, f = p
    return lambda x: LN10 * 10 ** (f + (x - m) * (1 + a)) * np.exp(-10 ** (x - m))
TH = [0.5, 1.0, 2.4, 3.0, 5.0]

def dtd(kind):
    if kind == "C14":  # smooth, tp .3, s -1, alpha 20
        def f(t):
            u = t / .3; return np.where(u < 1, u**20 / (u**21 + 1), 1 / (u * (1 + u**-21.)))
        return f, .1
    b, tp = kind
    return (lambda t: t**b), tp

def tracks(dt=0.005, sig=1.5, alt=False):
    out = []
    for tf in np.concatenate([np.arange(0.5, 10, 0.05), np.arange(10, 13.01, 0.025)]):
        n = int(round(tf / dt)); look = tf - dt * np.arange(n); z = s.zlb(look)
        MQ = 10.077 + 0.636 * z if alt else np.where(z <= 1.5, 10.43 + .9 * np.log10(1 + z), 8.56 + 5.6 * np.log10(1 + z))
        g = 36.4 * np.exp(1.9 * z) / (np.exp(1.7 * z) + np.exp(.2 * z)) if alt else 2 * np.exp(1.33 * z)
        psi = np.zeros(n); Ms = np.zeros(n + 1); M = Ms[0] = 1e6
        dfm = np.diff(0.046 * np.log(dt * 1e3 * np.arange(n + 1) / 0.276 + 1))
        for i in range(n):
            psi[i] = .5 * (1 - s.erf((np.log10(M) - MQ[i]) / sig)) * g[i] * (M / 1e10) ** .7
            M += psi[i] * dt * 1e9 - (np.dot(psi[:i][::-1], dfm[:i]) * dt * 1e9 if i else 0)
            Ms[i + 1] = M
        out.append((tf, look, psi, tf - dt * np.arange(n + 1), np.log10(Ms)))
    return out

def epoch(tr, z, kind, mf, noise=.154):
    tl = float(s.lbz(z)); f, tp = dtd(kind); rows = []
    for tf, look, psi, lm_look, lm in tr:
        if tf < tl + .45: continue
        m = np.interp(tl, lm_look[::-1], lm[::-1])
        e = np.geomspace(tp, tf - tl, 1500); a = np.sqrt(e[1:] * e[:-1])
        w = f(a) * np.diff(e) * np.interp(tl + a, look[::-1], psi[::-1], left=0, right=0)
        if w.sum() <= 0: continue
        rows.append([m, np.log(w.sum()), np.sum(a * w) / w.sum()] + [w[a > t].sum() / w.sum() for t in TH])
    r = np.array(rows); r = r[np.argsort(r[:, 0])]
    x = np.arange(max(7, r[0, 0]), min(12.5, r[-1, 0]), .01)
    q = [np.interp(x, r[:, 0], r[:, j]) for j in range(1, r.shape[1])]
    W = np.exp(q[0]) * mf(x); W /= W.sum()
    ph = norm.cdf((x - 10) / noise) if noise else (x >= 10) * 1.
    fh = np.sum(W * ph); Q = np.array(q[1:])
    hi, lo = (Q * W * ph).sum(1) / fh, (Q * W * (1 - ph)).sum(1) / (1 - fh)
    return hi - lo, (Q * W).sum(1), fh

def cosmic(kind):
    f, tp = dtd(kind); o = []
    for z in (0., 1.):
        tl = float(s.lbz(z)); e = np.geomspace(tp, s.T0 - tl - 1e-3, 6000); a = np.sqrt(e[1:] * e[:-1])
        w = f(a) * np.diff(e) * s.csfh(s.zlb(tl + a)); w /= w.sum()
        c = np.cumsum(w); o.append((np.r_[np.sum(a * w), [w[a > t].sum() for t in TH]], np.interp(.5, c, a)))
    return o[0][0] - o[1][0], o[0][1] - o[1][1]

if __name__ == "__main__":
    np.set_printoptions(precision=2, suppress=True, linewidth=160)
    print("columns: linear mean, two-population splits", TH)
    for lab, kw in (("nominal", {}), ("nominal sig1.1", dict(sig=1.1))):
        tr = tracks(**kw)
        for kind in ("C14", (-1.13, .04)):
            st0, m0, f0 = epoch(tr, 0., kind, s.schechter)
            dc, dmed = cosmic(kind)
            print(f"\n{lab} {kind}: step z0 age {st0[0]:.2f} Gyr -> x0.030 = {0.03*st0[0]:.3f} mag (Park 0.101); pop mean age {m0[0]:.2f}; f_high {f0:.2f}; cosmic dmean {dc[0]:.2f} dmedian {dmed:.2f}")
            for mlab, T, S in (("double", TOM, dsch), ("single", TOM1, ssch)):
                E = {z: epoch(tr, z, kind, S(p)) for z, p in T.items()}
                at1 = [.5 * (E[.875][k] + E[1.125][k]) for k in (0, 1, 2)]
                dpop = m0 - at1[1]; shr = np.array([E[z][0] / st0 for z in T])
                zz = np.array([0.] + list(T)); sl = [np.polyfit(zz, np.r_[1, shr[:, j]], 1)[0] for j in range(len(st0))]
                print(f" {mlab}: ratio cosmicSFR/step", dc / st0, "| ratio galaxies/step", dpop / st0, "| after fixed mass-step correction", dc / st0 - (f0 - at1[2]), dpop / st0 - (f0 - at1[2]))
                print("   step(z)/step(0) at z=.35,.625,.875,1.125 linear:", shr[:, 0], " split1:", shr[:, 2], "| d(step/step0)/dz", np.array(sl), " f_high", np.array([E[z][2] for z in T]))
