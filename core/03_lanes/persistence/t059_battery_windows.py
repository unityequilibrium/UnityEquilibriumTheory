"""T059: does the wear of a battery at other depths of use follow from where it is used and one memory of depth? (C_WEAR_DEPTH_POWER_LFP)

Brief: core/03_lanes/persistence/PROPOSAL_T059_BATTERY_WINDOWS_2026-12-22.md (criteria, forecast, meaning of each outcome).

Law (C_WEAR_PLACE_OR_DEPTH with the clock of C_STORE_ROUNDS): 1/T = h0(window) + a(window) u, a = <w> d^s; w(x) the dearness of a place in
the store, d the depth, s what the parts remember of the whole swing. s = 0: only the place counts.

Method (all AI choices, fixed before any capacity value of the depth and window files is looked at):
- Data: Naumann et al. 2018/2020, one LiFePO4 cell type, 40 C, 1C/1C. Storage at nine charges. Use: 20 % windows at mean charge 25, 50 and
  75 %; windows centred on 50 % with depth 80, 40, 10 and 5 %. The 100 % points are not used: they touch both voltage limits.
- Time = rounds / 12 per day (1C/1C, no pauses, as in T057). Loss in percent of the first check-up; published mean over the cells.
- Clock of a window: storage rates 1/T(X), linear between the nine charges, averaged over the window. A storage point that never lost X runs
  on as the square root of time.
- Set from data, not judged: w at 25, 50, 75 % (linear between, flat outside) from the three 20 % windows, s from the 80 % window.
- Judged: the 40, 10 and 5 % windows. Nothing is fitted to them. q = measured time to X / time of the law, geometric mean over levels X in
  steps of 0.5 % from half the highest common level (use, and storage at 50 %) to that level.
- Repeat draws: the loss of every used point is multiplied by exp(g), g normal with the spread of the mean of three cells, from the published
  smallest and largest cell (range / 1.693 / sqrt 3); 2000 draws, fixed seed.
- PASS if the three q lie within a factor 1.2 and this holds in at least 80 % of the draws. FAIL if one lies outside 1.35 and some q lies
  outside 1.2 in at least 80 % of the draws. Otherwise INCONCLUSIVE, also with a common level below 4 % or a wear that is not positive.
- Reported, not judged: s and w; the same with s = 0 (place only) and with one wear per round for all; the authors' published fit.

The script refuses to run unless docs/standard/tests/T059.json is APPROVED.
"""

from __future__ import annotations

import hashlib
import json
import re
import sys
from math import exp, log, sqrt
from pathlib import Path

import numpy as np
from scipy.io import loadmat

sys.path.insert(0, str(Path(__file__).resolve().parent))
from t057_battery_rounds import _sheet, common_level, time_to  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
CARD = ROOT / "docs/standard/tests/T059.json"
MANIFEST = ROOT / "docs/standard/data_manifest.json"
DATA_ID = "NAUMANN_LFP_WINDOWS"
PASS_FACTOR, FAIL_FACTOR = 1.2, 1.35
STEP, MIN_LEVEL = 0.5, 4.0
DRAWS, FIRM, SEED = 2000, 0.8, 59
ROUNDS_PER_DAY = 12.0
STORED = tuple(12.5 * i for i in range(9))
TILES = ((25, 20), (50, 20), (75, 20))
WIDE = (50, 80)
JUDGED = ((50, 40), (50, 10), (50, 5))
POINTS = (*TILES, WIDE, *JUDGED)


def share_near(nodes, mean, depth, n=4000):
    """Weights of the values at the nodes in the average over a window (linear between nodes, flat outside)."""
    x = mean - depth / 2 + depth * (np.arange(n) + 0.5) / n
    return np.array([np.mean(np.interp(x, nodes, row)) for row in np.eye(len(nodes))])


CLOCK = {p: share_near(STORED, *p) for p in POINTS}
PLACE = {p: share_near([m for m, _ in TILES], *p) for p in POINTS}
FROM_TILES = np.linalg.inv(np.array([PLACE[p] for p in TILES]))


