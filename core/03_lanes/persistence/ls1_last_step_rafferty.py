"""Wave LS1 applied to the CF1 hole rates: what disc alpha does each Rafferty et al. 2006 system need?

Reads topics/0.2_Black_Hole_Physics/Result/cf1_cold_feeding_2026-12-07.json (hole rate P_cav / (eta c^2) at eta = 0.1;
eta = 1.4 is 14 times less). Effective sound speed 5, 10, 20 km/s (AI range). No new data; no pass or fail.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(Path(__file__).resolve().parent))
import uet_last_step as ls  # noqa: E402

CF1 = ROOT / "topics/0.2_Black_Hole_Physics/Result/cf1_cold_feeding_2026-12-07.json"
OUT = ROOT / "topics/0.2_Black_Hole_Physics/Result/ls1_last_step_2026-12-07.json"
SOUND = (5.0, 10.0, 20.0)


def main() -> dict:
    systems = []
    for s in json.loads(CF1.read_text(encoding="utf-8"))["systems"]:
        row = {"name": s["name"], "jf1_class": s["jf1_class"], "mdot_eta01": s["mdot_hole_eta01"],
               "alpha_need_eta01": {c: ls.alpha_needed(s["mdot_hole_eta01"], c) for c in SOUND},
               "alpha_need_eta14": {c: ls.alpha_needed(s["mdot_hole_eta01"] * 0.1 / 1.4, c) for c in SOUND}}
        systems.append(row)
    summary = {"n_systems": len(systems),
               "mdot_max_alpha001_msun_yr": {c: ls.msun_per_yr(ls.mdot_max(0.01, c)) for c in SOUND}}
    for key in ("alpha_need_eta01", "alpha_need_eta14"):
        for c in SOUND:
            a = np.array([s[key][c] for s in systems])
            summary[f"{key}_cs{int(c)}"] = {"median": float(np.median(a)), "max": float(a.max()),
                                           "n_above_0.1": int(np.sum(a > 0.1)), "n_above_1": int(np.sum(a > 1)),
                                           "names_above_1": sorted(s["name"] for s in systems if s[key][c] > 1)}
    OUT.write_text(json.dumps({"summary": summary, "systems": systems}, indent=1) + "\n", encoding="utf-8",
                   newline="\n")
    return summary


if __name__ == "__main__":
    print(json.dumps(main(), indent=1))
