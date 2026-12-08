"""Test Card T045 (topic 0.2): can rising bubbles alone balance cooling inside r_cool in the Rafferty et al. 2006 sample?

Brief: topics/0.2_Black_Hole_Physics/Doc/PROPOSAL_EH1_CAVITY_BALANCE_2026-12-07.md. Claim C_BUBBLE_ONLY_BALANCE.
Model: wave EH1 (core/03_lanes/persistence/uet_bubble_heating.py, field model: effervescent heating). A bubble of
relativistic gas rising adiabatically gives the gas the fraction 1 - (p_end/p_start)^(1/4) of its enthalpy.

Per cavity i (Table A1): V_i = (4 pi / 3) a_i b_i^2 (prolate, the Birzan et al. 2004 convention, AI reading),
p_i = pV_i / V_i. Gas pressure at r_cool from the paper's definition t_cool(r_cool) = 7.7 Gyr:
    t_cool = (3/2) n k T / (n_e n_H Lambda),  n = 1.92 n_e,  n_H = n_e / 1.2   =>   n_e = 3.456 kT / (Lambda t_cool),
    p_cool = 1.92 n_e kT,  Lambda = c_L * 1.42e-27 * 1.2 * 1.33 * sqrt(T / K) erg cm^3 s^-1
(free-free, Rybicki & Lightman eq. 5.15b, Gaunt 1.2, H + He with sum n_i Z^2 = 1.33 n_H; c_L = 2 stands in for line
cooling). T(r_cool) = c_T * central kT (Table A2). f_i = 1 - min(1, p_cool / p_i)^(1/4); per system
f = sum(pV_i f_i) / sum(pV_i). Statistic per system: x = log10(P_cav,tot / L_cool) + log10(f) (measured power over the
power bubble-only balance needs). Systems: numeric P_cav,tot, L_cool (no upper limits), r_cool, central kT, and at
least one cavity with a, b, pV. Four variants: c_T in {1, 2} x c_L in {1, 2}.

PASS if the median x >= -0.30 in all four variants. FAIL if the bootstrap 95% upper bound of the median x is below
-0.48 in all four variants. INCONCLUSIVE otherwise. Reported, not deciding: the rival's median log10(P_cav/L_cool),
the median f, the number of systems, and how many have f = 0.

Do not run against the data before the card is APPROVED by the author. The script checks that, and the sha256 of the
data file against docs/standard/data_manifest.json, before it reads any value. `--shape` prints row counts only.
"""

from __future__ import annotations

import hashlib
import json
import math
import re
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
CARD = ROOT / "docs/standard/tests/T045.json"
DATA_ID = "RAFFERTY2006_CAVITY_TABLES"
PASS_MIN, FAIL_MAX = -0.30, -0.48
KPC = 3.0857e21
KEV = 1.602177e-9
K_PER_KEV = 1.160452e7
T_COOL = 7.7e9 * 3.156e7
N_BOOT, SEED = 10000, 45
VARIANTS = [(1.0, 1.0), (2.0, 1.0), (1.0, 2.0), (2.0, 2.0)]
NUM = re.compile(r"^([0-9]*\.?[0-9]+)")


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


def _value(tok: str):
    tok = tok.strip().rstrip("*")
    if not tok or tok.startswith("<") or tok.startswith(">"):
        return None
    m = NUM.match(tok)
    return float(m.group(1)) if m else None


def _blocks(text: str) -> dict[str, list[list[str]]]:
    out: dict[str, list[list[str]]] = {}
    cur = None
    for line in text.splitlines():
        if line.startswith("## TABLE"):
            cur = line[3:].strip()
            out[cur] = []
            continue
        if cur and line.strip():
            out[cur].append(re.split(r"\s{2,}", line.strip()))
    return out


def _is_name(tok: str) -> bool:
    return bool(re.match(r"^[A-Za-z0-9]", tok)) and _value(tok) is None or bool(re.match(r"^[0-9][A-Z]", tok))


