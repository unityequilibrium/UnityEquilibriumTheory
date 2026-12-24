"""Test Card T061: do gizzards of red knots follow the law of kept paths when their food changes from hard to soft and back?

Law (PW3, uet_kept_paths.py): dx/dt = B x^p + k (m - x). Grinding shells is a need that the gizzard must meet, so it is a carrying path,
p < 0 (mapping by AI from the field: gizzard mass is known to follow the hardness of food). On soft food nothing is ground (B = 0) and the
bird keeps m; on mussels the gizzard ends at the size hi. One k and one p for all birds and both directions; each phase has its own two
end sizes, for every model alike.

    soft:  x = lo + (hi - lo) e^(-k t)          hard:  dx/dt = k ((hi - lo) (x/hi)^p + lo - x)

Models with the same ends: law (k, p); one clock for both ways (p = 0); the field's picture, a straight change that stops at a breakpoint
(Dekinga et al. 2001; days down, days up). Reported, not judged: another form of the law, in which nothing is kept and soft food is a smaller
need; free clocks for the two directions; the law without group C.

Data: Dekinga, Dietz, Koolhaas and Piersma 2001, J. Exp. Biol. 204, 2167, gizzard mass by ultrasound every second day, group means. The figure is
read after the approval into knot_gizzard_reading.json. Points of the first 14 days after each switch, or up to the next one.

`--forecast` runs made-up worlds; the comparison refuses to run unless docs/standard/tests/T061.json is APPROVED.
"""

from __future__ import annotations

import hashlib
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from math import log
from pathlib import Path

import numpy as np
from scipy.optimize import least_squares

ROOT = Path(__file__).resolve().parents[3]
CARD = ROOT / "docs/standard/tests/T061.json"
READING_ID = "DEKINGA_KNOT_READING"
LAST_DAY, STEP = 14.0, 0.1
LIMIT = 4.0                 # n ln(SS ratio) that decides
MODELS = {"law": 2, "one_clock": 1, "ramp": 2, "other_form": 2, "two_clocks": 2}
START = {"law": ([0.3, -1.0], [0.3, 0.3]), "one_clock": ([0.3],), "ramp": ([8.0, 6.0], [5.0, 4.0]),
         "other_form": ([0.2, -1.0], [0.3, 0.3]), "two_clocks": ([0.3, 0.4],)}
BOUND = {"law": ([0.02, -5.0], [5.0, 1.0]), "one_clock": ([0.02], [5.0]), "ramp": ([1.0, 1.0], [14.0, 14.0]),
         "other_form": ([0.02, -5.0], [5.0, 0.95]), "two_clocks": ([0.02, 0.02], [5.0, 5.0])}


def grow(t, x, rate):
    """RK4 on a fixed grid, read at the days t."""
    n = int(round(t[-1] / STEP))
    out = [x]
    for _ in range(n):
        a = rate(x)
        b = rate(x + STEP / 2 * a)
        c = rate(x + STEP / 2 * b)
        x = x + STEP / 6 * (a + 2 * b + 2 * c + rate(x + STEP * c))
        out.append(x)
    return np.interp(t, STEP * np.arange(n + 1), out)


def curve(model, q, lo, hi, up, t):
    """Size at the days t after a switch, from lo to hi (up) or from hi to lo."""
    if model == "ramp":
        u = np.minimum(t / q[int(up)], 1.0)
        return lo + (hi - lo) * u if up else hi - (hi - lo) * u
    if model == "two_clocks":
        g = np.exp(-q[int(up)] * t)
        return hi - (hi - lo) * g if up else lo + (hi - lo) * g
    k, p = q[0], q[1] if len(q) > 1 else 0.0
    if model == "other_form":                                   # nothing kept: x^(1-p) moves to its end at (1-p) k
        a, b = (lo, hi) if up else (hi, lo)
        s = 1 - p
        return (b**s + (a**s - b**s) * np.exp(-s * k * t)) ** (1 / s)
    if not up:
        return lo + (hi - lo) * np.exp(-k * t)
    return grow(t, lo, lambda x: k * ((hi - lo) * (x / hi) ** p + lo - x))


def fit(model, phases):
    """Least squares over all phases: shared numbers of the model and two ends for each phase. Returns SS and the shared numbers."""
    k = MODELS[model]
    ends, low, high = [], [], []
    for f in phases:
        y = f["grams"]
        last = float(np.mean(y[-3:]))
        ends += [y[0], last] if f["up"] else [last, y[0]]
        low += [0.3, 0.3]
        high += [20.0, 20.0]

    def miss(v):
        return np.concatenate([curve(model, v[:k], v[k + 2 * i], v[k + 2 * i + 1], f["up"], f["days"]) - f["grams"]
                               for i, f in enumerate(phases)])

    lo, hi = BOUND[model]
    runs = [least_squares(miss, s + ends, bounds=(lo + low, hi + high), x_scale=[1.0] * k + [5.0] * len(ends)) for s in START[model]]
    best = min(runs, key=lambda r: r.cost)
    return 2 * best.cost, best.x[:k]


