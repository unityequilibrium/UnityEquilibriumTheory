"""Wave CF1 applied to Rafferty et al. 2006: what fraction of the cooling gas must each hole take?

Applies uet_cold_feeding.py to Table 2 (P_cav, L_cool, spectral net cooling rate) and Table A2 (central kT) of
RAFFERTY2006_CAVITY_TABLES, sha256 checked against the manifest; the JF1 class of each system is read from the JF1 run.
A reproduction of the field's budget, not a Test Card: no pass or fail. Temperature of the cooling gas: central kT
and twice it (AI bracket). Efficiency: eta = 0.1 (field round value) and 1.4 (MAD ceiling).
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(Path(__file__).resolve().parent))
import jf1_feeding_rafferty as jf1  # noqa: E402
import t045_bubble_only_balance as t45  # noqa: E402
import uet_cold_feeding as cf  # noqa: E402

OUT = ROOT / "topics/0.2_Black_Hole_Physics/Result/cf1_cold_feeding_2026-12-07.json"
JF1 = ROOT / "topics/0.2_Black_Hole_Physics/Result/jf1_feeding_2026-12-07.json"


def main() -> dict:
    text = jf1._read("RAFFERTY2006_CAVITY_TABLES")
    _, _, a2 = t45.parse(text)
    mcool = {}
    for row in t45._blocks(text)["TABLE 2"]:
        if len(row) == 7 and t45._is_name(row[0]):
            mcool[row[0]] = {"pcav": t45._value(row[2]), "lcool": t45._value(row[5]), "mspec": t45._value(row[4])}
    jf1_class = {s["name"]: s["class"] for s in json.loads(JF1.read_text(encoding="utf-8"))["systems"]}
    systems = []
    for name, r in mcool.items():
        kT = a2.get(name, {}).get("kT")
        if None in (r["pcav"], r["lcool"], kT):
            continue
        p, l = r["pcav"] * 1e42, r["lcool"] * 1e42
        s = {"name": name, "kT_keV": kT, "P_cav": p, "L_cool": l,
             "mdot_cool_classical": [cf.msun_per_yr(cf.cooling_rate(l, c * kT)) for c in (1, 2)],
             "mdot_spectral": r["mspec"], "mdot_hole_eta01": cf.msun_per_yr(cf.hole_rate(p, 0.1)),
             "f_classical_eta01": [cf.fraction_needed(p, l, c * kT, 0.1) for c in (1, 2)],
             "jf1_class": jf1_class.get(name)}
        s["f_spectral_eta01"] = s["mdot_hole_eta01"] / r["mspec"] if r["mspec"] else None
        s["f_spectral_eta14"] = s["f_spectral_eta01"] * 0.1 / 1.4 if s["f_spectral_eta01"] else None
        s["spectral_over_classical"] = r["mspec"] / s["mdot_cool_classical"][0] if r["mspec"] else None
        systems.append(s)
    fc = np.array([s["f_classical_eta01"][0] for s in systems])
    sp = [s for s in systems if s["f_spectral_eta01"]]
    fs = np.array([s["f_spectral_eta01"] for s in sp])
    ratio = np.array([s["spectral_over_classical"] for s in sp])
    cannot = [s for s in sp if s["jf1_class"] == "hot gas cannot pay"]
    summary = {
        "n_systems": len(systems), "n_with_spectral_rate": len(sp),
        "median_f_classical_eta01": [float(np.median([s["f_classical_eta01"][i] for s in systems])) for i in (0, 1)],
        "range_f_classical_eta01": [float(fc.min()), float(fc.max())],
        "median_mdot_hole_eta01": float(np.median([s["mdot_hole_eta01"] for s in systems])),
        "median_spectral_over_classical": float(np.median(ratio)),
        "median_f_spectral_eta01": float(np.median(fs)), "range_f_spectral_eta01": [float(fs.min()), float(fs.max())],
        "n_f_spectral_eta01_above_1": int(np.sum(fs > 1)),
        "names_f_spectral_eta01_above_0p1": sorted(s["name"] for s in sp if s["f_spectral_eta01"] > 0.1),
        "n_f_spectral_eta14_above_1": int(sum(s["f_spectral_eta14"] > 1 for s in sp)),
        "jf1_cannot_pay_with_spectral": len(cannot),
        "jf1_cannot_pay_median_f_spectral_eta01": float(np.median([s["f_spectral_eta01"] for s in cannot])) if cannot else None,
    }
    OUT.write_text(json.dumps({"summary": summary, "systems": systems}, indent=1) + "\n", encoding="utf-8", newline="\n")
    return summary


if __name__ == "__main__":
    print(json.dumps(main(), indent=1))
