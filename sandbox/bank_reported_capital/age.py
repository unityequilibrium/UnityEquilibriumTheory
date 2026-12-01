# level: L0_SPECULATIVE (sandbox; not citable). Age of reported capital at bank failure, FDIC 2008-2025 (1984-1994 kept unseen).
"""hole H = last reported equity + FDIC cost (both / last assets); rate = -annual net income / assets (last k quarters); age = H / rate.
H is an upper bound: cost holds closing costs. Variant: subtract 10.49 % of assets (Bennett & Unal, receivership expenses 1992-2005, mean)."""
import json, datetime as dt, numpy as np
from scipy.stats import spearmanr, rankdata
F = {}
for r in json.load(open("fdic/failures.json")):
    if r["RESTYPE"] == "FAILURE" and r["CERT"] and r["COST"] not in (None, ""): F[int(r["CERT"])] = (dt.datetime.strptime(r["FAILDATE"], "%m/%d/%Y"), float(r["COST"]), r["RESTYPE1"], float(r["QBFASSET"] or 0))
Q = {}
for r in json.load(open("fdic/fin.json")): Q.setdefault(int(r["CERT"]), {})[r["REPDTE"]] = r
rows = []; drop = {}
for c, (fd, cost, typ, qa) in F.items():
    q = [(dt.datetime.strptime(k, "%Y%m%d"), v) for k, v in sorted(Q.get(c, {}).items())]; q = [x for x in q if x[0] < fd and (x[1]["ASSET"] or 0) > 0]
    if len(q) < 9: drop["<9 reports"] = drop.get("<9 reports", 0) + 1; continue
    d, l = q[-1]
    if (fd - d).days > 200: drop["stale last report"] = drop.get("stale last report", 0) + 1; continue
    A = l["ASSET"]; ni = np.array([x[1]["NETINCQ"] if x[1]["NETINCQ"] is not None else np.nan for x in q], float); dv = np.array([x[1]["EQCDIVQ"] or 0 for x in q], float); eq = np.array([x[1]["EQ"] for x in q], float)
    lastdiv = [(fd - x[0]).days / 365.25 for x, y in zip(q, dv) if y > 0]
    noacc = ((l["NAASSET"] or 0) + (l["ORE"] or 0)) / A
    rows.append(dict(c=c, yr=fd.year, A=A, cost=cost / A, eq=l["EQ"] / A, gap=(fd - d).days / 365.25, r2=-ni[-2:].sum() * 2 / A, r4=-ni[-4:].sum() / A, r8=-ni[-8:].sum() / 2 / A, div8=dv[-8:].sum() / A, div12=dv[-12:].sum() / A, tdiv=min(lastdiv) if lastdiv else np.nan, eq8=q[-9][1]["EQ"] / A, bad=noacc, rec=-ni[-12:].sum() / A, typ=typ))
X = {k: np.array([r[k] for r in rows]) for k in rows[0]}; H = X["eq"] + X["cost"]; n = len(rows)
pc = lambda v: "p10 %.2f p25 %.2f median %.2f p75 %.2f p90 %.2f" % tuple(np.nanpercentile(v, [10, 25, 50, 75, 90]))
if __name__ == "__main__":
    print("failures with cost", len(F), "used", n, "dropped", drop, "years", {int(y): int((X["yr"] == y).sum()) for y in np.unique(X["yr"])})
    print("cost/A", pc(X["cost"] * 100)); print("reported equity/A %", pc(X["eq"] * 100), "share positive", (X["eq"] > 0).mean().round(3)); print("hole H/A %", pc(H * 100))
    print("loss rate %/yr: last 2q", pc(X["r2"] * 100), "| 4q", pc(X["r4"] * 100), "| 8q", pc(X["r8"] * 100)); print("last report to failure yr", pc(X["gap"]))
    for nm, h in (("H", H), ("H-10.49%", H - .1049)):
        for k in ("r2", "r4", "r8"):
            ok = X[k] > 1e-3; a = h[ok] / X[k][ok]; print(f"age[{nm}/{k}] n {ok.sum()}", pc(a), "share<=0 %.3f" % (a <= 0).mean())
    print("recognised loss in last 12 q / (recognised+H)", pc((X["rec"] / (X["rec"] + H))[X["rec"] > 0]))
    print("last dividend before failure, yr", pc(X["tdiv"]), "never in window", np.isnan(X["tdiv"]).sum(), "paid within 8q", (X["div8"] > 0).mean().round(3))
    ok = X["r4"] > 1e-3; age = H / np.where(ok, X["r4"], np.nan)
    print("Spearman with H/A:");
    for k in ("div8", "div12", "tdiv", "bad", "eq", "eq8", "r4", "rec", "gap"): m = np.isfinite(X[k]) & np.isfinite(H); s = spearmanr(X[k][m], H[m]); print(f"   {k:6s} rho {s[0]:+.3f} p {s[1]:.2g} n {m.sum()}")
    s = spearmanr(np.log(X["A"]), H); print("   logA   rho %+.3f p %.2g" % (s[0], s[1]))
    print("Spearman with age (H/r4):")
    for k in ("div8", "div12", "tdiv", "bad"): m = np.isfinite(X[k]) & np.isfinite(age); s = spearmanr(X[k][m], age[m]); print(f"   {k:6s} rho {s[0]:+.3f} p {s[1]:.2g} n {m.sum()}")
    def partial(y, x, zs):
        M = np.column_stack([np.ones(len(y))] + [rankdata(z) for z in zs]); f = lambda v: rankdata(v) - M @ np.linalg.lstsq(M, rankdata(v), rcond=None)[0]; a, b = f(y), f(x); return (a @ b) / np.sqrt(a @ a * (b @ b))
    print("partial rank corr of H with div8 given bad, r4, logA:", round(partial(H, X["div8"], [X["bad"], X["r4"], X["A"]]), 3), "| H with bad given r4, logA:", round(partial(H, X["bad"], [X["r4"], X["A"]]), 3), "approx sigma", round(1 / np.sqrt(n - 5), 3))
    g = X["div8"] > 0; print("H/A median %: paid within 8q", np.median(H[g]) * 100, "not", np.median(H[~g]) * 100)
    for a, b in ((2008, 2009), (2010, 2010), (2011, 2025)): m = (X["yr"] >= a) & (X["yr"] <= b) & ok; print(a, b, "n", m.sum(), "age median", np.median(age[m]).round(2), "H% median", (np.median(H[m]) * 100).round(1))
    bs = np.random.default_rng(0); m = np.where(ok)[0]; print("median age H/r4, bootstrap 95%", np.percentile([np.median(age[bs.choice(m, m.size)]) for _ in range(4000)], [2.5, 97.5]).round(2))
    # check of the rate itself: does the pace of the last year differ from the pace two years before?
    print("rate ratio r4/r8", pc((X["r4"] / X["r8"])[X["r8"] > 1e-3]))
