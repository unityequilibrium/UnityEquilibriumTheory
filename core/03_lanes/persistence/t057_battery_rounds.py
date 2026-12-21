"""T057: does one storage test and one slow pace give the life of a battery at the other paces? (C_STORE_ROUNDS_BATTERY)

Brief: core/03_lanes/persistence/PROPOSAL_T057_BATTERY_ROUNDS_2026-12-21.md (criteria, forecast, meaning of each outcome).

Method (all AI choices, fixed before any file is downloaded):
- Data: Naumann et al. 2018/2020, one LiFePO4 cell type at 40 C, mean charge 50 %. Storage: DischargeCapacity.xlsx, the 40 C / 50 %
  point. Use: xCyC_80DOD_40C capacity file, every charge/discharge pace in it (80 % depth). Capacity loss in percent of the first value of
  each cell, mean over the cells of a point.
- Pace u = 24/(1/C_charge + 1/C_discharge) full rounds per day (no pauses). Time = the file's own time if it has one, else rounds / u.
- Level X: the highest multiple of 0.5 % reached by storage and by every pace. T(point) = first time the mean loss reaches X, linear
  between check-ups in the square root of time.
- Law (C_STORE_ROUNDS): 1/T = h0 + a u. h0 from storage, a from the slowest pace. Nothing is fitted to the other paces.
- q = T measured / T of the law for every other pace.
- PASS if all q lie within a factor 1.2; FAIL if any lies outside a factor 1.35; otherwise INCONCLUSIVE, also with fewer than two other
  paces, X below 3 %, or a slowest pace that does not live shorter than storage.
- Reported, not judged: the field's own fit (square roots of time and rounds added as losses, wear depending on the C-rate, published
  constants, fitted by its authors to these same data), 'only rounds count' and 'only the clock counts'.

The script refuses to run unless docs/standard/tests/T057.json is APPROVED, and checks each file's sha256 against the values the
repository published, fixed in the registered request record before the download.
"""

from __future__ import annotations

import hashlib
import json
from math import exp, sqrt
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
CARD = ROOT / "docs/standard/tests/T057.json"
MANIFEST = ROOT / "docs/standard/data_manifest.json"
DATA_ID = "NAUMANN_LFP_REQUEST"
PASS_FACTOR, FAIL_FACTOR = 1.2, 1.35
STEP, MIN_LEVEL = 0.5, 3.0
CELSIUS, DEPTH, MEAN_CHARGE = 40.0, 0.8, 0.5


def pace(c_charge, c_discharge):
    """Full rounds of the cell's own capacity per day."""
    return 24.0 / (1.0 / c_charge + 1.0 / c_discharge)


def time_to(level, t, loss):
    """First time the loss reaches the level, linear in sqrt(t) between check-ups; None if it never does."""
    t, loss = np.asarray(t, float), np.asarray(loss, float)
    k = np.flatnonzero(loss >= level)
    if len(k) == 0:
        return None
    k = int(k[0])
    if k == 0:
        return float(t[0])
    s = np.sqrt(t)
    return float((s[k - 1] + (level - loss[k - 1]) * (s[k] - s[k - 1]) / (loss[k] - loss[k - 1])) ** 2)


def common_level(series):
    """Highest multiple of STEP reached by every series [(t, loss), ...]."""
    return STEP * np.floor(min(np.max(loss) for _, loss in series) / STEP + 1e-9)


def field_rate(c_charge=None, c_discharge=None):
    """Loss in percent per square root of a day after the published fit of Naumann et al. (constants as in the group's own code,
    github.com/tum-ees/simses, sony_lfp_calendar.py and sony_lfp_cyclic.py); storage if no pace is given."""
    k = 1.2571e-05 * exp(-17126.0 / 8.3144598 * (1 / (CELSIUS + 273.15) - 1 / 298.15))
    clock = 100 * k * (2.8575 * (MEAN_CHARGE - 0.5) ** 3 + 0.60225) * sqrt(86400.0)
    if c_charge is None:
        return clock
    wear = (0.0630 * (c_charge + c_discharge) / 2 + 0.0971) * (4.0253 * (DEPTH - 0.6) ** 3 + 1.0923)
    return clock + wear * sqrt(pace(c_charge, c_discharge))


def judge(storage, points):
    """storage = (days, loss %); points = {(C_charge, C_discharge): (days, loss %)}. Returns the full record of the comparison."""
    level = common_level([storage, *points.values()])
    out = {"level_percent": float(level), "points": {}, "verdict": "INCONCLUSIVE"}
    if level < MIN_LEVEL:
        return out | {"why": "common level below 3 %"}
    t0 = time_to(level, *storage)
    order = sorted(points, key=lambda c: (pace(*c), c))
    T = {c: time_to(level, *points[c]) for c in order}
    slow = order[0]
    h0, u0 = 1 / t0, pace(*slow)
    a = (1 / T[slow] - h0) / u0
    out |= {"storage_days": t0, "calibration_pace": slow, "h0_per_day": h0, "wear_per_round": a}
    if a <= 0:
        return out | {"why": "the slowest pace does not live shorter than storage"}
    q = []
    for c in order:
        u = pace(*c)
        law = 1 / (h0 + a * u)
        row = {"rounds_per_day": u, "days": T[c], "days_law": law, "q": T[c] / law, "days_field_fit": (level / field_rate(*c)) ** 2,
               "days_only_rounds": T[slow] * u0 / u, "days_only_clock": t0, "judged": c != slow}
        out["points"][c] = row
        if row["judged"]:
            q.append(row["q"])
    out["wear_share_slowest"] = a * u0 / (h0 + a * u0)
    if len(q) < 2:
        return out | {"why": "fewer than two other paces"}
    off = np.abs(np.log(q))
    out["verdict"] = "PASS" if off.max() <= np.log(PASS_FACTOR) else "FAIL" if off.max() > np.log(FAIL_FACTOR) else "INCONCLUSIVE"
    return out


def _files():
    entry = next(e for e in json.loads(MANIFEST.read_text(encoding="utf-8"))["entries"] if e["data_id"] == DATA_ID)
    record = ROOT / entry["path"]
    if hashlib.sha256(record.read_bytes()).hexdigest() != entry["sha256"]:
        raise SystemExit(f"{DATA_ID}: sha256 mismatch")
    out = {}
    for f in json.loads(record.read_text(encoding="utf-8"))["files"]:
        p = ROOT / f["path"]
        if not p.exists():
            raise SystemExit(f"{f['path']}: not downloaded")
        if hashlib.sha256(p.read_bytes()).hexdigest() != f["sha256"]:
            raise SystemExit(f"{f['path']}: sha256 differs from the published one")
        out[f["role"]] = p
    return out


def load(files):
    """(storage, points) from the two files. Completed after the download from names, headings and shapes only, values masked, in a
    commit of its own before the run (brief, item B4)."""
    raise SystemExit("file layout not read yet; see the brief, item B4")


def main():
    if json.loads(CARD.read_text(encoding="utf-8")).get("status") != "APPROVED":
        raise SystemExit("T057 is not approved; refusing to run")
    r = judge(*load(_files()))
    r["points"] = {f"{c[0]}C/{c[1]}C": v for c, v in r["points"].items()}
    print(json.dumps(r, indent=1, default=str))


if __name__ == "__main__":
    main()
