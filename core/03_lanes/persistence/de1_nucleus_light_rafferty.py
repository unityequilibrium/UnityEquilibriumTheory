"""Wave DE1 applied: predicted nuclear luminosity per system for each way of paying the jet.

Reads the committed JF1 (hole mass, P_cav, Bondi efficiency and radius) and PB1 (class) outputs. For each system:
L_nuc for the disc (eta = 0.1), MAD (eta = 1.4) and spin-store (hot gas only) scenarios, over the four electron-heating
values of Xie & Yuan 2012 (the spread is the model band). Two scenarios are "separable" in a system if their bands do
not overlap. No measured nuclei are read: this is a forecast before any Test Card.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(Path(__file__).resolve().parent))
import uet_nucleus_light as nl  # noqa: E402

RES = ROOT / "topics/0.2_Black_Hole_Physics/Result"
OUT = RES / "de1_nucleus_light_2026-12-07.json"
C2 = nl.C**2


def _band(f) -> list[float]:
    vals = [f(d) for d in nl.XY12]
    return [min(vals), max(vals)]


def main() -> dict:
    jf1 = {s["name"]: s for s in json.loads((RES / "jf1_feeding_2026-12-07.json").read_text(encoding="utf-8"))["systems"]}
    pb1 = json.loads((RES / "pb1_jet_budget_2026-12-07.json").read_text(encoding="utf-8"))["systems"]
    rows = []
    for s in pb1:
        j = jf1[s["name"]]
        m, p = j["M_sun"], j["P_cav"]
        mdot_b = p / (j["eta"] * C2)
        mdot_spin = nl.horizon_rate_from_bondi(mdot_b, j["R_B_kpc"], m)
        row = {"name": s["name"], "class": s["class"]["cs10_amax0.1"], "M_sun": m, "P_cav": p,
               "mdot_edd_disc": p / (0.1 * C2) / nl.mdot_edd(m), "mdot_edd_mad": p / (1.4 * C2) / nl.mdot_edd(m),
               "mdot_edd_spin": mdot_spin / nl.mdot_edd(m),
               "L_disc": _band(lambda d: nl.jet_scenario_luminosity(p, 0.1, m, d)),
               "L_mad": _band(lambda d: nl.jet_scenario_luminosity(p, 1.4, m, d)),
               "L_spin": _band(lambda d: nl.luminosity(mdot_spin, m, d)),
               "disc_mass_100pc_cs10": nl.toomre_disc_mass(10.0, m, 0.1)}
        row["disc_vs_mad_separable"] = row["L_disc"][0] > row["L_mad"][1]
        row["mad_vs_spin_separable"] = row["L_mad"][0] > row["L_spin"][1]
        row["gap_disc_mad_dex"] = float(np.log10(row["L_disc"][0] / row["L_mad"][1]))
        row["gap_mad_spin_dex"] = float(np.log10(row["L_mad"][0] / row["L_spin"][1]))
        rows.append(row)
    summary = {"n_systems": len(rows),
               "n_disc_vs_mad_separable": sum(r["disc_vs_mad_separable"] for r in rows),
               "n_mad_vs_spin_separable": sum(r["mad_vs_spin_separable"] for r in rows),
               "median_gap_disc_mad_dex": float(np.median([r["gap_disc_mad_dex"] for r in rows])),
               "median_gap_mad_spin_dex": float(np.median([r["gap_mad_spin_dex"] for r in rows])),
               "median_mdot_edd_disc": float(np.median([r["mdot_edd_disc"] for r in rows])),
               "median_mdot_edd_spin": float(np.median([r["mdot_edd_spin"] for r in rows])),
               "spin_class": {r["name"]: {"L_mad": r["L_mad"], "L_spin": r["L_spin"], "gap_dex": r["gap_mad_spin_dex"]}
                              for r in rows if r["class"] == "needs the spin store"},
               "median_disc_mass_100pc": float(np.median([r["disc_mass_100pc_cs10"] for r in rows]))}
    OUT.write_text(json.dumps({"summary": summary, "systems": rows}, indent=1) + "\n", encoding="utf-8", newline="\n")
    return summary


if __name__ == "__main__":
    print(json.dumps(main(), indent=1))
