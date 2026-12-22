"""T058: is the wear per round the same at every pace in a second kind of battery? (C_STORE_ROUNDS_BATTERY_NMC)

Brief: core/03_lanes/persistence/PROPOSAL_T058_BATTERY_ROUNDS_NMC_2026-12-22.md (criteria, forecast, meaning of each outcome).

Why: T057 (LiFePO4) passed at the edge of its limit, on one capacity level the rule happened to pick, and about one repeat in three would
have passed. This card asks the same question of another chemistry with a rule that does not hang on one level or on one cell.

Method (all AI choices, fixed before any file is downloaded):
- Data: Luh and Blank 2024 (KIT, 10.35097/1969), LG INR18650HG2 (NMC, graphite with SiO), three cells per point, check-ups at 25 C every
  three weeks. Judged set: 40 C, charge windows 10-90, 10-100 and 0-100 %, charge/discharge at 1/3 / 1/3, 1/3 / 1, 1 / 1 and 5/3 / 1 of the
  nominal capacity per hour (36 cells), with the 12 cells stored at 40 C at 10, 50, 90 and 100 %. 40 C because the field already knows that
  charging in the cold plates lithium, another way of wearing (the data paper says so too).
- Time and rounds both come from the file: days since the first check-up; rounds = charge moved (in + out) / 2 / first measured capacity,
  check-ups included. Loss in percent of each cell's first check-up. Mean over the cells of a point.
- Clock: a cell swept from low to high charge spends its time near each stored charge in turn, so h0 of a window is the mean of the storage
  rates 1/T(X) weighted by that time. A stored cell that never lost X runs on as the square root of time from its last check-up.
- Law (C_STORE_ROUNDS as a running sum): the loss reaches level X when h0 t + a N(t) = 1. For each window and X, a is solved from the
  slowest pace; nothing is fitted to the other three paces. With a constant pace this is T = 1/(h0 + a u) of T057.
- Levels: X runs in steps of 0.5 % from half of the highest level reached by every cycled point and by storage at 50 %, up to that level.
  q of a pace = geometric mean over windows and levels of measured time / time of the law.
- Repeat draws: the cells of every point are redrawn with replacement 2000 times (fixed seed) and the whole comparison repeated.
- PASS if every q lies within a factor 1.2 and this holds in at least 80 % of the draws. FAIL if any q lies outside a factor 1.35 and some q
  lies outside 1.2 in at least 80 % of the draws. Otherwise INCONCLUSIVE, also with a common level below 4 % or h0 or a not positive.
- Reported, not judged: the field's square-root sum (loss = k sqrt(t) + m sqrt(N)) set from the same points, only rounds, only the clock,
  the wear per round of each pace, q of each window.

The script refuses to run unless docs/standard/tests/T058.json is APPROVED.
"""

from __future__ import annotations

import csv
import hashlib
import json
import sys
from math import exp, log
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from t057_battery_rounds import common_level, pace, time_to  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
CARD = ROOT / "docs/standard/tests/T058.json"
PASS_FACTOR, FAIL_FACTOR = 1.2, 1.35
STEP, MIN_LEVEL = 0.5, 4.0
DRAWS, FIRM, SEED = 2000, 0.8, 58
STORED = (10, 50, 90, 100)
MANIFEST = ROOT / "docs/standard/data_manifest.json"
DATA_ID = "LUH_NMC_REQUEST"
# parameter sets of the data (their cfg files), all at 40 C
STORAGE_SETS = (13, 14, 15, 16)
WINDOW_SETS = {(0, 100): 53, (10, 100): 57, (10, 90): 61}  # first of four consecutive sets, in the order of PACES
PACES = ((1 / 3, 1 / 3), (1 / 3, 1.0), (1.0, 1.0), (5 / 3, 1.0))
END_OF_CONTROL = 1716760800.0  # 2024-05-26 22:00 UTC, start of 27 May in Karlsruhe; temperature control failed that day; the check-up after it is not used


def mean_cells(cells):
    """Mean over cells [(days, rounds, loss %), ...], check-up by check-up, as far as every cell goes."""
    n = min(len(c[0]) for c in cells)
    return tuple(np.mean([np.asarray(c[k], float)[:n] for c in cells], axis=0) for k in range(3))


