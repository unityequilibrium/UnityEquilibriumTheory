"""Draft Test Card T051 prediction method: MICROSCOPE bound on psi in route B (core matter sector).

Brief: core/PROPOSAL_T051_T052_ROUTE_B_2026-12-10.md. Route B (Theory Card 1b): psi charge per unit mass from wave NP2
(uet_material_psi_charge.element_q_dd: sigma terms, Damour-Donoghue binding, alpha threshold running).
Fixed method:
    Q per element from element_q_dd, mass-fraction weighted per alloy (T016 composition rows); Q_E = Q(TA6V)
    eta(alpha) = alpha Q_E (Q_TA6V - Q_PtRh10) Phi(r, R_E, lambda); route B gives dQ < 0, so eta <= 0 for alpha >= 0
    eta_allowed_min = eta_obs - 2 sqrt(stat^2 + syst^2)   (only the negative side constrains)
    alpha_max(lambda) = |eta_allowed_min| / (Q_E |dQ_weak| Phi), dQ_weak = dQ with the binding term scaled by
    1 - 0.10/0.35 (smallest |dQ| inside the Damour-Donoghue error: conservative); central dQ reported too
    g_c_max = 5.1198e-10 eV sqrt(alpha_max) (same normalisation as T005/T016, m_chi = m_N)
    reported at lambda = 1e5, 1e6, 7e6, 1.922e8 and 1e12 m
Do not run against the data before the card is APPROVED by the author (the script checks the card).
"""

from __future__ import annotations

import csv
import hashlib
import importlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CARD = ROOT / "docs/standard/tests/T051.json"
DATA_ID = "MICROSCOPE22_ETA_COMPOSITION"
G_C_FOR_ALPHA_1_EV = 5.119820210530964e-10
LAMBDAS_M = (1e5, 1e6, 7e6, 1.922e8, 1e12)


def _approved() -> bool:
    if not CARD.exists():
        return False
    card = json.loads(CARD.read_text(encoding="utf-8"))
    return card.get("status") == "APPROVED" and card.get("approval", {}).get("role") == "AUTHOR"


def _values() -> dict:
    man = json.loads((ROOT / "docs/standard/data_manifest.json").read_text(encoding="utf-8"))
    entry = next(e for e in man["entries"] if e["data_id"] == DATA_ID)
    raw = (ROOT / entry["path"]).read_bytes()
    if hashlib.sha256(raw).hexdigest() != entry["sha256"]:
        raise SystemExit(f"{DATA_ID}: sha256 mismatch")
    lines = [ln for ln in raw.decode("utf-8").splitlines() if ln and not ln.startswith("#")]
    return {r["quantity"]: float(r["value"]) for r in csv.DictReader(lines)}


def compute(v: dict) -> dict:
    mq = importlib.import_module("core.03_lanes.scalar_tensor.uet_material_psi_charge")
    pc = importlib.import_module("core.03_lanes.scalar_tensor.uet_portal_composition")
    t, p = mq.microscope_pair_dd(v)
    tw, pw = mq.microscope_pair_dd(v, 1.0 - mq.DD_REL_ERR)
    d_central, d_weak = t - p, tw - pw
    sigma = (v["eta_stat"] ** 2 + v["eta_syst"] ** 2) ** 0.5
    eta_min = v["eta_Ti_Pt"] - 2.0 * sigma
    eta_max = v["eta_Ti_Pt"] + 2.0 * sigma
    radius = v["earth_radius"]
    r = radius + v["orbit_altitude"]
    bounds = {}
    for lam in LAMBDAS_M:
        phi = pc.yukawa_geometry(r, radius, lam)
        a = abs(eta_min) / (t * abs(d_weak) * phi)
        a_c = abs(eta_min) / (t * abs(d_central) * phi)
        bounds[f"{lam:.3e}"] = {"alpha_max": a, "g_c_max_eV": G_C_FOR_ALPHA_1_EV * a**0.5,
                                "alpha_max_central_dQ": a_c, "m_psi_eV": 1.973269804e-7 / lam}
    sign_ok = d_central < 0 and d_weak < 0
    if eta_min > 0 and sign_ok:
        outcome = "FAIL"  # data need eta > 0, route B cannot give it
    elif all(0.0 < b["alpha_max"] < float("inf") for b in bounds.values()):
        outcome = "PASS"
    else:
        outcome = "INCONCLUSIVE"
    return {"Q_TA6V": t, "Q_PtRh10": p, "dQ_central": d_central, "dQ_weak": d_weak,
            "eta_allowed_min": eta_min, "eta_allowed_max": eta_max, "bounds": bounds, "outcome": outcome}


def main() -> int:
    if not _approved():
        print("T051 is not APPROVED by the author; refusing to compare with data.")
        return 2
    out = compute(_values())
    path = ROOT / "core/07_artifacts/t051_route_b_microscope.json"
    path.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(out, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
