"""T060: is the capacity a battery loses in narrow use set by the levels at the two ends of the window? (C_STUCK_BY_WINDOW_LFP)

Brief: core/03_lanes/persistence/PROPOSAL_T060_BATTERY_STUCK_2026-12-22.md (criteria, forecast, meaning of each outcome).

Law (C_STUCK_STORE, K2 and K3): lost capacity = broken + stuck. Stuck store after N rounds with the same push in every window:
    D = A (1 - exp(-c s))/(c s),   s = (mu(b) - mu(a))/(b - a),
mu the open-circuit voltage at the ends a, b of the window. A (loss with no healing) and c (strength of healing) are two numbers for all windows.

Method (all AI choices, fixed before the figure is opened):
- N = 350 full rounds, 1C/1C, 12 rounds per day. Broken = published loss of stored cells at that time, averaged over the window.
- mu: measured curve of the same cell type (request record). A and c: least squares on seven windows of Naumann et al. (files seen in T059).
- Judged: ten windows that are only in Fig. 2d of Spingler et al. 2020. Nothing is fitted to them. The prediction is printed without the figure.
- Reading rule: the pixel of each window's mark (middle of the mark; mean if a window has several) and of at least two axis ticks go into the
  reading file; the script turns pixels into percent. Numbers printed in the figure are used as they are. Shades of colour are not read.
- Check of the reading: at least five of the seven shared windows, rms difference to the files at most 1 point; at least eight new windows.
- Rivals on the same ten windows, set from the same seven: one loss for all; a straight line in the depth; and the fit published by the data's
  authors. The best one counts.
- PASS: rms miss of the law at most 1.5 points and at most 0.8 of the best rival's. FAIL: above 2 points, or not smaller than the best
  rival's. Otherwise INCONCLUSIVE, also if the reading check is not met.
- Reported, not judged: a smooth curve through the places (three 20 % windows times the depth curve), which knows nothing of the levels.

`--forecast` prints the predictions and made-up worlds; the comparison refuses to run unless docs/standard/tests/T060.json is APPROVED.
"""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

import numpy as np
from scipy.optimize import least_squares

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t059_battery_windows as t59  # noqa: E402
import uet_stuck_store as sk  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
CARD = ROOT / "docs/standard/tests/T060.json"
READING = ROOT / "docs/data/external/batteries/spingler_lfp/spingler_fig2d_reading.json"
REQUEST_ID, READING_ID = "SPINGLER_LFP_REQUEST", "SPINGLER_LFP_FIG2D"
ROUNDS = 350.0
DAY = ROUNDS / t59.ROUNDS_PER_DAY
SET = t59.POINTS  # seven windows in the files of T059
JUDGED = ((50, 60), (40, 10), (40, 20), (45, 10), (55, 10), (60, 10), (60, 20), (65, 10), (70, 10), (75, 10))
PASS_RMS, FAIL_RMS, PASS_RATIO, FAIL_RATIO = 1.5, 2.0, 0.8, 1.0
CHECK_RMS, MIN_SHARED, MIN_NEW = 1.0, 5, 8


def rms(x):
    return float(np.sqrt(np.mean(np.square(x))))


def registered(data_id):
    entry = next((d for d in json.loads(t59.MANIFEST.read_text(encoding="utf-8"))["entries"] if d["data_id"] == data_id), None)
    if entry is None:
        raise SystemExit(f"{data_id} is not registered")
    raw = (ROOT / entry["path"]).read_bytes()
    if hashlib.sha256(raw).hexdigest() != entry["sha256"]:
        raise SystemExit(f"{data_id}: the file differs from the registered one")
    return json.loads(raw)


def level_curve(record):
    c = record["level_curve"]
    return lambda x: 1000 * np.interp(x, np.array(c["charge_percent"]) / 100, c["volt"])  # millivolt against filling 0 to 1


def slope(mu, p):
    return float(sk.window_slope(mu, (p[0] - p[1] / 2) / 100, (p[0] + p[1] / 2) / 100))


def stuck(top, heal, s):
    """K2 at t = ROUNDS with two equal parts: top = push t/(m1 m2), heal = k t/(m1 m2) per millivolt."""
    m = 0.25 / ROUNDS
    return float(sk.spread(ROUNDS, top * m, 0.5, heal * m, s))


def broken(storage, p):
    x = np.linspace(p[0] - p[1] / 2, p[0] + p[1] / 2, 401)
    return float(np.mean(np.interp(x, t59.STORED, [np.interp(DAY, *storage[c]) for c in t59.STORED])))


def set_law(mu, storage, loss):
    """(A, c) from the losses {window: percent} of the setting windows."""
    s, b = {p: slope(mu, p) for p in loss}, {p: broken(storage, p) for p in loss}
    return least_squares(lambda q: [b[p] + stuck(q[0], q[1], s[p]) - loss[p] for p in loss], [8.0, 0.01], bounds=(1e-9, np.inf),
                         x_scale=[1.0, 0.01], xtol=1e-12, ftol=1e-12, gtol=1e-12).x


