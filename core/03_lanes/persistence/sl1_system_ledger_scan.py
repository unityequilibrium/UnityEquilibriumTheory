"""Wave SL1 scan: whole-system lifetime with and without the hole's feedback, and who pays (uet_system_ledger)."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(Path(__file__).resolve().parent))
import uet_system_ledger as sl  # noqa: E402

OUT = ROOT / "topics/0.2_Black_Hole_Physics/Result/sl1_system_ledger_2026-12-07.json"
BASE = sl.Params()
ONE_AT_A_TIME = {
    "spin0": (0.0, 8.7e-4, 2.9e-3, 8.7e-3),  # hole / gas mass 3e-3, 1e-2, 3e-2 at spin energy 0.29 M c^2; 0 = accretion only
    "eps_slow": (5e-4, 2e-3),
    "tau_slow": (5.0, 30.0),
    "eta": (0.05, 0.3),
}


def case(p):
    a, b = sl.ledger(p, False), sl.ledger(p, True)
    r = {"no_feedback": a, "feedback": b, "spin_cost_formula": sl.spin_cost(p)}
    r["fuel_half_life_ratio"] = (b["fuel_half_life_gyr"] / a["fuel_half_life_gyr"]
                                 if a["fuel_half_life_gyr"] and b["fuel_half_life_gyr"] else None)
    r["tau_whole_ratio"] = {t: b["tau_whole_gyr"][t] / a["tau_whole_gyr"][t] for t in a["tau_whole_gyr"]}
    r["usable_left_end_ratio"] = b["end"]["usable_left"] / a["end"]["usable_left"] if a["end"]["usable_left"] > 1e-8 else None
    return r


def main() -> dict:
    out = {"base": {k: getattr(BASE, k) for k in BASE.__dataclass_fields__}, "base_case": case(BASE),
           "grid_tdep_sstar": {}, "one_at_a_time": {}}
    for t_dep in (0.1, 0.3, 1.0):
        for s in (0.01, 0.03, 0.1):
            c = case(sl.with_(BASE, t_dep=t_dep, s_star=s))
            out["grid_tdep_sstar"][f"tdep{t_dep}_s{s}"] = {
                "fuel_half_life_no_fb": c["no_feedback"]["fuel_half_life_gyr"],
                "fuel_half_life_fb": c["feedback"]["fuel_half_life_gyr"], "ratio": c["fuel_half_life_ratio"],
                "tau_whole_ratio_0.05_1_10": [c["tau_whole_ratio"][t] for t in ("0.05", "1.0", "10.0")],
                "spin_used_end": c["feedback"]["end"]["spin_used"], "spin_cost_formula": c["spin_cost_formula"],
                "usable_left_end_ratio": c["usable_left_end_ratio"], "spin_empty_gyr": c["feedback"]["spin_empty_gyr"]}
            print(t_dep, s, round(c["fuel_half_life_ratio"], 3), flush=True)
    for k, vals in ONE_AT_A_TIME.items():
        for v in vals:
            out["one_at_a_time"][f"{k}={v}"] = case(sl.with_(BASE, **{k: v}))
    out["small_hole_low_sstar"] = case(sl.with_(BASE, spin0=8.7e-4, s_star=0.01))
    OUT.write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
    return out


if __name__ == "__main__":
    main()