def judge(phases):
    n = sum(len(f["grams"]) for f in phases)
    got = {m: fit(m, phases) for m in MODELS}
    ss = {m: v[0] for m, v in got.items()}
    k, p = got["law"][1]
    against = {m: n * log(ss[m] / ss["law"]) for m in ("one_clock", "ramp", "other_form", "two_clocks")}
    side = against["one_clock"] >= LIMIT
    p_other = got["other_form"][1][1]
    if p < 0 and p_other < 0 and side and against["ramp"] >= LIMIT:
        verdict = "PASS"
    elif (p > 0 and side) or against["ramp"] <= -LIMIT:
        verdict = "FAIL"
    else:
        verdict = "INCONCLUSIVE"
    return {"points": n, "clock_per_day": k, "p": p, "p_other_form": p_other, "days_ramp": list(got["ramp"][1]),
            "clocks_down_up": list(got["two_clocks"][1]), "rms_g": {m: (v / n) ** 0.5 for m, v in ss.items()},
            "n_ln_ss_over_law": against, "verdict": verdict}


def registered(data_id):
    entry = next(e for e in json.loads((ROOT / "docs/standard/data_manifest.json").read_text(encoding="utf-8"))["entries"] if e["data_id"] == data_id)
    raw = (ROOT / entry["path"]).read_bytes()
    if hashlib.sha256(raw).hexdigest() != entry["sha256"]:
        raise SystemExit(f"{data_id}: sha256 does not match the manifest")
    return json.loads(raw)


def usable(record):
    """Phases of the reading, cut to the first 14 days, and the reading check of the card."""
    phases = []
    for f in record["phases"]:
        t, y = np.array(f["days"], float), np.array(f["grams"], float)
        keep = t <= LAST_DAY + 0.5
        phases.append({"id": f["id"], "up": bool(f["up"]), "days": t[keep], "grams": y[keep]})
    close = sum(abs(f["grams"][0] - f["printed_start_g"]) <= 0.3 for f in record["phases"])
    good = len(phases) == 7 and close >= 5 and sum(len(f["grams"]) for f in phases) >= 40 and all(len(f["grams"]) >= 4 for f in phases)
    return phases, good


SHAPE = [("A_down", False, 4.8, 8.0), ("B1_down", False, 4.8, 8.0), ("B2_down", False, 4.8, 8.0), ("A_up", True, 4.8, 7.1),
         ("B1_up", True, 4.8, 7.1), ("B2_up", True, 4.8, 7.1), ("C_up", True, 2.6, 6.0)]
WORLDS = {"law p=-1": ("law", (0.25, -1.0)), "law p=-0.5": ("law", (0.25, -0.5)), "one clock": ("one_clock", (0.3,)),
          "way in p=0.5": ("law", (0.35, 0.5)), "ramp 8.5 and 6.2 d": ("ramp", (8.5, 6.2))}


def made_up(model, q, noise, rng, last=LAST_DAY):
    t = np.arange(0, last + 1, 2.0)
    return [{"id": i, "up": up, "days": t, "grams": curve(model, q, lo, hi, up, t) + noise * rng.normal(size=len(t))} for i, up, lo, hi in SHAPE]


def _world(a):
    name, noise, seed = a
    return name, noise, judge(made_up(*WORLDS[name], noise, np.random.default_rng(seed)))["verdict"]


def worlds(draws=40, noises=(0.15, 0.3)):
    jobs = [(w, e, 61000 + i) for w in WORLDS for e in noises for i in range(draws)]
    with ProcessPoolExecutor(8) as ex:
        got = list(ex.map(_world, jobs, chunksize=5))
    return {f"{w}, scatter {e} g": {v: sum(g == (w, e, v) for g in got) / draws for v in ("PASS", "INCONCLUSIVE", "FAIL")} for w in WORLDS for e in noises}


def main():
    if "--forecast" in sys.argv[1:]:
        print(json.dumps(worlds(), indent=1))
        return
    if json.loads(CARD.read_text(encoding="utf-8")).get("status") != "APPROVED":
        raise SystemExit("T061 is not approved; refusing to run")
    phases, good = usable(registered(READING_ID))
    out = judge(phases)
    if not good:
        out["verdict"] = "INCONCLUSIVE"
    out["reading_check"] = good
    out["without_group_C"] = {k: v for k, v in judge([f for f in phases if not f["id"].startswith("C")]).items() if k in ("p", "n_ln_ss_over_law", "verdict")}
    print(json.dumps(out, indent=1, default=float))


if __name__ == "__main__":
    main()
