"""Draft Test Card T052 prediction method: does m_p/m_e stay within the data in route B? (core matter sector)

Brief: core/PROPOSAL_T051_T052_ROUTE_B_2026-12-10.md. Same question, data and criteria as T050, with the route-B physics:
- mu moves as Delta ln mu = ln[(1 - w) s^(2/9) + w s] - ln s (wave NP3, uet_mu_route_b.dln_mu_exact), not Delta ln s;
- g_c at the route-B MICROSCOPE bound from T051's method at lambda = 1e12 m (the light psi of T040), not T016's bound.
Fixed method:
    g_c_B = T051 g_c_max(1e12 m) computed by t051_route_b_microscope.compute (MICROSCOPE rows, sha-checked)
    c_B = uet_portal_cosmology.c_portal(g_c_B); psi history at T040's best point (as T050), z = 0.88582
    Delta ln s(z) = (1/2) ln[(1 - c_B psi(z))/(1 - c_B psi(0))]; d ln s/dt today = -(c_B/2) H0 (dpsi/dN)/(1 - c_B psi0)
    pred Delta mu/mu = expm1(dln_mu_exact(Delta ln s)); pred drift = (Q_p - 1) d ln s/dt
    pulls and verdict exactly as T050 (methanol three-line joint fit and Lange 2021 clock value)
Do not run against the data before the card is APPROVED by the author (the script checks the card).
"""

from __future__ import annotations

import importlib
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CARD = ROOT / "docs/standard/tests/T052.json"
Z_ABSORBER = 0.88582


def _approved() -> bool:
    if not CARD.exists():
        return False
    card = json.loads(CARD.read_text(encoding="utf-8"))
    return card.get("status") == "APPROVED" and card.get("approval", {}).get("role") == "AUTHOR"


def prediction() -> dict:
    t051 = importlib.import_module("core.03_lanes.scalar_tensor.t051_route_b_microscope")
    mb = importlib.import_module("core.03_lanes.scalar_tensor.uet_mu_route_b")
    mr = importlib.import_module("core.03_lanes.observation.uet_mass_ratio_drift")
    g_c = t051.compute(t051._values())["bounds"]["1.000e+12"]["g_c_max_eV"]
    c = mr.pc.c_portal(g_c)
    cf, frw = mr.cf, mr.frw
    bg, _ = frw.calibrated(cf.BEST[1], cf.BEST[2], cf.BEST[0], omega_m0=cf.OM, steps=1200)
    pz, p0, d0 = mr.history_point(bg, cf.BEST[0], z=Z_ABSORBER)
    dln_s = mr.dln_mu(pz, p0, c)
    dln_s_dt = mr.drift_today(d0, p0, c)
    return {"g_c_eV": g_c, "c": c, "dln_s_z": dln_s, "dmu_over_mu_z": math.expm1(mb.dln_mu_exact(dln_s)),
            "drift_per_yr": mb.mu_charge() * dln_s_dt}


def main() -> int:
    if not _approved():
        print("T052 is not APPROVED by the author; refusing to compare with data.")
        return 2
    t050 = importlib.import_module("core.03_lanes.observation.t050_mu_drift")
    pred = prediction()
    meth = t050.methanol_values(t050._data_text(t050.KANEKAR_ID))
    clock = t050.clock_value(t050._data_text(t050.LANGE_ID))
    z_meth = {k: t050.pull(pred["dmu_over_mu_z"], v, s) for k, (v, s) in meth.items()}
    z_clock = t050.pull(pred["drift_per_yr"], *clock)
    out = {"test_card": "T052", "prediction": pred,
           "methanol": {k: {"value": v, "sigma": s, "pull": z_meth[k]} for k, (v, s) in meth.items()},
           "clock": {"value": clock[0], "sigma": clock[1], "pull": z_clock},
           "verdict": t050.verdict(z_meth["three_line_joint_fit"], z_clock)}
    path = ROOT / "core/07_artifacts/t052_route_b_mu.json"
    path.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(out, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
