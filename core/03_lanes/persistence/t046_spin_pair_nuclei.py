"""Test Card T046 (topic 0.2): are the nuclei of MS 0735.6+7421 and Zw 3146 too faint for an accretion-fed MAD jet?

Brief: topics/0.2_Black_Hole_Physics/Doc/PROPOSAL_DE1_NUCLEUS_LIGHT_2026-12-07.md. Claim C_SPIN_PAIR_NUCLEI_FAINT.
Model: wave DE1 (core/03_lanes/persistence/uet_nucleus_light.py). An accretion-fed jet of power P_cav needs at least
Mdot = P_cav / (1.4 c^2) (largest MAD efficiency, Tchekhovskoy et al. 2011); that gas shines at
L_bol = eps(mdot, delta) Mdot c^2 (Xie & Yuan 2012). MAD floor L_floor = min over delta in {1e-3, 1e-2, 0.1, 0.5}.
P_cav and hole mass from the committed JF1 output (Rafferty et al. 2006 tables).

Measured nucleus: Russell et al. 2013 Table 1, spectroscopic 2-10 keV flux F_S (the paper's preferred value; F_P if F_S
is blank), units 1e-14 erg cm^-2 s^-1; L_X = 4 pi D_L^2 F with D_L from the table redshift (H0 = 70, Omega_m = 0.3,
flat, the paper's cosmology). Upper limits in the table are 1 sigma; the card uses 3 x the limit (AI choice).

Per system:
  PASS  if  L_X(or 3 x limit) x 50 (largest bolometric correction) x 10 (variability) < L_floor;
  FAIL  if  F is a detection and L_X x 5 (smallest correction) / 10 (variability) >= L_floor;
  INCONCLUSIVE otherwise (an upper limit can never FAIL).
Card: PASS if both systems PASS; FAIL if either FAILs; INCONCLUSIVE otherwise.

Do not run against the data before the card is APPROVED by the author. The script checks that, and the sha256 of the
data file against docs/standard/data_manifest.json, before it reads any value. `--shape` prints field counts only.
"""

from __future__ import annotations

import hashlib
import json
import math
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(Path(__file__).resolve().parent))
import uet_nucleus_light as nl  # noqa: E402

CARD = ROOT / "docs/standard/tests/T046.json"
DATA_ID = "RUSSELL2013_TABLE_1"
JF1 = ROOT / "topics/0.2_Black_Hole_Physics/Result/jf1_feeding_2026-12-07.json"
TARGETS = {"MS0735.6+7421": "MS 0735.6+7421", "Zw 3146": "Zw 3146"}
ETA_MAD = 1.4
KAPPA_MIN, KAPPA_MAX, VAR, LIMIT_SIGMA = 5.0, 50.0, 10.0, 3.0
MPC = 3.0857e24
NUM = re.compile(r"([0-9]*\.?[0-9]+)")


def _approved() -> bool:
    if not CARD.exists():
        return False
    card = json.loads(CARD.read_text(encoding="utf-8"))
    return card.get("status") == "APPROVED" and card.get("approval", {}).get("role") == "AUTHOR"


def _data_path() -> Path:
    man = json.loads((ROOT / "docs/standard/data_manifest.json").read_text(encoding="utf-8"))
    entry = next(e for e in man["entries"] if e["data_id"] == DATA_ID)
    path = ROOT / entry["path"]
    if hashlib.sha256(path.read_bytes()).hexdigest() != entry["sha256"]:
        raise SystemExit("data sha256 does not match the manifest")
    return path


def _rows(text: str) -> dict[str, list[str]]:
    """Target rows split on runs of 2+ spaces; the name may follow a page-footer field on the same line."""
    out = {}
    for line in text.splitlines():
        fields = re.split(r"\s{2,}", line.strip())
        for i, f in enumerate(fields):
            if f in TARGETS:
                out[f] = fields[i:]
    return out


def _flux(tok: str) -> tuple[float, bool]:
    """(value, is_upper_limit) from a field like '< 1.2' or '3.4 ± 0.5'."""
    tok = tok.strip()
    return float(NUM.search(tok).group(1)), tok.startswith("<")


def luminosity_distance_cm(z: float, h0: float = 70.0, om: float = 0.3) -> float:
    """Flat LCDM, Simpson's rule on 2000 intervals."""
    n = 2000
    f = lambda x: 1.0 / math.sqrt(om * (1 + x) ** 3 + 1 - om)  # noqa: E731
    h = z / n
    s = f(0) + f(z) + sum((4 if k % 2 else 2) * f(k * h) for k in range(1, n))
    return (1 + z) * 2.998e5 / h0 * s * h / 3 * MPC


def mad_floor(p_cav: float, m_sun: float) -> float:
    return min(nl.jet_scenario_luminosity(p_cav, ETA_MAD, m_sun, d) for d in nl.XY12)


def verdict(l_x: float, upper: bool, l_floor: float) -> str:
    l_test = LIMIT_SIGMA * l_x if upper else l_x
    if l_test * KAPPA_MAX * VAR < l_floor:
        return "PASS"
    if not upper and l_x * KAPPA_MIN / VAR >= l_floor:
        return "FAIL"
    return "INCONCLUSIVE"


def run() -> dict:
    if not _approved():
        raise SystemExit("T046 is not APPROVED by the author; refusing to read the data")
    rows = _rows(_data_path().read_text(encoding="utf-8"))
    jf1 = {s["name"]: s for s in json.loads(JF1.read_text(encoding="utf-8"))["systems"]}
    res = {"systems": []}
    for key, name in TARGETS.items():
        f = rows[key]
        z = float(f[1])
        # fields: name, z, obs ID, aimpoint, exposure, nH, nH_z, Gamma, F_P, F_S, references
        fp, fs = f[8], (f[9] if len(f) == 11 else "")
        tok = fs if NUM.search(fs) else fp
        flux, upper = _flux(tok)
        l_x = 4 * math.pi * luminosity_distance_cm(z) ** 2 * flux * 1e-14
        l_floor = mad_floor(jf1[name]["P_cav"], jf1[name]["M_sun"])
        res["systems"].append({"name": name, "z": z, "flux_1e-14": flux, "upper_limit": "yes" if upper else "no",
                               "L_X": l_x, "L_floor_bol": l_floor, "margin_dex":
                               math.log10(l_floor / ((LIMIT_SIGMA if upper else 1) * l_x * KAPPA_MAX * VAR)),
                               "verdict": verdict(l_x, upper, l_floor)})
    v = [s["verdict"] for s in res["systems"]]
    res["outcome"] = "PASS" if all(x == "PASS" for x in v) else ("FAIL" if "FAIL" in v else "INCONCLUSIVE")
    return res


def shape() -> dict:
    """Field counts only, no values: allowed before approval (data-shape check)."""
    rows = _rows(_data_path().read_text(encoding="utf-8"))
    return {k: {"found": k in rows, "n_fields": len(rows.get(k, []))} for k in TARGETS}


if __name__ == "__main__":
    print(json.dumps(shape() if "--shape" in sys.argv else run(), indent=1))