def predictions(mu, storage, loss, windows=JUDGED):
    """{name: {window: percent}} for the law, the three rivals and the smooth curve through the places."""
    q = set_law(mu, storage, loss)
    line = np.polyfit([p[1] for p in loss], list(loss.values()), 1)
    out = {
        "law": {p: broken(storage, p) + stuck(*q, slope(mu, p)) for p in windows},
        "one_loss": {p: float(np.mean(list(loss.values()))) for p in windows},
        "depth_line": {p: float(np.polyval(line, p[1])) for p in windows},
        "published_fit": {p: float(t59.field_loss(DAY, *p)) for p in windows},
    }
    if set(loss) == set(SET):
        depths = sorted(d for m, d in SET if m == 50)
        w = [loss[p] / loss[(50, 20)] for p in t59.TILES]
        out["place_curve"] = {p: float(np.interp(p[1], depths, [loss[(50, d)] for d in depths]) * (t59.share_near((25, 50, 75), *p) @ w)
                                       / (t59.share_near((25, 50, 75), 50, p[1]) @ w)) for p in windows}
    return q, out


RIVALS = ("one_loss", "depth_line", "published_fit")


def judge(pred, loss, read):
    """pred as above, loss from the files, read {window: percent} from the figure."""
    shared = [p for p in SET if p in read]
    new = [p for p in JUDGED if p in read]
    out = {"verdict": "INCONCLUSIVE", "shared": len(shared), "new": len(new)}
    if len(shared) < MIN_SHARED or len(new) < MIN_NEW:
        return out | {"why": "too few windows could be read"}
    out["reading_check_rms"] = rms([read[p] - loss[p] for p in shared])
    out["rms"] = {n: rms([read[p] - v[p] for p in new]) for n, v in pred.items()}
    out["miss"] = {p: read[p] - pred["law"][p] for p in new}
    best = min(RIVALS, key=lambda n: out["rms"][n])
    out["best_rival"], out["ratio"] = best, out["rms"]["law"] / out["rms"][best]
    if out["reading_check_rms"] > CHECK_RMS:
        return out | {"why": "the figure does not repeat the files at the shared windows"}
    if out["rms"]["law"] > FAIL_RMS or out["ratio"] >= FAIL_RATIO:
        out["verdict"] = "FAIL"
    elif out["rms"]["law"] <= PASS_RMS and out["ratio"] <= PASS_RATIO:
        out["verdict"] = "PASS"
    return out


def read_figure(record):
    """{window: percent} from the reading file: {"axis": [[percent, pixel], ...], "windows": {"50/60": {"pixel": y} or {"value": v}}}."""
    axis = np.array(record.get("axis", []), float)
    if len(axis) >= 2:
        line = np.polyfit(axis[:, 1], axis[:, 0], 1)
        if np.abs(np.polyval(line, axis[:, 1]) - axis[:, 0]).max() > 0.1:
            raise SystemExit("the axis ticks do not lie on a straight line within 0.1 point")
    elif any("pixel" in mark for mark in record["windows"].values()):
        raise SystemExit("pixels need at least two axis ticks")
    out = {}
    for name, mark in record["windows"].items():
        p = tuple(int(x) for x in name.split("/"))
        if p not in SET and p != (50, 100) and p not in JUDGED:
            raise SystemExit(f"{name}: not a window of the study")
        out[p] = float(mark["value"]) if "value" in mark else float(np.polyval(line, mark["pixel"]))
    return out


def inputs():
    mu = level_curve(registered(REQUEST_ID))
    storage, points, _ = t59.load(t59._files())
    return mu, storage, {p: float(np.interp(DAY, *points[p])) for p in SET}


def worlds(pred, loss, draws=4000, seed=60):
    """Share of PASS and FAIL if one of the pictures were true and single windows scattered by a normal error."""
    rng, out = np.random.default_rng(seed), {}
    for name, v in pred.items():
        for err in (0.7, 1.1, 1.5):
            got = [judge(pred, loss, {**loss, **{p: v[p] + rng.normal(0, err) for p in JUDGED}})["verdict"] for _ in range(draws)]
            out[f"{name}, scatter {err}"] = {k: got.count(k) / draws for k in ("PASS", "FAIL")}
    return out


def _plain(x):
    return {f"{k[0]}/{k[1]}" if isinstance(k, tuple) else k: _plain(v) for k, v in x.items()} if isinstance(x, dict) else x


def main():
    forecast = "--forecast" in sys.argv[1:]
    if not forecast and json.loads(CARD.read_text(encoding="utf-8")).get("status") != "APPROVED":
        raise SystemExit("T060 is not approved; refusing to run")
    mu, storage, loss = inputs()
    q, pred = predictions(mu, storage, loss)
    out = {"A": q[0], "c": q[1], "predictions": pred}
    if forecast:
        left_out = {}
        for p in SET:
            rest = {k: v for k, v in loss.items() if k != p}
            left_out[p] = {n: v[p] - loss[p] for n, v in predictions(mu, storage, rest, (p,))[1].items()}
        out |= {"setting": loss, "law_on_setting": predictions(mu, storage, loss, SET)[1]["law"], "left_out_miss": left_out,
                "left_out_rms": {n: rms([v[n] for v in left_out.values()]) for n in ("law", *RIVALS)}, "worlds": worlds(pred, loss)}
    else:
        out |= judge(pred, loss, read_figure(registered(READING_ID)))
    print(json.dumps(_plain(out), indent=1, default=float))


if __name__ == "__main__":
    main()
