"""Wave FD1 scan: lift needed for t_cool/t_ff = 10 and fall speeds for each drag case (uet_filament_drag)."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(Path(__file__).resolve().parent))
import uet_filament_drag as fd  # noqa: E402
import uet_spherical_compression as sc  # noqa: E402

OUT = ROOT / "topics/0.2_Black_Hole_Physics/Result/fd1_filament_drag_2026-12-07.json"
KT, R0_KPC = 4.0, 10.0


def main() -> dict:
    nu = fd.nu_code(KT, R0_KPC, 10.0)
    cases = {
        "sphere_UP1": (sc.C_DRAG, 0.0),
        "none": (0.0, 0.0),
        "end_cap_A200": (fd.c_eq_end(1.0, 200.0), 0.0),
        "end_cap_A20": (fd.c_eq_end(1.0, 20.0), 0.0),
        "skin_0.005": (fd.c_eq_skin(0.005), 0.0),
        "skin_0.01_plus_end_A20": (fd.c_eq_skin(0.01) + fd.c_eq_end(1.0, 20.0), 0.0),
        "viscous_spitzer_1e-2": (0.0, 1e-2 * nu),
        "viscous_spitzer_1e-1": (0.0, 1e-1 * nu),
        "viscous_spitzer_full": (0.0, nu),
    }
    vu = fd.velocity_unit_kms(KT)
    out = {"kT_keV": KT, "r0_kpc": R0_KPC, "a0_r0": sc.A0, "nu_spitzer_code_units": nu, "velocity_unit_kms": vu,
           "cases": {}}
    for name, (c, n0) in cases.items():
        u10 = fd.lift_for_ratio(10.0, c, n0)
        vmax, outcome = fd.peak_speed(10.0, u10, c, n0)
        vmax2, out2 = fd.peak_speed(10.0, 2.0, c, n0)
        out["cases"][name] = {"c_eq": c, "nu0": n0, "lift_for_10": round(u10, 3),
                              "peak_speed_kms_at_that_lift": round(vmax * vu, 1), "outcome": outcome,
                              "rcrit_at_lift_2": fd.critical_ratio(2.0, c, n0, n_iter=20),
                              "peak_speed_kms_lift_2_R0_10": round(vmax2 * vu, 1), "outcome_lift_2_R0_10": out2}
        print(name, out["cases"][name], flush=True)
    OUT.write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
    return out


if __name__ == "__main__":
    main()
