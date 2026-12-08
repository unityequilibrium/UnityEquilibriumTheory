"""Test Card T047 (topic 0.2): per cool-core cluster, does star formation stay below the hot-gas lifting rate?

Brief: topics/0.2_Black_Hole_Physics/Doc/PROPOSAL_SF1_STAR_CEILING_PER_SYSTEM_2026-12-08.md.
Claim C_STAR_SHARE_BELOW_LIFTED_SHARE. Model: wave SF1 (core/03_lanes/persistence/uet_star_split.py). In the loop
stars form only from lifted gas that condenses, and the hole takes f of the cooling rate, so per cluster
    SFR_i < Mdot_out,i - f Mdot_cool,i,      f = 2.648e-3 (CF1 median, Rafferty et al. 2006).

Data:
  Mdot_out,i : Kirkpatrick & McNamara 2015 Table 2, "Mdot_outflow" (value +- error, Msun/yr). The source computes it
               as uplifted gas mass over the travel time at the bubble buoyancy speed, capped at the sound speed.
  SFR_i, Mdot_cool,i : McDonald et al. 2018 Tables 1-5, log10 values +- error (Msun/yr); each card cluster is in
               exactly one of their tables (checked by name only before the card).
Sample (fixed in the brief before values were read): the 13 Kirkpatrick Table 2 systems in McDonald with
Mdot_cool > 30 Msun/yr: 2A 0335, A133, A1795, A1835, A2029, A2052, A2199, A2597, A478, Hydra A, MS 0735, Perseus,
Sersic 159.

Per cluster: d_i = log10(SFR_i) - log10(Mdot_out,i - f Mdot_cool,i);
sigma_i = sqrt(sigma_logSFR^2 + sigma_logout^2), sigma_logout = err / (value ln 10) (symmetric in the table).
If Mdot_out,i - f Mdot_cool,i <= 0, d_i = +inf (over). N_over = number with d_i > 2 sigma_i.
Card: PASS if N_over = 0; FAIL if N_over >= 2; INCONCLUSIVE if N_over = 1 or fewer than 6 clusters parse.
Reported, not judged: largest d_i; number with eps_i = Mdot_out,i / Mdot_cool,i > 0.625 (eta_lift > 1 in CV1).

Do not run against the data before the card is APPROVED by the author. The script checks that, and the sha256 of
both data files against docs/standard/data_manifest.json, before it reads any value. `--shape` prints, per card
cluster, only whether each needed field parses (no values).
"""

from __future__ import annotations

import hashlib
import json
import math
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CARD = ROOT / "docs/standard/tests/T047.json"
OUT = ROOT / "topics/0.2_Black_Hole_Physics/Result/t047_star_share_ceiling.json"
KIRK_ID = "KIRKPATRICK2015_OUTFLOW_TABLES"
MCD_ID = "MCDONALD2018_SFR_COOLING_TABLES"
F_HOLE = 2.648e-3
COOL_CUT = 30.0
EPS_CV1_MAX = 0.625
CARD_CLUSTERS = ["2A0335", "A133", "A1795", "A1835", "A2029", "A2052", "A2199", "A2597", "A478", "HYDRAA",
                 "MS0735", "PERSEUS", "SERSIC159"]
BS = chr(92)
ENV = re.compile(re.escape(BS) + r"begin\{(table\*?|deluxetable\*?)\}(.*?)" + re.escape(BS) + r"end\{\1\}", re.S)
NUM = r"([0-9]*\.?[0-9]+)"


def _approved() -> bool:
    if not CARD.exists():
        return False
    card = json.loads(CARD.read_text(encoding="utf-8"))
    return card.get("status") == "APPROVED" and card.get("approval", {}).get("role") == "AUTHOR"


def _data_text(data_id: str) -> str:
    man = json.loads((ROOT / "docs/standard/data_manifest.json").read_text(encoding="utf-8"))
    entry = next(e for e in man["entries"] if e["data_id"] == data_id)
    path = ROOT / entry["path"]
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != entry["sha256"]:
        raise SystemExit(f"{data_id}: data sha256 does not match the manifest")
    return raw.decode("utf-8", errors="replace")


def norm(name: str) -> str:
    """Cluster name key: 'ABELL 0133' -> 'A133', 'Sersic 159-03' -> 'SERSIC159', '2A 0335' -> '2A0335'."""
    n = re.sub(r"[\$\{\}~]", "", name).upper().replace(BS + "RM", "")
    n = re.sub(r"\s+", "", n).replace("ABELL", "A").replace("_", "")
    n = re.sub(r"^A0+", "A", n)
    return re.sub(r"^SERSIC159.*", "SERSIC159", n)