def parse(text: str):
    b = _blocks(text)
    t2 = {}
    for row in b["TABLE 2"]:
        if len(row) == 7 and _is_name(row[0]):
            t2[row[0]] = {"pcav": _value(row[2]), "lcool": _value(row[5]), "rcool": _value(row[6])}
    a2 = {}
    for row in b["TABLE A2"]:
        if len(row) == 5 and _is_name(row[0]):
            a2[row[0]] = {"kT": _value(row[1])}
    cav: dict[str, list[dict]] = {}
    name = None
    for row in b["TABLE A1"]:
        if len(row) == 9 and _is_name(row[0]):
            name, vals = row[0], row[1:]
        elif len(row) == 8 and _value(row[0]) is not None:
            vals = row
        else:
            continue
        if name is None:
            continue
        cav.setdefault(name.rstrip("e").strip() if name.endswith("Ae") else name, []).append(
            {"a": _value(vals[1]), "b": _value(vals[2]), "R": _value(vals[3]), "pV": _value(vals[4])})
    return t2, cav, a2


def cooling_pressure(kT_keV: float, c_lambda: float) -> float:
    lam = c_lambda * 1.42e-27 * 1.2 * 1.33 * math.sqrt(kT_keV * K_PER_KEV)
    n_e = 3.456 * kT_keV * KEV / (lam * T_COOL)
    return 1.92 * n_e * kT_keV * KEV


def systems(t2, cav, a2):
    out = []
    for name, row in t2.items():
        cs = [c for c in cav.get(name, []) if None not in (c["a"], c["b"], c["pV"])]
        if None in (row["pcav"], row["lcool"], row["rcool"]) or not cs or a2.get(name, {}).get("kT") is None:
            continue
        out.append({"name": name, "ratio": row["pcav"] / row["lcool"], "kT": a2[name]["kT"], "cav": cs})
    return out


def release_fraction(sys_row: dict, c_t: float, c_l: float) -> float:
    p_cool = cooling_pressure(c_t * sys_row["kT"], c_l)
    num = den = 0.0
    for c in sys_row["cav"]:
        vol = 4.0 / 3.0 * math.pi * c["a"] * c["b"] ** 2 * KPC**3
        p_i = c["pV"] * 1e58 / vol
        num += c["pV"] * (1.0 - min(1.0, p_cool / p_i) ** 0.25)
        den += c["pV"]
    return num / den


def run() -> dict:
    if not _approved():
        raise SystemExit("T045 is not APPROVED by the author; refusing to read the data")
    rows = systems(*parse(_data_path().read_text(encoding="latin-1")))
    rng = np.random.default_rng(SEED)
    rival = np.log10([r["ratio"] for r in rows])
    res = {"n_systems": len(rows), "rival_median_log_ratio": float(np.median(rival)), "variants": []}
    verdicts = []
    for c_t, c_l in VARIANTS:
        f = np.array([release_fraction(r, c_t, c_l) for r in rows])
        x = np.where(f > 0, rival + np.log10(np.where(f > 0, f, 1.0)), -np.inf)
        med = float(np.median(x))
        boot = np.median(rng.choice(x, size=(N_BOOT, len(x)), replace=True), axis=1)
        hi = float(np.percentile(boot, 97.5))
        v = "PASS" if med >= PASS_MIN else ("FAIL" if hi < FAIL_MAX else "INCONCLUSIVE")
        verdicts.append(v)
        res["variants"].append({"c_T": c_t, "c_Lambda": c_l, "median_x": med, "boot95_low": float(np.percentile(boot, 2.5)),
                                "boot95_high": hi, "median_f": float(np.median(f)), "n_f_zero": int(np.sum(f == 0)),
                                "verdict": v})
    res["outcome"] = verdicts[0] if len(set(verdicts)) == 1 and verdicts[0] != "INCONCLUSIVE" else "INCONCLUSIVE"
    return res


def shape() -> dict:
    """Row counts only, no values: allowed before approval (data-shape check)."""
    t2, cav, a2 = parse(_data_path().read_text(encoding="latin-1"))
    rows = systems(t2, cav, a2)
    return {"table2_systems": len(t2), "a1_systems_with_cavities": len(cav),
            "a1_cavity_rows": sum(len(v) for v in cav.values()), "a2_systems": len(a2),
            "usable_systems": len(rows), "usable_cavities": sum(len(r["cav"]) for r in rows),
            "t2_names_missing_in_a1": sorted(set(t2) - set(cav)), "t2_names_missing_in_a2": sorted(set(t2) - set(a2)),
            "a1_names_not_in_t2": sorted(set(cav) - set(t2))}


if __name__ == "__main__":
    print(json.dumps(shape() if "--shape" in sys.argv else run(), indent=1))
