# level: L0_SPECULATIVE (sandbox; run: python snage2.py, checks and sensitivity table)
import numpy as np, snage as s
# 1 analytic check: constant SFR, beta=-1 -> mean=(T-tp)/ln(T/tp), median=sqrt(tp T)
T = s.T0 - 1e-3; m = s.summ(*s.weights(lambda t: np.ones_like(t), 0.0, 0.3, -1.0), [1.0])
print("analytic", m[0] / ((T - .3) / np.log(T / .3)) - 1, m[1] / np.sqrt(.3 * T) - 1, m[2][0] - np.log(T) / np.log(T / .3))
# 2 grid check on mean/median
old = s.ages
for n in (1500, 6000, 24000):
    s.ages = lambda tp, tm, n=n: old(tp, tm, n)
    c = lambda t: s.csfh(s.zlb(t)); a = s.summ(*s.weights(c, 0, .04, -1.13), [1.]); b = s.summ(*s.weights(c, s.lbz(1.), .04, -1.13), [1.])
    print(n, a[0] - b[0], a[1] - b[1])
s.ages = old
# 3 benchmarks: which history gives Wiseman 4.5 / 1.5 medians
B = lambda z, C, A, Bb, z0: C / (10 ** (A * (z - z0)) + 10 ** (Bb * (z - z0)))
csf = {"Behroozi": s.csfh, "HB06": lambda z: B(z, .143, -1.311, .085, .840)}
for nm, f in csf.items():
    for be, tp in ((-1., .3), (-1.13, .04)):
        c = lambda t: f(s.zlb(t))
        a = s.summ(*s.weights(c, 0, tp, be), [1.]); b = s.summ(*s.weights(c, s.lbz(1.), tp, be), [1.])
        print(nm, be, tp, "mean z0,z1 %.2f %.2f  median z0,z1 %.2f %.2f  young<1Gyr z0,z1 %.2f %.2f" % (a[0], b[0], a[1], b[1], 1 - a[2][0], 1 - b[2][0]))
# 4 sensitivity of the ratio steep-law / gentle-law and size in host-Gyr
thr = [0.4, 0.5, 1.0, 2.4, 3.0, 5.0]; rows = []
for tl, tr in (("nominal", s.tracks()), ("nominal sig1.1", s.tracks(sig=1.1)), ("alt", s.tracks(alt=True)), ("alt sig1.1", s.tracks(alt=True, sig=1.1))):
    for nm, f in csf.items():
        for lo, hi in ((1.5, 8.0), (3.0, 8.0)):
            for wl in ("SN", "equal"):
                D = []
                for be, tp in ((-1., .3), (-1.13, .04)):
                    c = lambda t: f(s.zlb(t))
                    a = s.summ(*s.weights(c, 0, tp, be), thr); b = s.summ(*s.weights(c, s.lbz(1.), tp, be), thr)
                    r, k = s.hosts(tr, tp, be, thr, lo=lo, hi=hi)
                    w = r[k, 4] if wl == "SN" else np.ones(k.sum())
                    sl = lambda j: s.slope(r[k, 1], r[k, j], w)
                    D.append([(a[0] - b[0]) / sl(2), (a[1] - b[1]) / sl(3)] + [(a[2][i] - b[2][i]) / sl(5 + i) for i in range(len(thr))])
                D = np.array(D); rows.append(np.r_[D[0], D[1], D[1] / D[0]])
                print(f"{tl:15s}{nm:9s}{lo}-{hi} {wl:5s} gentle", D[0].round(2), "steep", D[1].round(2), "ratio", (D[1] / D[0]).round(2))
R = np.array(rows)
print("columns: mean median steps", thr)
print("RANGES gentle", R[:, :8].min(0).round(2), R[:, :8].max(0).round(2))
print("RANGES steep ", R[:, 8:16].min(0).round(2), R[:, 8:16].max(0).round(2))
print("RANGES ratio ", R[:, 16:].min(0).round(2), R[:, 16:].max(0).round(2))
