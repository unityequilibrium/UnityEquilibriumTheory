"""Wave LD1 scan: switch steepness and pinned t_cool/t_ff from the spread of uplift (uet_lift_spread)."""

from __future__ import annotations

import json
import sys
from math import exp, log
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(Path(__file__).resolve().parent))
import uet_filament_drag as fd  # noqa: E402
import uet_lift_spread as ls  # noqa: E402
import uet_uplift as up  # noqa: E402

OUT = ROOT / "topics/0.2_Black_Hole_Physics/Result/ld1_lift_spread_2026-12-07.json"
LIFTS = (1.05, 1.2, 1.5, 2.0, 3.0, 5.0, 10.0)
F_SHARE = {"cf1_median_eta0.1": 2.648e-3, "cf1_median_eta1.4": 1.891e-4, "cf1_max_eta0.1": 6.09e-2}
EPS = (1.0, 0.3, 0.1)
DELAYS = (0.1, 0.3, 1.0)
TARGET = 10.0


def curves() -> dict:
    c = {
        "sphere_drag_a0_5e-3": [up.lift_threshold(u, True, 5e-3) for u in LIFTS],
        "sphere_drag_a0_1e-3": [up.lift_threshold(u, True, 1e-3) for u in LIFTS],
        "sphere_drag_a0_2e-2": [up.lift_threshold(u, True, 2e-2) for u in LIFTS],
        "no_drag": [up.lift_threshold(u, False) for u in LIFTS],
        "axial_skin_end_A20": [fd.critical_ratio(u, c_eq=fd.c_eq_skin(0.01) + fd.c_eq_end(1.0, 20.0)) for u in LIFTS],
    }
    return c


def main() -> dict:
    raw = curves()
    out = {"lifts": LIFTS, "R_crit": {k: [round(v, 4) for v in r] for k, r in raw.items()}, "target_x": TARGET,
           "critical_gain": {}, "max_steepness": {}, "per_curve": {}}
    for tau in DELAYS:
        g = ls.critical_gain(tau)
        out["critical_gain"][str(tau)] = round(g, 4)
        out["max_steepness"][str(tau)] = round(g / 0.9, 4)
    for name, r in raw.items():
        cv = ls.RCurve(LIFTS, r)
        y10 = cv.ln_lift(TARGET)
        row = {"lift_for_10": round(exp(y10), 4), "gamma_at_10": round(cv.gamma(y10), 4),
               "gamma_vs_lift": {str(u): round(cv.gamma(log(u)), 4) for u in LIFTS}, "cases": {}}
        for fname, f in F_SHARE.items():
            for eps in EPS:
                if f >= eps:
                    continue
                case = {}
                for tau in DELAYS:
                    w, med = ls.lognormal_for(TARGET, f, cv, tau, eps)
                    case[f"lognormal_tau_{tau}"] = {"min_width_ln_u": round(w, 4), "max_median_lift": round(med, 4)}
                wp, ep = ls.pareto_for(TARGET, f, cv, eps)
                case["pareto"] = {"scale_ln_u": round(wp, 4), "index": round(1 / wp, 4), "steepness": round(ep, 4),
                                  "steady_at_tau": {str(t): ep < out["max_steepness"][str(t)] for t in DELAYS}}
                fixed = {}
                for med in (1.2, 1.5, 2.0, 3.0):
                    for w in (0.2, 0.3, 0.5, 0.7, 1.0):
                        xs, e = ls.pinned(f, cv, "lognormal", med, w, eps)
                        fixed[f"m{med}_w{w}"] = {"x_s": round(xs, 3), "steepness": round(e, 3),
                                                 "steady_tau_0.3": "yes" if e < out["max_steepness"]["0.3"] else "no"}
                case["lognormal_grid"] = fixed
                row["cases"][f"{fname}_eps{eps}"] = case
        out["per_curve"][name] = row
        print(name, row["lift_for_10"], row["gamma_at_10"], flush=True)
    OUT.write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
    return out


if __name__ == "__main__":
    main()
