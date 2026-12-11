"""Draft Test Card T053 prediction method: two clock ratios against one psi drift in route B (core matter sector).

Brief: core/PROPOSAL_T053_ROUTE_B_CLOCKS_2026-12-10.md. Route B (Theory Card 1b) moves alpha, mu = m_p/m_e and
X_q = m_q/Lambda_QCD together with fixed charges (wave AR1: q_alpha(w), q_mu = -0.696, q_Xq = 7/9). Two clock ratios
from Lange et al. 2021 then each measure the same d ln s/dt:
    E3/E2 (171Yb+):  d ln R1/dt = a1 x,  a1 = K(E3/E2) q_alpha,                      K(E3/E2) = -6.95 (Lange)
    E3/Cs:           d ln R2/dt = a2 x,  a2 = (K_E3 - 2 - K_rel(Cs)) q_alpha + q_mu - kappa(Cs) q_Xq
                     K_E3 = 2 q / omega (Flambaum-Dzuba Table I), K_rel(Cs) = 0.83, kappa(Cs) = -0.016 (Table III)
    x_i = y_i / a_i, sigma_x,i = sigma_i / |a_i|; chi2 = (x1 - x2)^2 / (sigma_x,1^2 + sigma_x,2^2), one degree of freedom
    combined x = inverse-variance mean; evaluated for w_light = 1 (primary), 11/18 and 2/9 (AR1 range)
The two measurements are treated as independent (AI assumption: E2 systematics dominate R1, Cs fountains dominate R2).
Do not run against the data before the card is APPROVED by the author (the script checks the card).
"""

from __future__ import annotations

import hashlib
import importlib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
CARD = ROOT / "docs/standard/tests/T053.json"
OUT = ROOT / "core/07_artifacts/t053_route_b_clocks.json"
CONTRACT = ROOT / "core/00_governance/calculation_contracts/t053_route_b_clocks.json"
IDS = ("LANGE2021_CLOCK_ALPHA_DRIFT", "LANGE2021_CLOCK_MU_DRIFT", "FLAMBAUM_DZUBA_2009_SENSITIVITY")
NUM = r"(-?\d+(?:\.\d+)?)\((\d+(?:\.\d+)?)\) x 10\^(-?\d+)"


def _approved() -> bool:
    if not CARD.exists():
        return False
    card = json.loads(CARD.read_text(encoding="utf-8"))
    return card.get("status") == "APPROVED" and card.get("approval", {}).get("role") == "AUTHOR"


def _text(data_id: str) -> str:
    man = json.loads((ROOT / "docs/standard/data_manifest.json").read_text(encoding="utf-8"))
    entry = next(e for e in man["entries"] if e["data_id"] == data_id)
    raw = (ROOT / entry["path"]).read_bytes()
    if hashlib.sha256(raw).hexdigest() != entry["sha256"]:
        raise SystemExit(f"{data_id}: sha256 mismatch")
    return raw.decode("utf-8")


def _value(text: str, label: str) -> tuple[float, float]:
    """Parse 'v(e) x 10^n' on the line that contains label; the error digits apply to the last digits of v."""
    line = next(ln for ln in text.splitlines() if label in ln)
    v, e, n = re.search(NUM, line).groups()
    decimals = len(v.split(".")[1]) if "." in v else 0
    scale = 10.0 ** int(n)
    err = float(e) if "." in e else float(e) * 10.0 ** (-decimals)
    return float(v) * scale, err * scale


def values() -> dict:
    la, lm, fd = (_text(i) for i in IDS)
    y1, s1 = _value(la, "(1/R_E3,E2)(dR_E3,E2/dt)")
    y2, s2 = _value(lm, "(1/R_E3,Cs)(dR_E3,Cs/dt)")
    k12 = float(re.search(r"A\(E3\) - A\(E2\) = (-?\d+\.\d+)", la).group(1))
    k_rel = float(re.search(r"K_rel = (-?\d+\.\d+)", fd).group(1))
    kappa = float(re.search(r"kappa = kappa_mu \+ kappa_hr = (-?\d+\.\d+)", fd).group(1))
    m = re.search(r"2F7/2 \(E3\): E\(exp\) = (\d+), E\(calc\) = \d+, q = (-?\d+)", fd)
    k_e3 = 2.0 * float(m.group(2)) / float(m.group(1))
    return {"y1": y1, "s1": s1, "y2": y2, "s2": s2, "K_E3_E2": k12, "K_rel_Cs": k_rel, "kappa_Cs": kappa, "K_E3": k_e3}


def compute(v: dict) -> dict:
    ar = importlib.import_module("core.03_lanes.scalar_tensor.uet_alpha_route_b")
    q_mu, q_xq = ar.mu_charge(), ar.xq_charge()
    per_w = {}
    for name, w in ar.W_LIGHT.items():
        qa = ar.alpha_charge(w)
        a1 = v["K_E3_E2"] * qa
        a2 = (v["K_E3"] - 2.0 - v["K_rel_Cs"]) * qa + q_mu - v["kappa_Cs"] * q_xq
        x1, sx1 = v["y1"] / a1, v["s1"] / abs(a1)
        x2, sx2 = v["y2"] / a2, v["s2"] / abs(a2)
        chi2 = (x1 - x2) ** 2 / (sx1 ** 2 + sx2 ** 2)
        wt1, wt2 = 1.0 / sx1 ** 2, 1.0 / sx2 ** 2
        x = (wt1 * x1 + wt2 * x2) / (wt1 + wt2)
        sx = (wt1 + wt2) ** -0.5
        per_w[name] = {"w_light": w, "q_alpha": qa, "a1_E3_E2": a1, "a2_E3_Cs": a2, "x1": x1, "sigma_x1": sx1,
                       "x2": x2, "sigma_x2": sx2, "chi2": chi2, "dlns_dt_combined": x, "sigma_combined": sx,
                       "dlns_dt_2sigma_interval": [x - 2 * sx, x + 2 * sx]}
    chis = [r["chi2"] for r in per_w.values()]
    outcome = "PASS" if max(chis) <= 4.0 else ("FAIL" if min(chis) > 9.0 else "INCONCLUSIVE")
    return {"test_card": "T053", "inputs": v, "q_mu": q_mu, "q_Xq": q_xq, "per_w_light": per_w, "outcome": outcome}


def _lineage() -> dict:
    sys.path.insert(0, str(ROOT / "docs/scripts/audit"))
    audit = importlib.import_module("audit_calculation_completeness")
    c = json.loads(CONTRACT.read_text(encoding="utf-8"))
    return {"contract_id": c["contract_id"], "contract_sha256": audit.contract_hash(c), "identities": c["identities"]}


def main() -> int:
    if not _approved():
        print("T053 is not APPROVED by the author; refusing to compare with data.")
        return 2
    out = compute(values())
    out.update(_lineage())
    OUT.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({k: v for k, v in out.items() if k != "identities"}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
