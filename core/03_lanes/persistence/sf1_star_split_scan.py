"""Wave SF1 scan: floor and star share when the condensate feeds both stars and the hole (uet_star_split)."""

from __future__ import annotations

import json
import sys
from pathlib import Path
from statistics import median

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(Path(__file__).resolve().parent))
import uet_cavity_loop as cv  # noqa: E402
import uet_lift_spread as ls  # noqa: E402
import uet_star_split as sf  # noqa: E402

LD1 = ROOT / "topics/0.2_Black_Hole_Physics/Result/ld1_lift_spread_2026-12-07.json"
OUT = ROOT / "topics/0.2_Black_Hole_Physics/Result/sf1_star_split_2026-12-08.json"
F = 2.648e-3
S_GRID = (0.0, 0.003, 0.01, 0.03, 0.1)
ETAS = (0.1, 1.0)
MEDIANS = (1.2, 1.5, 2.0, 3.0)
WIDTHS = (0.2, 0.3, 0.5, 0.7, 1.0)
FLOORS = (10.0, 20.0, 30.0)
LAM, BETA = 2.0, 0.5


def _r(v, k=4):
    return float(f"{v:.{k}g}")


def main() -> dict:
    ld1 = json.loads(LD1.read_text(encoding="utf-8"))
    lifts = ld1["lifts"]
    curves = {k: ls.RCurve(lifts, v) for k, v in ld1["R_crit"].items()}
    out = {"f": F, "lam": LAM, "beta": BETA, "forward": {}, "inverse": {}, "summary_forward": {},
           "summary_inverse": {}}
    pool = {s: [] for s in S_GRID}
    for name, curve in curves.items():
        for eta in ETAS:
            eps = cv.lifted_share(eta)
            key = f"{name}_eta{eta}"
            rows = {}
            for m in MEDIANS:
                for w in WIDTHS:
                    base = None
                    for s in S_GRID:
                        if sf.condensing_share(s, F) >= eps:
                            rows[f"m{m}_w{w}_s{s}"] = {"possible": "no"}
                            pool[s].append(None)
                            continue
                        xs, e = sf.pinned_with_stars(s, F, curve, "lognormal", m, w, eps)
                        ok = cv.steady(e, cv.loop_delay(xs, LAM, BETA))
                        base = xs if s == 0.0 else base
                        rows[f"m{m}_w{w}_s{s}"] = {"x_s": _r(xs), "steepness": _r(e), "steady": "yes" if ok else "no",
                                                   "ratio_to_no_stars": _r(xs / base)}
                        pool[s].append((xs, e, ok, xs / base))
            out["forward"][key] = rows
            inv = {}
            for x in FLOORS:
                vals = [sf.star_share(x, F, curve, "lognormal", m, w, eps) for m in MEDIANS for w in WIDTHS]
                inv[str(x)] = {"min": _r(min(vals)), "median": _r(median(vals)), "max": _r(max(vals)),
                               "share_nonnegative": _r(sum(v >= 0 for v in vals) / len(vals))}
            out["inverse"][key] = inv
    for s, items in pool.items():
        good = [t for t in items if t is not None]
        n = len(items)
        out["summary_forward"][str(s)] = {
            "cases": n, "possible": len(good),
            "median_x_s": _r(median(t[0] for t in good)),
            "median_ratio_to_no_stars": _r(median(t[3] for t in good)),
            "min_ratio": _r(min(t[3] for t in good)), "max_ratio": _r(max(t[3] for t in good)),
            "share_floor_10_30": _r(sum(10 <= t[0] <= 30 for t in good) / n),
            "share_floor_10_30_and_steady": _r(sum(10 <= t[0] <= 30 and t[2] for t in good) / n),
            "share_steady": _r(sum(t[2] for t in good) / n)}
    for x in FLOORS:
        allv = []
        for curve in curves.values():
            for eta in ETAS:
                eps = cv.lifted_share(eta)
                allv += [sf.star_share(x, F, curve, "lognormal", m, w, eps) for m in MEDIANS for w in WIDTHS]
        pos = sorted(v for v in allv if v >= 0)
        out["summary_inverse"][str(x)] = {
            "cases": len(allv), "share_nonnegative": _r(len(pos) / len(allv)),
            "median_of_nonnegative": _r(median(pos)) if pos else None,
            "q10_q90_of_nonnegative": [_r(pos[len(pos) // 10]), _r(pos[(9 * len(pos)) // 10])] if pos else None}
    OUT.write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({"summary_forward": out["summary_forward"], "summary_inverse": out["summary_inverse"]}, indent=1))
    return out


if __name__ == "__main__":
    main()
