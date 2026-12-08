"""Wave SH1 scan: global modes per degree l and grid, and the sheet shape that gives t_cool/t_ff = 10 (uet_shell_modes)."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(Path(__file__).resolve().parent))
import uet_shell_modes as sh  # noqa: E402

OUT = ROOT / "topics/0.2_Black_Hole_Physics/Result/sh1_shell_modes_2026-12-07.json"
R_IN, R_OUT = 0.05, 2.0


def main() -> dict:
    grid = {}
    for R0 in (1.0, 10.0, 30.0):
        n2 = lambda r: sh.atmosphere(r, R0)[0]  # noqa: E731
        tti = lambda r: sh.atmosphere(r, R0)[1]  # noqa: E731
        grid[str(R0)] = {"limit_1_over_tTI_rin": round(1.0 / sh.atmosphere(R_IN, R0)[1], 3),
                         "fastest_rate": {str(l): {str(n): round(float(sh.global_modes(l * (l + 1), R_IN, R_OUT, n, n2,
                                                                                         tti).real.max()), 3)
                                                   for n in (100, 200, 400, 800)} for l in (1, 2, 4, 10)}}
        print(R0, grid[str(R0)], flush=True)
    rc1 = sh.sheet_critical_ratio(1.0)
    f, ratio, delta = sh.sheet_shape_for_ratio(10.0, rc1)
    check = sh.sheet_critical_ratio(f, lo=1.0, hi=100.0)
    out = {"domain": [R_IN, R_OUT], "global_fastest_vs_grid": grid, "sheet_rcrit_f1": rc1, "f_for_10": f,
           "kr_over_kh_for_10": ratio, "half_thickness_r0_for_10": delta, "rcrit_at_f_for_10_direct": check}
    print(out, flush=True)
    OUT.write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
    return out


if __name__ == "__main__":
    main()