def storage_weights(low, high):
    """Share of the time a cell swept evenly from low to high charge spends near each stored charge (trapezoid; ends held flat)."""
    s = np.linspace(low, high, 20001)
    s = (s[1:] + s[:-1]) / 2
    return {q: float(np.mean(np.interp(s, STORED, [float(q == x) for x in STORED]))) for q in STORED}


def time_or_run_on(level, t, loss):
    """time_to; a stored cell that never got that far runs on as the square root of time from its last check-up."""
    T = time_to(level, t, loss)
    return T if T is not None else float(t[-1] * (level / loss[-1]) ** 2) if loss[-1] > 0 else float("inf")


def time_law(h0, a, t, N):
    """First time h0 t + a N(t) = 1; N is linear between check-ups and runs on at its last pace."""
    t, N = np.asarray(t, float), np.asarray(N, float)
    d = h0 * t + a * N
    k = min(int(np.searchsorted(d, 1.0)), len(d) - 1)
    return float(t[k - 1] + (1 - d[k - 1]) * (t[k] - t[k - 1]) / (d[k] - d[k - 1]))


def time_root(k, m, t, N):
    """First time k sqrt(t) + m sqrt(N(t)) = 1 (the field's form), by bisection."""
    lo, hi = 0.0, 100.0 * t[-1]
    for _ in range(60):
        s = (lo + hi) / 2
        n = np.interp(s, t, N) if s <= t[-1] else N[-1] + (N[-1] - N[-2]) / (t[-1] - t[-2]) * (s - t[-1])
        lo, hi = (s, hi) if k * np.sqrt(s) + m * np.sqrt(n) < 1 else (lo, s)
    return lo


def compare(storage, windows, full=True):
    """q of every judged pace from mean curves; with full=True also the rows that are reported but not judged."""
    order = sorted(next(iter(windows.values())), key=lambda c: (pace(*c), c))
    slow, judged = order[0], order[1:]
    top = common_level([(storage[50][0], storage[50][2]), *((p[0], p[2]) for w in windows.values() for p in w.values())])
    out = {"level_percent": float(top), "calibration_pace": slow}
    if top < MIN_LEVEL:
        return out | {"why": "common level below 4 %"}
    levels = np.arange(np.ceil(top / 2 / STEP) * STEP, top + 1e-9, STEP)
    names = ("q", "root_sum", "only_rounds", "only_clock") if full else ("q",)
    logs = {name: {c: [] for c in judged} for name in names}
    by_window, wear, share = {}, {c: [] for c in order}, []
    for w, points in windows.items():
        weight = storage_weights(*w)
        for X in levels:
            T = {c: time_to(X, points[c][0], points[c][2]) for c in order}
            N = {c: float(np.interp(T[c], points[c][0], points[c][1])) for c in order}
            Ts = {s: time_or_run_on(X, storage[s][0], storage[s][2]) for s in STORED}
            A = sum(weight[s] / Ts[s] for s in STORED)
            B = sum(weight[s] * storage[s][1][-1] / storage[s][0][-1] for s in STORED)  # check-up rounds per day of the stored cells
            extra = N[slow] - B * T[slow]  # rounds beyond those of the stored cells
            a = (1 - A * T[slow]) / extra if extra > 0 else -1.0
            h0 = A - a * B
            if h0 <= 0 or a <= 0:
                return out | {"why": f"h0 or a not positive at {X} % in window {w}"}
            row = {c: log(T[c] / time_law(h0, a, *points[c][:2])) for c in judged}
            for c in judged:
                logs["q"][c].append(row[c])
                by_window.setdefault(w, {}).setdefault(c, []).append(row[c])
            if full:
                k = np.sqrt(A)
                m = (1 - k * np.sqrt(T[slow])) / np.sqrt(N[slow])
                for c in judged:
                    logs["root_sum"][c].append(log(T[c] / time_root(k, m, *points[c][:2])))
                    logs["only_rounds"][c].append(log(N[c] / N[slow]))
                    logs["only_clock"][c].append(log(T[c] * A))
                for c in order:
                    wear[c].append((1 - h0 * T[c]) / N[c] / a)
                share.append(a * N[slow])
    out |= {name: {c: exp(np.mean(v)) for c, v in d.items()} for name, d in logs.items()}
    if full:
        out |= {"levels": levels.tolist(), "q_by_window": {w: {c: exp(np.mean(v)) for c, v in d.items()} for w, d in by_window.items()},
                "wear_per_round_relative": {c: float(np.mean(v)) for c, v in wear.items()}, "wear_share_slowest": float(np.mean(share))}
    return out