def _rows(text: str, which: list[int]) -> list[list[str]]:
    blocks = [m.group(2) for m in ENV.finditer(text)]
    out = []
    for i in which:
        b = blocks[i]
        b = b.split("startdata", 1)[1] if "startdata" in b else b.split(BS + "hline", 2)[-1]
        for r in b.split(BS + BS):
            r = "\n".join(ln for ln in r.strip().splitlines() if not ln.strip().startswith("%")).strip()
            if "&" in r:
                out.append([c.strip() for c in r.split("&")])
    return out


def parse_pm(cell: str) -> tuple[float, float] | None:
    """'$45\\pm12$' -> (45, 12)."""
    m = re.search(NUM + r"\s*" + re.escape(BS) + r"pm\s*" + NUM, cell)
    return (float(m.group(1)), float(m.group(2))) if m else None


def parse_log(cell: str) -> tuple[float, float] | None:
    """'$+$1.23 $\\pm$ 0.10' -> (1.23, 0.10); None for an upper limit or a blank."""
    c = cell.replace("$", "").replace("{", "").replace("}", "")
    if "<" in c:
        return None
    m = re.match(r"\s*([+-]?)\s*" + NUM + r"\s*" + re.escape(BS) + r"pm\s*" + NUM, c)
    return (float(m.group(1) + m.group(2)), float(m.group(3))) if m else None


def tables(kirk_text: str, mcd_text: str) -> tuple[dict, dict]:
    kirk = {}
    for cells in _rows(kirk_text, [1]):
        name = cells[0].replace(BS + "hline", "").strip()
        if name and name.lower() != "system" and len(cells) > 3:
            kirk[norm(name)] = parse_pm(cells[3])
    mcd = {}
    for cells in _rows(mcd_text, [0, 1, 2, 3, 4]):
        name = cells[0].replace(BS + "hline", "").strip()
        if name and "colhead" not in name and len(cells) > 2:
            mcd.setdefault(norm(name), (parse_log(cells[1]), parse_log(cells[2])))
    return kirk, mcd


def per_cluster(out_pm: tuple[float, float], logcool: tuple[float, float], logsfr: tuple[float, float]) -> dict:
    """d_i and sigma_i for one cluster (the card's formula)."""
    mout, mout_err = out_pm
    cool = 10.0 ** logcool[0]
    room = mout - F_HOLE * cool
    s_out = mout_err / (mout * math.log(10.0))
    sigma = math.hypot(logsfr[1], s_out)
    d = math.inf if room <= 0 else logsfr[0] - math.log10(room)
    return {"d": d, "sigma": sigma, "over": d > 2.0 * sigma, "eps": mout / cool}


def verdict(n_parsed: int, n_over: int) -> str:
    if n_parsed < 6 or n_over == 1:
        return "INCONCLUSIVE"
    return "PASS" if n_over == 0 else "FAIL"


def main() -> None:
    kirk_text, mcd_text = _data_text(KIRK_ID), _data_text(MCD_ID)
    kirk, mcd = tables(kirk_text, mcd_text)
    if "--shape" in sys.argv:
        for n in CARD_CLUSTERS:
            k, m = kirk.get(n), mcd.get(n)
            print(n, "outflow:", k is not None, "cool:", bool(m and m[0]), "sfr:", bool(m and m[1]))
        return
    if not _approved():
        raise SystemExit("T047 is not APPROVED by the author; refusing to read data values")
    rows, skipped = {}, []
    for n in CARD_CLUSTERS:
        k, m = kirk.get(n), mcd.get(n)
        if k is None or m is None or m[0] is None or m[1] is None or 10.0 ** m[0][0] <= COOL_CUT:
            skipped.append(n)
            continue
        rows[n] = per_cluster(k, m[0], m[1])
    n_over = sum(r["over"] for r in rows.values())
    fin = lambda x: x if math.isfinite(x) else "inf"  # noqa: E731
    out = {
        "test_id": "T047",
        "outcome": verdict(len(rows), n_over),
        "n_parsed": len(rows),
        "n_over": n_over,
        "skipped": skipped,
        "largest_d": fin(max(r["d"] for r in rows.values())) if rows else None,
        "n_eps_above_cv1": sum(r["eps"] > EPS_CV1_MAX for r in rows.values()),
        "f_hole": F_HOLE,
        "clusters": {n: {**r, "d": fin(r["d"])} for n, r in rows.items()},
    }
    OUT.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({k: v for k, v in out.items() if k != "clusters"}, indent=2))


if __name__ == "__main__":
    main()
