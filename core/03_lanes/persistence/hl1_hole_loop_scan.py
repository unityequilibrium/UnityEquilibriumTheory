"""Wave HL1 scan: pinning, critical delay and the closest steady approach to the threshold (uet_hole_loop)."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(Path(__file__).resolve().parent))
import uet_hole_loop as hl  # noqa: E402

OUT = ROOT / "topics/0.2_Black_Hole_Physics/Result/hl1_hole_loop_2026-12-07.json"
F_SHARE = {"cf1_median_eta0.1": 2.648e-3, "cf1_median_eta1.4": 1.891e-4, "cf1_max_eta0.1": 6.09e-2}
T_E, K = 5.0 / 3.0, 40


def main() -> dict:
    out = {"t_E_over_t_cool": T_E, "chain_stages": K, "pinning": {}, "critical_delay": {}, "closest_steady": {}}
    for name, f in F_SHARE.items():
        out["pinning"][name] = {str(n): round(hl.pinned_ratio(f, n), 3) for n in (2, 4, 10, 20)}
    for t_c in (0.1, 0.3):
        rows = {}
        for n in (1.2, 2, 4, 10, 20):
            G = hl.loop_gain(F_SHARE["cf1_median_eta0.1"], n)
            tc = hl.critical_delay(G, T_E, t_c, K)
            per = 2 * 3.141592653589793 / hl.growth(G, T_E, t_c, tc, K)[1] if tc else None
            rows[str(n)] = {"G": round(G, 3), "tau_crit_tcool": tc and round(tc, 4), "period_at_onset_tcool": per and round(per, 3)}
        out["critical_delay"][f"t_c_{t_c}"] = rows
    for name, f in F_SHARE.items():
        rows = {}
        for tau in (0.1, 0.3, 1.0):
            nmax = hl.max_steepness(tau, f)
            rows[str(tau)] = {"n_max": nmax and round(nmax, 3), "min_x_s_over_xstar": nmax and round(hl.pinned_ratio(f, nmax), 3)}
        out["closest_steady"][name] = rows
    OUT.write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
    return out


if __name__ == "__main__":
    print(json.dumps(main(), indent=1))
