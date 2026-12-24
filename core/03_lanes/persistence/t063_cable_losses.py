"""Test Card T063: when a sea cable that feeds Great Britain is lost, does the island run down at the rate of what it lost over what it stores?

Law (C_JAM_PART_THRESHOLD, premise 4 and result 5 of paper 1): a part that uses more than reaches it runs down at (P - S - K). Europe as a
whole has enough, but only what the cables carry reaches the island. When a cable is lost, K falls at once by its flow, and in the first
seconds the only store that acts is the turning of the machines on line.

    -df/dt = f0 D/(2 E)          D: flow of the cable just before (Elexon)   E: energy of the machines at f0 = 50 Hz (operator's table)

This is the field's swing equation (mapping AI_FROM_FIELD), and the field has compared it with such losses (Wright et al. 2024, TechRxiv,
doi 10.36227/techrxiv.173202802.22056769). A pass is a check of consistency, never a win over the field.

Rivals: the store does not matter (rate ~ D), the deficit does not matter (rate ~ 1/E), one rate for all. The shape is compared with one free
constant for each, the law included; the size of the law is judged on its own, with no fitted number.

The losses were chosen from the flows alone (gb_cable_losses.json). Frequency: NESO, every second. In the 20 minutes around a loss the largest
fall over 5 s marks it, and the steepest fall from one second to the next in there is the rate (2 s is reported, not judged).

`--forecast` runs made-up worlds. `--fetch` and the comparison refuse to run unless docs/standard/tests/T063.json is APPROVED.
"""

from __future__ import annotations

import calendar
import datetime as dt
import hashlib
import json
import sys
import urllib.parse
import urllib.request
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
CARD = ROOT / "docs/standard/tests/T063.json"
DATA = ROOT / "docs/data/external/grid/gb_cables"
LOSSES_ID, FREQUENCY_ID = "GB_CABLE_LOSSES", "GB_CABLE_FREQUENCY"
F0 = 50.0
BEFORE, AFTER = 300, 900                                   # seconds around the last full 5-minute value
SIZE, FAR, SCATTER, CLEAR, ENOUGH = 0.35, 0.69, 0.35, 4.0, 30


def rate(E_gws, D_mw):
    """Fall of frequency just after the loss, Hz/s."""
    return F0 * np.asarray(D_mw, float) / (2000 * np.asarray(E_gws, float))


def seen_rate(f, over=1):
    """Steepest fall over `over` seconds inside the largest fall over 5 s, Hz/s; nan if a second is missing."""
    f = np.array([np.nan if v is None else v for v in f], float)
    if len(f) < BEFORE + AFTER or not np.isfinite(f).all():
        return float("nan")
    k = int(np.argmax(f[:-5] - f[5:]))
    part = f[max(k - 1, 0):k + 7]
    return float(np.max(part[:-over] - part[over:]) / over)


def judge(E, D, seen):
    E, D, seen = (np.asarray(v, float) for v in (E, D, seen))
    y, n = np.log(seen), len(seen)
    m = y - np.log(rate(E, D))
    spread = lambda g: float(np.std(y - g))
    law = spread(np.log(D) - np.log(E))
    lead = {k: n * float(np.log((spread(g) / law) ** 2)) for k, g in
            (("store_does_not_matter", np.log(D)), ("deficit_does_not_matter", -np.log(E)), ("one_rate", np.zeros(n)))}
    mean = float(m.mean())
    if n < ENOUGH:
        verdict = "INCONCLUSIVE"
    elif abs(mean) > FAR or min(lead.values()) < -CLEAR:
        verdict = "FAIL"
    elif abs(mean) <= SIZE and law <= SCATTER and min(lead.values()) > CLEAR:
        verdict = "PASS"
    else:
        verdict = "INCONCLUSIVE"
    return {"losses": n, "mean_ln_seen_over_law": mean, "seen_over_law": float(np.exp(mean)), "scatter_ln": law,
            "scatter_ln_rivals": {"store_does_not_matter": spread(np.log(D)), "deficit_does_not_matter": spread(-np.log(E)), "one_rate": spread(np.zeros(n))},
            "lead_over_rivals": lead, "verdict": verdict}


def registered(data_id):
    entry = next(e for e in json.loads((ROOT / "docs/standard/data_manifest.json").read_text(encoding="utf-8"))["entries"] if e["data_id"] == data_id)
    raw = (ROOT / entry["path"]).read_bytes()
    if hashlib.sha256(raw).hexdigest() != entry["sha256"]:
        raise SystemExit(f"{data_id}: sha256 does not match the manifest")
    return json.loads(raw)


def row_of(utc):
    """Row of a second in its month's table: the tables hold every second from 00:00 UTC, whatever their labels say."""
    return int((utc - dt.datetime(utc.year, utc.month, 1)).total_seconds())


