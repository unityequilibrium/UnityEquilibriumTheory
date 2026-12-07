"""Wave CV1 scan: the cavity's delay and lifted share in the hole-cluster loop (uet_cavity_loop).

R_crit(u) curves are read from the committed LD1 output (recomputed there from UP1/FD1)."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(Path(__file__).resolve().parent))
import uet_cavity_loop as cv  # noqa: E402
import uet_lift_spread as ls  # noqa: E402

LD1 = ROOT / "topics/0.2_Black_Hole_Physics/Result/ld1_lift_spread_2026-12-07.json"
OUT = ROOT / "topics/0.2_Black_Hole_Physics/Result/cv1_cavity_loop_2026-12-07.json"
CURVES = ("sphere_drag_a0_5e-3", "no_drag", "axial_skin_end_A20")
F_SHARE = {"cf1_median_eta0.1": 2.648e-3, "cf1_median_eta1.4": 1.891e-4}
LAMS, BETAS, FALLS, ETAS = (1.5, 2.0, 3.0), (0.3, 0.5, 0.8), (cv.FALL_FREE, 2.0, 4.0), (0.1, 0.3, 1.0)


def r4(d):
    return {k: (round(v, 4) if isinstance(v, float) else v) for k, v in d.items()}


def main() -> dict:
    ld1 = json.loads(LD1.read_text(encoding="utf-8"))
    lifts = ld1["lifts"]
    out = {"rise_time_tff": {f"lam{l}_beta{b}": round(cv.rise_time(l, b), 4) for l in LAMS for b in BETAS},
           "fall_time_free_tff": round(cv.FALL_FREE, 6), "displaced_share_gamma_4/3": cv.displaced_share(),
           "displaced_share_gamma_5/3": cv.displaced_share(5.0 / 3.0), "floor_10": {}, "grid": {}}
    for name in CURVES:
        curve = ls.RCurve(lifts, ld1["R_crit"][name])
        rows = {}
        for fname, f in F_SHARE.items():
            for lam in LAMS:
                for beta in BETAS:
                    for t_fall in FALLS:
                        for eta in ETAS:
                            key = f"{fname}_lam{lam}_beta{beta}_fall{round(t_fall, 3)}_eta{eta}"
                            rows[key] = r4(cv.floor_case(f, curve, 10.0, lam, beta, t_fall, eta))
        out["floor_10"][name] = rows
        grid = {}
        for m in (1.2, 1.5, 2.0, 3.0):
            for w in (0.2, 0.3, 0.5, 0.7, 1.0):
                xs, e, ok = cv.lowest_steady_floor(F_SHARE["cf1_median_eta0.1"], curve, m, w, 2.0, 0.5, cv.FALL_FREE, 1.0)
                grid[f"m{m}_w{w}"] = {"x_s": round(xs, 3), "steepness": round(e, 3), "steady": "yes" if ok else "no",
                                      "tau_tcool": round(cv.loop_delay(xs, 2.0, 0.5), 4)}
        out["grid"][name] = grid
        print(name, flush=True)
    OUT.write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
    return out


if __name__ == "__main__":
    main()
