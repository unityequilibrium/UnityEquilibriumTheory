"""Test Card T050: does m_p/m_e stay put when one psi is both dark energy and the nucleon portal? (topic 0.26)

Brief: topics/0.26_Cosmic_Dynamic_Frame/Doc/PROPOSAL_T050_MU_DRIFT_2026-12-09.md.
Prediction (wave MR1, uet_mass_ratio_drift.report()): T040's best-point psi history with g_c at the T016 bound,
Delta mu/mu = exp(Delta ln mu) - 1 at the absorber redshift z = 0.88582 (convention (mu_z - mu_0)/mu_0), and
(1/mu) dmu/dt today in 1/yr.

Data (hand-copied result excerpts, sha256 in docs/standard/data_manifest.json):
- KANEKAR2015_METHANOL_MU: primary = joint fit of the three high-frequency lines, (-3.5 +- 2.0) x 1e-7 (the authors'
  "most reliable"); reported only: 60/48 GHz cross-correlation and the 12.179 GHz result.
- LANGE2021_CLOCK_MU_DRIFT: -8(36) x 1e-18 per yr.

Do not run against the data before the card is APPROVED by the author. The script checks that, and the sha256 of
each data file against the manifest.
"""

from __future__ import annotations

import hashlib
import importlib
import json
import math
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CARD = ROOT / "docs/standard/tests/T050.json"
OUT = ROOT / "topics/0.26_Cosmic_Dynamic_Frame/Result/t050_mu_drift.json"
KANEKAR_ID = "KANEKAR2015_METHANOL_MU"
LANGE_ID = "LANGE2021_CLOCK_MU_DRIFT"
Z_ABSORBER = 0.88582
PM = re.compile(r"\(([-+]?[0-9.]+)\s*\+-\s*([0-9.]+)\)\s*x\s*10\^(-?[0-9]+)")
PAREN = re.compile(r"=\s*([-+]?[0-9.]+)\(([0-9.]+)\)\s*x\s*10\^(-?[0-9]+)")


def _approved() -> bool:
    if not CARD.exists():
        return False
    card = json.loads(CARD.read_text(encoding="utf-8"))
    return card.get("status") == "APPROVED" and card.get("approval", {}).get("role") == "AUTHOR"


def _data_text(data_id: str) -> str:
    man = json.loads((ROOT / "docs/standard/data_manifest.json").read_text(encoding="utf-8"))
    entry = next(e for e in man["entries"] if e["data_id"] == data_id)
    raw = (ROOT / entry["path"]).read_bytes()
    if hashlib.sha256(raw).hexdigest() != entry["sha256"]:
        raise SystemExit(f"{data_id}: data sha256 does not match the manifest")
    return raw.decode("utf-8")


def _section_value(text: str, header: str, pattern=PM) -> tuple[float, float]:
    block = text.split(header, 1)[1].split("\n\n", 1)[0]
    m = pattern.search(block)
    if m is None:
        raise SystemExit(f"no value found under {header!r}")
    scale = 10.0 ** int(m.group(3))
    return float(m.group(1)) * scale, float(m.group(2)) * scale


def methanol_values(text: str) -> dict:
    return {
        "three_line_joint_fit": _section_value(text, "[Section 3, joint Gaussian fit"),
        "cross_correlation_60_48": _section_value(text, "[Section 3, cross-correlation, 60.531"),
        "with_12GHz_line": _section_value(text, "[Section 3, cross-correlation including the 12.179"),
    }


def clock_value(text: str) -> tuple[float, float]:
    return _section_value(text, "[Abstract and Table II", PAREN)


def prediction() -> dict:
    mr = importlib.import_module("core.03_lanes.observation.uet_mass_ratio_drift")
    cf, frw = mr.cf, mr.frw
    bg, _ = frw.calibrated(cf.BEST[1], cf.BEST[2], cf.BEST[0], omega_m0=cf.OM, steps=1200)
    pz, p0, d0 = mr.history_point(bg, cf.BEST[0], z=Z_ABSORBER)
    return {"c": mr.pc.c_portal(), "dmu_over_mu_z": math.expm1(mr.dln_mu(pz, p0)),
            "drift_per_yr": mr.drift_today(d0, p0)}


def pull(pred: float, value: float, sigma: float) -> float:
    return (pred - value) / sigma


def verdict(z_methanol: float, z_clock: float) -> str:
    if abs(z_methanol) > 3.0 or abs(z_clock) > 3.0:
        return "FAIL"
    if abs(z_methanol) <= 2.0 and abs(z_clock) <= 2.0:
        return "PASS"
    return "INCONCLUSIVE"


def main() -> int:
    if not _approved():
        print("T050 is not APPROVED by the author; refusing to compare with data.")
        return 2
    pred = prediction()
    meth = methanol_values(_data_text(KANEKAR_ID))
    clock = clock_value(_data_text(LANGE_ID))
    z_meth = {k: pull(pred["dmu_over_mu_z"], v, s) for k, (v, s) in meth.items()}
    z_clock = pull(pred["drift_per_yr"], *clock)
    out = {"test_card": "T050", "prediction": pred,
           "methanol": {k: {"value": v, "sigma": s, "pull": z_meth[k]} for k, (v, s) in meth.items()},
           "clock": {"value": clock[0], "sigma": clock[1], "pull": z_clock},
           "verdict": verdict(z_meth["three_line_joint_fit"], z_clock)}
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(out, indent=2))
    return 0


if __name__ == "__main__":  # pragma: no cover
    sys.path.insert(0, str(ROOT))
    raise SystemExit(main())