def stored_rate(level, t, loss):
    """1/T of a stored cell; one that never lost that much runs on as the square root of time from its last check-up."""
    T = time_to(level, t, loss)
    return 1 / T if T is not None else (loss[-1] / level) ** 2 / t[-1] if loss[-1] > 0 else 0.0


def levels(storage50, points):
    """Loss levels used, and the highest one."""
    top = common_level([storage50, *points.values()])
    return np.arange(np.ceil(top / 2 / STEP), round(top / STEP) + 1) * STEP, float(top)


def compare(storage, points):
    """{point: ln q} for the judged windows with s, w and the two simpler laws, averaged over the levels; None if a wear is not positive."""
    xs, _ = levels(storage[50.0], points)
    rows = []
    for x in xs:
        stored = np.array([stored_rate(x, *storage[c]) for c in STORED])
        clock = {p: float(CLOCK[p] @ stored) for p in POINTS}
        T = {p: time_to(x, *points[p]) for p in POINTS}
        if min(T.values()) <= 0:
            return None
        a = {p: (1 / T[p] - clock[p]) / ROUNDS_PER_DAY for p in POINTS}
        w = FROM_TILES @ np.array([a[p] for p in TILES])
        place = {p: float(PLACE[p] @ w) for p in POINTS}
        if min(a[p] for p in (*TILES, WIDE)) <= 0 or min(place.values()) <= 0:
            return None
        s = log(a[WIDE] / place[WIDE]) / log(WIDE[1] / TILES[1][1])

        def ln_q(p, wear):
            return log(T[p] * (clock[p] + ROUNDS_PER_DAY * wear))

        rows.append([s, w[0] / w[1], w[2] / w[1], *(ln_q(p, place[p] * (p[1] / 20) ** s) for p in JUDGED),
                     *(ln_q(p, place[p]) for p in (WIDE, *JUDGED)), *(ln_q(p, a[TILES[1]]) for p in (TILES[0], TILES[2], WIDE, *JUDGED)),
                     *(clock[p] * T[p] for p in (WIDE, *JUDGED))])
    return np.mean(rows, axis=0)


def judge(storage, points, spread, draws=DRAWS):
    """storage {charge %: (days, loss %)}, points {(mean, depth): (days, loss %)}, spread {point: relative scatter of its mean loss}."""
    _, top = levels(storage[50.0], points)
    out = {"level_percent": top, "verdict": "INCONCLUSIVE"}
    if top < MIN_LEVEL:
        return out | {"why": "common level below 4 %"}
    r = compare(storage, points)
    if r is None:
        return out | {"why": "a wear per round is not positive"}
    rng = np.random.default_rng(SEED)
    got = []
    for _ in range(draws):
        moved = {p: (t, loss * exp(rng.normal(0, spread[p]))) for p, (t, loss) in points.items()}
        x = compare(storage, moved) if levels(storage[50.0], moved)[1] >= STEP else None
        got.append(x if x is not None else np.full(len(r), np.nan))
    got = np.array(got)
    inside = float(np.mean(np.all(np.abs(got[:, 3:6]) <= log(PASS_FACTOR), axis=1)))  # an unusable draw counts as not inside
    worst = float(np.max(np.abs(r[3:6])))
    if worst <= log(PASS_FACTOR) and inside >= FIRM:
        out["verdict"] = "PASS"
    elif worst > log(FAIL_FACTOR) and 1 - inside >= FIRM:
        out["verdict"] = "FAIL"
    e = np.exp
    return out | {
        "q": dict(zip(JUDGED, e(r[3:6]))), "worst_factor": exp(worst), "draws_inside": inside,
        "s": r[0], "s_5_95": np.nanpercentile(got[:, 0], [5, 95]).tolist() if np.isfinite(got[:, 0]).any() else None,
        "w25_over_w50": r[1], "w75_over_w50": r[2],
        "place_only_q": dict(zip((WIDE, *JUDGED), e(r[6:10]))),
        "one_wear_q": dict(zip((TILES[0], TILES[2], WIDE, *JUDGED), e(r[10:16]))),
        "clock_share": dict(zip((WIDE, *JUDGED), r[16:20]))}


