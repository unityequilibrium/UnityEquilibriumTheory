"""T055: the measured BAM lag between gradient and heat flux against the two damping placements (SW8).

Brief: core/03_lanes/persistence/PROPOSAL_SW8_BAM_LAG_2026-12-18.md (committed before the paper was read).
Prediction: uet_damping_split_lag.lags with the registered constants (BAM_OSCILLATOR_CONSTANTS: alpha mu,
r; Held-Suarez tau_a = 40 d) and the ranges over noise on the gradient (0-1 of the heat-flux noise), decay
0.15-0.35 per day and tau_b 20-80 d, all fixed in the brief.
Comparison: the lag read by the owner from Thompson and Barnes 2014 (BAM_TB2014_LAG).

The script refuses to run unless docs/standard/tests/T055.json has status APPROVED, and it checks the data
sha256 against docs/standard/data_manifest.json.
"""

from __future__ import annotations

import csv
import hashlib
import importlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CARD = ROOT / "docs/standard/tests/T055.json"
MANIFEST = ROOT / "docs/standard/data_manifest.json"
STORE_RANGE = (3.7, 6.9)
FIELD_RANGE = (8.5, 17.7)


def _checked_rows(data_id):
    entry = next(e for e in json.loads(MANIFEST.read_text(encoding="utf-8"))["entries"] if e["data_id"] == data_id)
    path = ROOT / entry["path"]
    if hashlib.sha256(path.read_bytes()).hexdigest() != entry["sha256"]:
        raise SystemExit(f"{data_id}: sha256 mismatch")
    with path.open(encoding="utf-8", newline="") as f:
        return {r["quantity"]: r["value"] for r in csv.DictReader(f)}


def prediction():
    m = importlib.import_module("docs.core.03_lanes.persistence.uet_damping_split_lag")
    c = _checked_rows("BAM_OSCILLATOR_CONSTANTS")
    w0sq, D = float(c["tb_alpha_mu"]), 1.0 / float(c["tb_r"])
    (lf, rf), (ls, rs) = m.lags(w0sq, D, 40.0)
    return {"field_lag_day": lf, "store_lag_day": ls, "field_corr": rf, "store_corr": rs}


def verdict(lag, err):
    if err > 1.0:
        return "INCONCLUSIVE"
    if STORE_RANGE[0] <= lag <= STORE_RANGE[1]:
        return "PASS"
    if FIELD_RANGE[0] <= lag <= FIELD_RANGE[1]:
        return "FAIL"
    return "INCONCLUSIVE"


def main():
    if json.loads(CARD.read_text(encoding="utf-8")).get("status") != "APPROVED":
        raise SystemExit("T055 is not approved; refusing to run")
    d = _checked_rows("BAM_TB2014_LAG")
    lag, err = float(d["lag_gradient_to_heat_flux"]), float(d["lag_read_uncertainty"])
    out = prediction() | {"measured_lag_day": lag, "read_uncertainty_day": err, "outcome": verdict(lag, err)}
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