def judge(storage, windows, draws=DRAWS):
    """storage = {charge %: [cell, ...]}, windows = {(low %, high %): {(C_charge, C_discharge): [cell, ...]}}, cell = (days, rounds, loss %)."""
    mean = lambda f: ({s: f(v) for s, v in storage.items()}, {w: {c: f(v) for c, v in p.items()} for w, p in windows.items()})  # noqa: E731
    r = compare(*mean(mean_cells)) | {"verdict": "INCONCLUSIVE"}
    if "q" not in r:
        return r
    worst = max(abs(log(q)) for q in r["q"].values())
    rng, inside = np.random.default_rng(SEED), 0
    pick = lambda cells: mean_cells([cells[i] for i in rng.integers(0, len(cells), len(cells))])  # noqa: E731
    for _ in range(draws):
        d = compare(*mean(pick), full=False)
        inside += "q" in d and max(abs(log(q)) for q in d["q"].values()) <= log(PASS_FACTOR)
    r["draws_within_pass_limit"] = inside / draws
    if worst <= log(PASS_FACTOR) and inside >= FIRM * draws:
        r["verdict"] = "PASS"
    elif worst > log(FAIL_FACTOR) and draws - inside >= FIRM * draws:
        r["verdict"] = "FAIL"
    return r


def _cell(path):
    """(days, rounds, loss %) of one cell at the capacity checks of its regular check-ups (full 1/3 C discharge at 25 C)."""
    with open(path, newline="", encoding="utf-8") as f:
        rows = [r for r in csv.DictReader(f, delimiter=";") if r["cyc_condition"] == "2" and r["cyc_charged"] == "0"]
    t, ah, q_in, q_out = (np.array([float(r[k]) for r in rows])
                          for k in ("timestamp_s", "cap_aged_est_Ah", "total_q_chg_sum_Ah", "total_q_dischg_sum_Ah"))
    ok = t < END_OF_CONTROL
    t, ah, moved = t[ok], ah[ok], (q_in + np.abs(q_out))[ok] / 2
    return (t - t[0]) / 86400, (moved - moved[0]) / ah[0], 100 * (1 - ah / ah[0])


def load():
    """(storage, windows) of the judged set. Written after the download from names, headings, codes, days, round counts and the authors'
    readme only; no capacity value was looked at (brief, item B4 and the note before the run)."""
    entry = next(e for e in json.loads(MANIFEST.read_text(encoding="utf-8"))["entries"] if e["data_id"] == DATA_ID)
    record = ROOT / entry["path"]
    if hashlib.sha256(record.read_bytes()).hexdigest() != entry["sha256"]:
        raise SystemExit(f"{DATA_ID}: sha256 mismatch")
    record = json.loads(record.read_text(encoding="utf-8"))
    cells = {}
    for f in record["cells"]:
        path = ROOT / record["cells_path"] / f["name"]
        if not path.exists():
            raise SystemExit(f"{f['name']}: not on this computer")
        if hashlib.sha256(path.read_bytes()).hexdigest() != f["sha256"]:
            raise SystemExit(f"{f['name']}: sha256 differs from the registered one")
        cells.setdefault(int(f["name"][12:15]), []).append(_cell(path))
    return {s: cells[p] for s, p in zip(STORED, STORAGE_SETS)}, {w: {c: cells[p + i] for i, c in enumerate(PACES)} for w, p in WINDOW_SETS.items()}


def plain(x):
    """Tuple keys as text, for printing."""
    return {str(k): plain(v) for k, v in x.items()} if isinstance(x, dict) else x


def main():
    if not CARD.exists() or json.loads(CARD.read_text(encoding="utf-8")).get("status") != "APPROVED":
        raise SystemExit("T058 is not approved; refusing to run")
    print(json.dumps(plain(judge(*load())), indent=1, default=str))


if __name__ == "__main__":
    main()