def field_loss(days, mean=50.0, depth=None):
    """Loss in percent after the fit published by the data's authors (constants as in github.com/tum-ees/simses, sony_lfp_*.py), 40 C and
    1C/1C: square roots of time and of rounds; no dependence of the wear on the mean charge. Storage if no depth is given."""
    k = 1.2571e-05 * exp(-17126.0 / 8.3144598 * (1 / 313.15 - 1 / 298.15))
    loss = 100 * k * (2.8575 * (mean / 100 - 0.5) ** 3 + 0.60225) * np.sqrt(86400.0 * np.asarray(days, float))
    if depth is not None:
        loss = loss + (0.0630 + 0.0971) * (4.0253 * (depth / 100 - 0.6) ** 3 + 1.0923) * np.sqrt(ROUNDS_PER_DAY * np.asarray(days, float))
    return loss


def _files():
    entry = next(d for d in json.loads(MANIFEST.read_text(encoding="utf-8"))["entries"] if d["data_id"] == DATA_ID)
    raw = (ROOT / entry["path"]).read_bytes()
    if hashlib.sha256(raw).hexdigest() != entry["sha256"]:
        raise SystemExit("request record differs from the registered one")
    out = {}
    for f in json.loads(raw)["files"]:
        path = ROOT / f["path"]
        if hashlib.sha256(path.read_bytes()).hexdigest() != f["sha256"]:
            raise SystemExit(f"{path.name}: sha256 differs from the published value")
        out[f["role"]] = path
    return out


def load(files):
    """(storage, points, spread). Written from file names, headings, legends and table shapes only."""
    s = _sheet(files["storage"])
    rows = range(3, 38)
    days = np.array([s[f"A{r}"] for r in rows]) / 24
    storage = {}
    for col, c in zip("GHIJKLMNO", STORED):
        if s[f"{col}2"] != f"TP_40°C,{c:g}%SOC":
            raise SystemExit("storage table: headings differ from those read for the card")
        ah = np.array([s[f"{col}{r}"] for r in rows])
        storage[c] = (days, 100 * (1 - ah / ah[0]))
    points, spread = {}, {}
    for role in ("windows", "depths"):  # the point 50 % / 20 % is in both files; the depth file is kept
        m = loadmat(files[role])
        for j, name in enumerate(m["Legend_Vec"].ravel()):
            got = re.fullmatch(r"Testpoint Cyclization_40°C_(\d+)%SOC_(\d+)%DOD_1C_1C_CC", str(name.ravel()[0]))
            p = (int(got[1]), int(got[2])) if got else None
            if p not in POINTS:
                continue
            mid, low, high = (m[k][:, j] for k in ("Y_Axis_Data_Mat", "Y_Axis_Data_Min_Mat", "Y_Axis_Data_Max_Mat"))
            t = m["X_Axis_Data_Mat"][:, j] / ROUNDS_PER_DAY
            if abs(t[-1] / days[-1] - 1) > 0.05:
                raise SystemExit(f"{p}: rounds / 12 per day does not end with the storage test; the time rule needs a new decision")
            loss = 100 * (1 - mid / mid[0])
            points[p] = (t, loss)
            spread[p] = float(100 * abs((high[-1] / high[0]) - (low[-1] / low[0])) / 1.693 / sqrt(3) / loss[-1])
    if set(points) != set(POINTS):
        raise SystemExit("a planned test point is missing")
    return storage, points, spread


def main():
    if json.loads(CARD.read_text(encoding="utf-8")).get("status") != "APPROVED":
        raise SystemExit("T059 is not approved; refusing to run")
    storage, points, spread = load(_files())
    r = judge(storage, points, spread)
    r["spread"] = spread
    r["published_fit_time_ratio"] = {}
    for p in POINTS:
        T, grid = time_to(r["level_percent"], *points[p]), np.linspace(1e-6, 4000, 400001)
        r["published_fit_time_ratio"][p] = T / float(np.interp(r["level_percent"], field_loss(grid, *p), grid))
    print(json.dumps({k: {f"{a[0]}/{a[1]}": b for a, b in v.items()} if isinstance(v, dict) else v for k, v in r.items()}, indent=1, default=float))


if __name__ == "__main__":
    main()
