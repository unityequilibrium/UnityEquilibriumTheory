"""Wave UP1 scan: threshold against lift factor, and the lift that gives t_cool/t_ff = 10, 20, 30 (uet_uplift)."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(Path(__file__).resolve().parent))
import uet_uplift as up  # noqa: E402

OUT = ROOT / "topics/0.2_Black_Hole_Physics/Result/up1_uplift_2026-12-07.json"
LIFTS = (1.05, 1.2, 1.5, 2.0, 3.0, 5.0, 10.0)
CASES = {"no_drag": (False, 5e-3), "drag_a0_5e-3": (True, 5e-3), "drag_a0_1e-3": (True, 1e-3), "drag_a0_2e-2": (True, 2e-2)}


def main() -> dict:
    out = {"delta0_vs_lift": {str(u): round(up.contrast_from_lift(u), 4) for u in LIFTS}, "cases": {}}
    for name, (drag, a0) in CASES.items():
        curve = {str(u): up.lift_threshold(u, drag, a0) for u in LIFTS}
        need = {}
        for target in (10.0, 20.0, 30.0):
            try:
                need[str(target)] = round(up.lift_for_ratio(target, drag, a0), 3)
            except ValueError:
                need[str(target)] = None
        out["cases"][name] = {"R_crit_vs_lift": {k: (None if v is None else round(v, 3)) for k, v in curve.items()},
                              "lift_for_ratio": need}
        print(name, out["cases"][name], flush=True)
    OUT.write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
    return out


if __name__ == "__main__":
    main()
