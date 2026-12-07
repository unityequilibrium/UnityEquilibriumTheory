"""Wave FC1 scan: Field length and sheet survival over T, t_cool/t_ff and degree l (uet_sheet_conduction)."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(Path(__file__).resolve().parent))
import uet_sheet_conduction as fc  # noqa: E402

OUT = ROOT / "topics/0.2_Black_Hole_Physics/Result/fc1_sheet_conduction_2026-12-07.json"
SHEETS = {1: 0.092, 2: 0.053, 4: 0.029, 10: 0.012}  # SH1 half-thickness (r0) for t_cool/t_ff = 10
TEMPS, RATIOS = (1.0, 2.0, 4.0, 8.0), (3.0, 10.0, 30.0)


def main() -> dict:
    rows = []
    for kt in TEMPS:
        for R0 in RATIOS:
            base = fc.sheet_survival(kt, 10.0, R0, 1.0, SHEETS[1], 1)
            row = {"kT_keV": kt, "R0": R0, "n_e_at_10kpc": round(base["n_e"], 4),
                   "t_cool_Gyr_at_10kpc": round(base["t_cool_yr"] / 1e9, 4),
                   "lambda_F_over_r0_spitzer": round(base["lambda_F_kpc"] / 10.0, 3),
                   "mfp_over_delta_l1": round(base["mfp_over_delta"], 4), "sheets": {}}
            for l, d in SHEETS.items():
                s = fc.sheet_survival(kt, 10.0, R0, 1.0, d, l)
                row["sheets"][str(l)] = {"x_isotropic_spitzer": round(s["x_isotropic"], 3),
                                         "x_along_sheet_spitzer": round(s["x_along_sheet"], 4),
                                         "max_suppression_survive": fc.max_suppression_for_survival(kt, 10.0, R0, d, l),
                                         "max_suppression_keep_half": fc.max_suppression_for_survival(kt, 10.0, R0, d, l,
                                                                                                      0.5)}
            rows.append(row)
    r0_check = {str(r0): round(fc.sheet_survival(4.0, r0, 10.0, 1.0, SHEETS[1], 1)["x_isotropic"], 6)
                for r0 in (10.0, 20.0, 40.0)}
    out = {"release_radius_kpc_for_densities": 10.0, "x_independent_of_r0_check": r0_check, "rows": rows}
    OUT.write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
    return out


if __name__ == "__main__":
    o = main()
    for r in o["rows"]:
        print(r["kT_keV"], r["R0"], r["lambda_F_over_r0_spitzer"],
              {k: (v["x_isotropic_spitzer"], v["x_along_sheet_spitzer"], "%.2g" % v["max_suppression_survive"])
               for k, v in r["sheets"].items()})
    print(o["x_independent_of_r0_check"])
