"""Wave PB1 applied: per-system jet budget from the JF1, CF1 and LS1 runs (Rafferty et al. 2006 systems).

Reads the committed JF1, CF1 and LS1 outputs; the spin-store half time is recomputed for every system from JL1
(uet_hole_feeding.spin_half_time_gyr). Baseline c_s = 10 km/s, A_MAX = 0.1; sensitivity: c_s 5 and 20 km/s, A_MAX = 1.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(Path(__file__).resolve().parent))
import uet_hole_feeding as hf  # noqa: E402
import uet_jet_budget as jb  # noqa: E402

RES = ROOT / "topics/0.2_Black_Hole_Physics/Result"
OUT = RES / "pb1_jet_budget_2026-12-07.json"
VARIANTS = [(10.0, 0.1), (5.0, 0.1), (20.0, 0.1), (10.0, 1.0), (5.0, 1.0)]


def _load(name: str) -> dict:
    return {s["name"]: s for s in json.loads((RES / name).read_text(encoding="utf-8"))["systems"]}


def main() -> dict:
    jf1, cf1, ls1 = _load("jf1_feeding_2026-12-07.json"), _load("cf1_cold_feeding_2026-12-07.json"), \
        _load("ls1_last_step_2026-12-07.json")
    rows = []
    for name in sorted(set(jf1) & set(cf1) & set(ls1)):
        j, c, l = jf1[name], cf1[name], ls1[name]
        f_base, a_base = c["f_spectral_eta01"], l["alpha_need_eta01"]["10.0"]
        row = {"name": name, "eta_hot": j["eta"], "f_eta01": f_base, "alpha_eta01_cs10": a_base,
               "spin_half_gyr": hf.spin_half_time_gyr(j["M_sun"], j["P_cav"]), "M_sun": j["M_sun"],
               "P_cav": j["P_cav"],
               "class": {f"cs{int(cs)}_amax{am}": jb.classify(j["eta"], f_base, a_base, cs, am) for cs, am in VARIANTS}}
        rows.append(row)
    base = "cs10_amax0.1"
    counts = {k: {cl: sum(r["class"][k] == cl for r in rows) for cl in jb.CLASSES}
              for k in rows[0]["class"]}
    moved = {k: sorted(r["name"] for r in rows if r["class"][k] != r["class"][base]) for k in rows[0]["class"]}
    summary = {"n_systems": len(rows), "baseline": base, "counts": counts, "moved_from_baseline": moved,
               "baseline_members": {cl: [r["name"] for r in rows if r["class"][base] == cl] for cl in jb.CLASSES},
               "spin_store_half_gyr_for_spin_class": {r["name"]: round(r["spin_half_gyr"], 3) for r in rows
                                                      if r["class"][base] == jb.CLASSES[3]}}
    OUT.write_text(json.dumps({"summary": summary, "systems": rows}, indent=1) + "\n", encoding="utf-8", newline="\n")
    return summary


if __name__ == "__main__":
    print(json.dumps(main(), indent=1))