def fetch():
    """Seconds around each loss from the operator's public interface; a table that is not complete leaves its losses out."""
    api = "https://api.neso.energy/api/3/action/"

    def ask(action, **q):
        for _ in range(4):
            try:
                req = urllib.request.Request(api + action + "?" + urllib.parse.urlencode(q), headers={"User-Agent": "research-client"})
                with urllib.request.urlopen(req, timeout=90) as r:
                    return json.load(r)["result"]
            except OSError as e:
                err = e
        raise SystemExit(f"{action}: {err}")

    tables = {r["name"]: r["id"] for r in ask("package_show", id="system-frequency-data")["resources"]}
    out = []
    for e in registered(LOSSES_ID)["events"]:
        t = dt.datetime.fromisoformat(e["last_full_utc"].rstrip("Z"))
        start = t - dt.timedelta(seconds=BEFORE)
        name = f"{calendar.month_name[t.month]} {t.year}"
        rid = next(v for k, v in tables.items() if k.startswith(name))
        d = ask("datastore_search", resource_id=rid, limit=BEFORE + AFTER, offset=row_of(start), sort="_id", fields="_id,dtm,f")
        whole = d["total"] == calendar.monthrange(t.year, t.month)[1] * 86400 and start.month == t.month
        rows = d["records"]
        fits = whole and len(rows) == BEFORE + AFTER and rows[0]["dtm"][14:19] == start.strftime("%M:%S")
        out.append({"last_full_utc": e["last_full_utc"], "cable": e["cable"], "first_label": rows[0]["dtm"] if rows else None,
                    "hz": [None if r["f"] is None else float(r["f"]) for r in rows] if fits else []})
        print(e["last_full_utc"], len(out[-1]["hz"]), flush=True)
    body = {"source": "NESO System Frequency Data, one value a second", "window_s": [-BEFORE, AFTER], "events": out}
    (DATA / "gb_cable_frequency.json").write_text(json.dumps(body, separators=(",", ":")).replace('{"last', '\n{"last') + "\n", encoding="utf-8", newline="\n")


def second_by_second(E, D, rng, help_mw_per_hz=2000.0, load_mw_per_hz=600.0, lag=0.5, noise=0.002):
    """A made-up record: slow wander, then the loss, with load and fast help that answer the fall."""
    n, step = BEFORE + AFTER, 0.05
    at, h = rng.uniform(300, 700), np.exp(-step / lag)
    x = helpp = 0.0
    fall = np.zeros(n)
    for i in range(int(at / step), int(min(n, at + 60) / step)):
        helpp = helpp * h + (1 - h) * help_mw_per_hz * x
        x += step * F0 / (2000 * E) * (D - load_mw_per_hz * x - helpp)
        fall[min(int((i + 1) * step), n - 1)] = x
    fall[int(min(n, at + 60)):] = x
    wander = np.zeros(n)
    kick = rng.normal(0, 0.0025, n)
    for i in range(1, n):
        wander[i] = 0.99 * wander[i - 1] + kick[i]
    return np.round(50 + wander - fall + rng.normal(0, noise, n), 3)


def worlds(E, D, draws=4000, seed=63):
    rng = np.random.default_rng(seed)
    base = {"law": rate(E, D), "law, seen a quarter slower": 0.75 * rate(E, D), "law, seen at half": 0.5 * rate(E, D),
            "store does not matter": rate(np.exp(np.log(E).mean()), D), "deficit does not matter": rate(E, np.exp(np.log(D).mean())),
            "one rate": np.full(len(E), rate(E, D).mean())}
    out = {}
    for name, r in base.items():
        for s in (0.2, 0.3):
            got = [judge(E, D, r * np.exp(rng.normal(0, s, len(E))))["verdict"] for _ in range(draws)]
            out[f"{name}, scatter {s}"] = {v: round(got.count(v) / draws, 3) for v in ("PASS", "INCONCLUSIVE", "FAIL")}
    for name, help_ in (("whole chain, no fast help", 0.0), ("whole chain, fast help 2000 MW/Hz", 2000.0), ("whole chain, fast help 4000 MW/Hz", 4000.0)):
        got = [judge(E, D, [seen_rate(second_by_second(e, d, rng, help_)) for e, d in zip(E, D)]) for _ in range(4)]
        out[name] = {"verdicts": [g["verdict"] for g in got], "seen_over_law": round(float(np.mean([g["seen_over_law"] for g in got])), 3),
                     "scatter_ln": round(float(np.mean([g["scatter_ln"] for g in got])), 3)}
    return out


def main():
    ev = registered(LOSSES_ID)["events"]
    E, D = np.array([e["energy_gws"] for e in ev], float), np.array([e["lost_mw"] for e in ev], float)
    if "--forecast" in sys.argv[1:]:
        print(json.dumps(worlds(E, D), indent=1))
        return
    if json.loads(CARD.read_text(encoding="utf-8")).get("status") != "APPROVED":
        raise SystemExit("T063 is not approved; refusing to run")
    if "--fetch" in sys.argv[1:]:
        fetch()
        return
    got = {e["last_full_utc"] + e["cable"]: e["hz"] for e in registered(FREQUENCY_ID)["events"]}
    seen = np.array([seen_rate(got[e["last_full_utc"] + e["cable"]]) for e in ev])
    good = np.isfinite(seen) & (seen > 0)
    out = judge(E[good], D[good], seen[good])
    late = np.array([e["last_full_utc"] >= "2020-10" for e in ev])
    two = np.array([seen_rate(got[e["last_full_utc"] + e["cable"]], 2) for e in ev])
    out["reported_only"] = {"seen_over_law_over_2_s": float(np.exp(np.mean(np.log(two / rate(E, D))[good]))), "losses_left_out": int((~good).sum()), "seen_over_law_before_october_2020": float(np.exp(np.mean(np.log(seen / rate(E, D))[good & ~late]))),
                            "seen_over_law_after": float(np.exp(np.mean(np.log(seen / rate(E, D))[good & late])))}
    out["each"] = [{"utc": e["last_full_utc"], "cable": e["cable"], "seen": round(float(s), 4), "law": round(float(r), 4)} for e, s, r in zip(ev, seen, rate(E, D))]
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
