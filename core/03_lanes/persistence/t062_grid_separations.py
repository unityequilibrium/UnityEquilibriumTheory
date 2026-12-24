"""Test Card T062: when the line into a region is cut, does the region run down at the rate given by its store and its deficit?

Law (C_JAM_PART_THRESHOLD, premise 4 and result 5 of paper 1): a part A that uses more than it makes, P > S + K, runs out within
t = F/(P - S - K), even while the whole has enough. South Australia hung on the eastern Australian grid by one alternating-current link; when
the link trips, K goes to 0 at once. The only store that acts in the first half second is the turning of the machines.

    F above a level f2 : E ((f1/f0)^2 - (f2/f0)^2)         E: energy of the machines on line at f0 = 50 Hz (table of the report)
    deficit            : D = flow on the link at its peak before the trip (same table)
    so in the first moments   -df/dt = f0 D/(2 E)            no free number

This is the field's swing equation (mapping AI_FROM_FIELD), so a pass is a check of consistency and never a win over the field.

Rivals, each with one fitted number: the store does not matter (rate ~ D), the deficit does not matter (rate ~ 1/E), one rate for all.
Judged: the law on its own, and against 'the store does not matter' and 'one rate for all'. The rival without the deficit is only reported,
because the deficits may be too alike to tell.

Data: AEMO 2017, Black System South Australia 28 September 2016, Table 11 (four separations of one region) and the frequency plots of the
main text and Appendix K, read after the approval into sa_separations_reading.json: frequency at Para every 0.1 s from the trip, up to 0.5 s
or until 48.8 Hz (shedding starts below 49 Hz).

`--forecast` runs made-up worlds; the comparison refuses to run unless docs/standard/tests/T062.json is APPROVED.
"""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
CARD = ROOT / "docs/standard/tests/T062.json"
READING_ID = "AEMO_SA_SEPARATIONS_READING"
F0 = 50.0
CLOSE, FAR, ONE = 0.35, 0.69, 0.69          # rms of ln(seen/law) to pass, to fail; largest single miss to pass


def rate(E, D):
    """Fall of frequency just after the cut, Hz/s. E in MW s, D in MW."""
    return F0 * np.asarray(D, float) / (2 * np.asarray(E, float))


def time_to(E, D, f1, f2):
    """Time for the machines alone to fall from f1 to f2 while the deficit stays."""
    return np.asarray(E, float) * ((f1 / F0) ** 2 - (f2 / F0) ** 2) / D


def seen_rate(t, f):
    """Slope of a straight line through the readings of the window."""
    t, f = np.asarray(t, float), np.asarray(f, float)
    keep = (t >= 0) & (t <= 0.5 + 1e-9) & (np.minimum.accumulate(np.concatenate([[60.0], f[:-1]])) > 48.8)
    if keep.sum() < 3:
        return float("nan")
    return -float(np.polyfit(t[keep], f[keep], 1)[0])


def judge(E, D, seen):
    E, D, seen = (np.asarray(v, float) for v in (E, D, seen))
    y = np.log(seen)
    law = y - np.log(rate(E, D))
    spread = lambda g: float(np.sqrt(np.mean((y - g - np.mean(y - g)) ** 2)))
    rms = {"law": float(np.sqrt(np.mean(law ** 2))), "store_does_not_matter": spread(np.log(D)),
           "deficit_does_not_matter": spread(-np.log(E)), "one_rate": spread(np.zeros_like(y))}
    worst = float(np.abs(law).max())
    if rms["law"] <= CLOSE and worst <= ONE and rms["law"] < min(rms["store_does_not_matter"], rms["one_rate"]):
        verdict = "PASS"
    elif rms["law"] > FAR:
        verdict = "FAIL"
    else:
        verdict = "INCONCLUSIVE"
    return {"events": len(y), "law_hz_per_s": list(rate(E, D)), "seen_hz_per_s": list(seen), "seen_over_law": list(np.exp(law)),
            "rms_ln": rms, "worst_ln": worst, "verdict": verdict}


def registered(data_id):
    entry = next(e for e in json.loads((ROOT / "docs/standard/data_manifest.json").read_text(encoding="utf-8"))["entries"] if e["data_id"] == data_id)
    raw = (ROOT / entry["path"]).read_bytes()
    if hashlib.sha256(raw).hexdigest() != entry["sha256"]:
        raise SystemExit(f"{data_id}: sha256 does not match the manifest")
    return json.loads(raw)


def worlds(draws=4000, seed=62):
    """Made-up regions: machines 2.5 to 14 GW s with the smallest at most half the largest, deficits 450 to 950 MW."""
    rng = np.random.default_rng(seed)
    out = {}
    for name in ("law", "store does not matter", "deficit does not matter", "one rate", "law, load falls by a third at once"):
        for s in (0.2, 0.3):
            got = {"PASS": 0, "INCONCLUSIVE": 0, "FAIL": 0}
            for _ in range(draws):
                while True:
                    E = np.exp(rng.uniform(np.log(2500), np.log(14000), 4))
                    if E.min() <= E.max() / 2:
                        break
                D = rng.uniform(450, 950, 4)
                r = {"law": rate(E, D), "store does not matter": rate(7000, D), "deficit does not matter": rate(E, 700.0),
                     "one rate": np.full(4, 2.5), "law, load falls by a third at once": rate(E, D) * 2 / 3}[name]
                got[judge(E, D, r * np.exp(s * rng.normal(size=4)))["verdict"]] += 1
            out[f"{name}, scatter {s}"] = {k: round(v / draws, 3) for k, v in got.items()}
    return out


def main():
    if "--forecast" in sys.argv[1:]:
        print(json.dumps(worlds(), indent=1))
        return
    if json.loads(CARD.read_text(encoding="utf-8")).get("status") != "APPROVED":
        raise SystemExit("T062 is not approved; refusing to run")
    ev = registered(READING_ID)["events"]
    seen = np.array([seen_rate(e["t_s"], e["para_hz"]) for e in ev])
    good = np.isfinite(seen) & (seen > 0)
    E, D = np.array([e["inertia_mws"] for e in ev], float), np.array([e["peak_flow_mw"] for e in ev], float)
    out = judge(E[good], D[good], seen[good]) if good.sum() >= 3 else {"verdict": "INCONCLUSIVE"}
    if good.sum() < 4 or E[good].min() > E[good].max() / 2:
        out["verdict"] = "FAIL" if out["verdict"] == "FAIL" else "INCONCLUSIVE"
    out["events_usable"] = int(good.sum())
    print(json.dumps(out, indent=1, default=float))


if __name__ == "__main__":
    main()
