"""Wave JF1 applied to Rafferty et al. 2006: jet efficiency against hot (Bondi) gas, system by system.

Reproduction of published per-system numbers (Rafferty Table 3 Bondi ratios) by a second route, plus the JL1
spin-store time; not a Test Card and not a confrontation. Data: RAFFERTY2006_CAVITY_TABLES (Tables 2, A2) and
RAFFERTY2006_TABLE_3 (hole masses, Bondi ratios); sha256 checked against the manifest. Mass as in the paper:
measured, else from sigma, else from K-band luminosity.
"""

from __future__ import annotations

import hashlib
import json
import re
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(Path(__file__).resolve().parent))
import t045_bubble_only_balance as t45  # noqa: E402
import uet_hole_feeding as hf  # noqa: E402

OUT = ROOT / "topics/0.2_Black_Hole_Physics/Result/jf1_feeding_2026-12-07.json"


def _read(data_id: str) -> str:
    man = json.loads((ROOT / "docs/standard/data_manifest.json").read_text(encoding="utf-8"))
    e = next(x for x in man["entries"] if x["data_id"] == data_id)
    raw = (ROOT / e["path"]).read_bytes()
    if hashlib.sha256(raw).hexdigest() != e["sha256"]:
        raise SystemExit(f"{data_id}: sha256 does not match the manifest")
    return raw.decode("latin-1")


def table3(text: str) -> dict:
    out = {}
    for line in text.splitlines():
        row = re.split(r"\s{2,}", line.strip())
        if len(row) >= 6 and t45._is_name(row[0]) and row[0] != "System":
            m = next((t45._value(x) for x in row[1:4] if t45._value(x) is not None), None)
            out[row[0]] = {"m9": m, "row": row}
    return out


def bondi_ratio(row: list[str]):
    """Rafferty's Bondi ratio: the first value after the two 'x 10^n' factors (mass change, growth rate)."""
    parts = re.split(r"[×�]\s*10-?[0-9]+", "  ".join(row[4:]))
    if len(parts) < 3 or not parts[2].strip():
        return None
    return t45._value(parts[2].strip().split()[0])


def main() -> dict:
    t2, _, a2 = t45.parse(_read("RAFFERTY2006_CAVITY_TABLES"))
    a2_rows = {}
    for line in _read("RAFFERTY2006_CAVITY_TABLES").split("## TABLE A2")[1].splitlines():
        row = re.split(r"\s{2,}", line.strip())
        if len(row) == 5 and t45._is_name(row[0]):
            a2_rows[row[0]] = {"kT": t45._value(row[1]), "ne": t45._value(row[2]), "rb": t45._value(row[4])}
    t3 = table3(_read("RAFFERTY2006_TABLE_3"))
    systems = []
    for name, r2 in t2.items():
        if name == "System" or r2["pcav"] is None or name not in a2_rows or name not in t3 or t3[name]["m9"] is None:
            continue
        a, m = a2_rows[name], t3[name]["m9"] * 1e9
        if None in (a["kT"], a["ne"]):
            continue
        p = r2["pcav"] * 1e42
        eta = hf.efficiency(p, a["ne"], a["kT"], m)
        br = bondi_ratio(t3[name]["row"])
        systems.append({"name": name, "M_sun": m, "kT_keV": a["kT"], "n_e": a["ne"], "P_cav": p, "eta": eta,
                        "eta_from_paper": None if br is None else 0.1 * br,
                        "R_B_kpc": hf.bondi_radius_kpc(a["kT"], m), "R_B_paper_kpc": a["rb"],
                        "class": hf.feeding_class(eta),
                        "spin_half_gyr": hf.spin_half_time_gyr(m, p) if eta > hf.MAD_CEILING else None})
    etas = np.array([s["eta"] for s in systems])
    pair = [(s["eta"], s["eta_from_paper"]) for s in systems if s["eta_from_paper"]]
    rb = [(s["R_B_kpc"], s["R_B_paper_kpc"]) for s in systems if s["R_B_paper_kpc"]]
    summary = {
        "n_systems": len(systems),
        "classes": {c: sum(s["class"] == c for s in systems) for c in ("hot gas pays", "needs spin draw", "hot gas cannot pay")},
        "median_eta": float(np.median(etas)), "min_eta": float(etas.min()), "max_eta": float(etas.max()),
        "median_log10_eta_over_paper": float(np.median([np.log10(a / b) for a, b in pair])) if pair else None,
        "n_paper_pairs": len(pair),
        "median_RB_over_paper": float(np.median([a / b for a, b in rb])) if rb else None,
        "spin_half_gyr_for_cannot_pay": sorted(round(s["spin_half_gyr"], 3) for s in systems if s["spin_half_gyr"]),
    }
    res = {"summary": summary, "systems": systems}
    OUT.write_text(json.dumps(res, indent=1) + "\n", encoding="utf-8", newline="\n")
    return summary


if __name__ == "__main__":
    print(json.dumps(main(), indent=1))
