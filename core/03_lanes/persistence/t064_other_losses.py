"""Test Card T064: do losses that T063 did not use fall at the moment the cable gives, and in step with what was lost over what is stored?

T063 FAILED: six of its records were read an hour off, two were probably no sudden losses. The law is the same, no term is added, and the losses
are new: mostly half of the cable to France, some whole small cables. This is the one rescue of this line (STANDARD 16.4).

    -df/dt = f0 D/(2 E)       D: flow lost (Elexon)   E: energy of the turning machines (NESO), at the very start

The field's swing equation (AI_FROM_FIELD; Wright et al. 2024 compared it with such losses). A pass is a check of consistency.

What T063 taught, fixed here before any record is read:
  clock 1   the hour of each monthly table is set by a second record of the same frequency (Elexon, every 15 s) in a quiet half hour three hours
            before the loss; where there is none, only tables whose first row is labelled 01:00 in summer time, or winter months, are used
  clock 2   the largest fall over 5 s in the 20 minutes must sit within 60 s of the moment given by the flow; otherwise the record is no sudden
            loss and is left out; if more than a fifth are left out, the card is INCONCLUSIVE
  size      load and batteries answer within the second, so the seen fall may be slower than the law (0.72 of it in the 46 good records of T063),
            never faster: the band for a pass is 0.55 to 1.15 of the law, wider below than in T063
Rivals and shape as in T063. `--forecast` runs made-up worlds; `--fetch` and the comparison refuse to run unless T064 is APPROVED.
"""

from __future__ import annotations

import calendar
import datetime as dt
import importlib
import json
import sys
import time
import urllib.parse
import urllib.request

import numpy as np

if __package__ in (None, ""):
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
t63 = importlib.import_module("core.03_lanes.persistence.t063_cable_losses")
rate, seen_rate, registered, row_of = t63.rate, t63.seen_rate, t63.registered, t63.row_of
CARD = t63.ROOT / "docs/standard/tests/T064.json"
LOSSES_ID, FREQUENCY_ID = "GB_CABLE_LOSSES_OTHER", "GB_CABLE_FREQUENCY_OTHER"
BEFORE, AFTER = t63.BEFORE, t63.AFTER
LATE, NEAR = 290, 60                                        # the flow value labelled t covers t + 5 min on; seen in T063: 255 to 317 s
LOW, HIGH, TOO_LOW, TOO_HIGH = np.log(0.55), np.log(1.15), np.log(0.40), np.log(1.40)
SCATTER, CLEAR, ENOUGH, LEFT_OUT = 0.35, 4.0, 20, 0.2


def on_the_clock(hz, clock_s):
    """Is the largest fall over 5 s of the record within NEAR seconds of the moment given by the flow?"""
    f = np.array([np.nan if v is None else v for v in hz], float)
    if len(f) != BEFORE + AFTER or not np.isfinite(f).all():
        return False
    return abs(int(np.argmax(f[:-5] - f[5:])) - BEFORE - clock_s - LATE) <= NEAR


def hour_of(own, other, close=0.02):
    """Shift of a table in seconds (0, 3600 or -3600), or None. own: every second from 1 h before to 1 h after; other: {second: Hz}."""
    own = np.array([np.nan if v is None else v for v in own], float)
    other = {s: v for s, v in other.items() if 48 < v < 52}                   # gaps of the second record read 0
    at = np.array(sorted(other))
    if len(at) < 60:
        return None
    off = {s: float(np.sqrt(np.mean((own[at + 3600 + s] - np.array([other[a] for a in at])) ** 2))) for s in (-3600, 0, 3600)}
    best, second = sorted(off, key=off.get)[:2]
    return best if off[best] <= close and off[second] >= max(2 * off[best], 0.01) else None


def judge(E, D, seen, asked):
    """asked: number of losses whose record was read; those left out by clock 2 are not in E, D, seen."""
    E, D, seen = (np.asarray(v, float) for v in (E, D, seen))
    y, n = np.log(seen), len(seen)
    spread = lambda g: float(np.std(y - g))
    law, mean = spread(np.log(rate(E, D))), float(np.mean(y - np.log(rate(E, D))))
    lead = {k: n * float(np.log((spread(g) / law) ** 2)) for k, g in
            (("store_does_not_matter", np.log(D)), ("deficit_does_not_matter", -np.log(E)), ("one_rate", np.zeros(n)))}
    if n < ENOUGH or asked - n > LEFT_OUT * asked:
        verdict = "INCONCLUSIVE"
    elif not TOO_LOW <= mean <= TOO_HIGH or min(lead.values()) < -CLEAR:
        verdict = "FAIL"
    elif LOW <= mean <= HIGH and law <= SCATTER and min(lead.values()) > CLEAR:
        verdict = "PASS"
    else:
        verdict = "INCONCLUSIVE"
    return {"losses": n, "read": asked, "seen_over_law": float(np.exp(mean)), "scatter_ln": law, "lead_over_rivals": lead, "verdict": verdict}


def fetch():
    def get(url, **q):
        for k in range(5):
            try:
                req = urllib.request.Request(url + "?" + urllib.parse.urlencode(q), headers={"User-Agent": "research-client"})
                with urllib.request.urlopen(req, timeout=90) as r:
                    return json.load(r)
            except OSError as e:
                err = e
                time.sleep(2 * k)
        raise SystemExit(f"{url}: {err}")

    api = "https://api.neso.energy/api/3/action/"
    tables = {r["name"]: r["id"] for r in get(api + "package_show", id="system-frequency-data")["result"]["resources"]}
    out = []
    for e in registered(LOSSES_ID)["events"]:
        t = dt.datetime.fromisoformat(e["last_full_utc"].rstrip("Z"))
        name = f"{calendar.month_name[t.month]} {t.year}"
        rid = next(v for k, v in tables.items() if k.startswith(name))

        def rows(start, n):
            return get(api + "datastore_search", resource_id=rid, limit=n, offset=row_of(start), sort="_id", fields="_id,dtm,f")["result"]

        first = rows(dt.datetime(t.year, t.month, 1), 1)
        quiet = t - dt.timedelta(hours=3)
        shift, how = None, "no second record and no clear label"
        ref = get("https://data.elexon.co.uk/bmrs/api/v1/datasets/FREQ", measurementDateTimeFrom=quiet.strftime("%Y-%m-%dT%H:%MZ"),
                  measurementDateTimeTo=(quiet + dt.timedelta(minutes=30)).strftime("%Y-%m-%dT%H:%MZ"), format="json")["data"]
        whole = first["total"] == calendar.monthrange(t.year, t.month)[1] * 86400
        if whole and ref:
            other = {int((dt.datetime.fromisoformat(r["measurementTime"].rstrip("Z")) - quiet).total_seconds()): float(r["frequency"]) for r in ref}
            own = [None if r["f"] is None else float(r["f"]) for r in rows(quiet - dt.timedelta(hours=1), 9001 + 60)["records"]]
            shift, how = hour_of(own, {k: v for k, v in other.items() if 0 <= k <= 1800}), "second record"
        elif whole and (first["records"][0]["dtm"][11:13] == "01" or t.month in (11, 12, 1, 2) or (t.month == 3 and t.day < 25)):
            shift, how = 0, "label"
        hz = []
        if shift is not None:
            got = rows(t + dt.timedelta(seconds=shift - BEFORE), BEFORE + AFTER)["records"]
            hz = [None if r["f"] is None else float(r["f"]) for r in got]
        out.append({"last_full_utc": e["last_full_utc"], "cable": e["cable"], "shift_s": shift, "hour_from": how, "hz": hz})
        print(e["last_full_utc"], shift, how, len(hz), flush=True)
    body = {"source": "NESO System Frequency Data, one value a second; hour of each table set against Elexon FREQ", "window_s": [-BEFORE, AFTER], "events": out}
    (t63.DATA / "gb_cable_frequency_other.json").write_text(json.dumps(body, separators=(",", ":")).replace('{"last', '\n{"last') + "\n", encoding="utf-8", newline="\n")


def worlds(E, D, year, draws=6000, seed=64):
    rng = np.random.default_rng(seed)
    n, law = len(E), rate(E, D)
    drift = np.interp(year, [2019, 2026], [0.90, 0.64])
    base = {"law": law, "law, slower with the years as in T063": law * drift, "law, seen at a third": law / 3,
            "store does not matter": 0.75 * rate(np.exp(np.log(E).mean()), D), "deficit does not matter": 0.75 * rate(E, np.exp(np.log(D).mean())),
            "one rate": np.full(n, 0.75 * np.exp(np.log(law).mean()))}
    out = {}
    for name, r in base.items():
        for s in (0.2, 0.3):
            got = []
            for _ in range(draws):
                k = rng.permutation(n)[:n - rng.binomial(n, 0.05)]                   # a few records are left out by the clock
                got.append(judge(E[k], D[k], r[k] * np.exp(rng.normal(0, s, len(k))), n)["verdict"])
            out[f"{name}, scatter {s}"] = {v: round(got.count(v) / draws, 3) for v in ("PASS", "INCONCLUSIVE", "FAIL")}
    for help_ in (0.0, 2000.0, 4000.0):
        got = [judge(E, D, [seen_rate(t63.second_by_second(e, d, rng, help_)) for e, d in zip(E, D)], n) for _ in range(6)]
        out[f"whole chain, fast help {help_:.0f} MW/Hz"] = {"verdicts": [g["verdict"] for g in got], "seen_over_law": round(float(np.mean([g["seen_over_law"] for g in got])), 3)}
    return out


def main():
    ev = registered(LOSSES_ID)["events"]
    E, D = np.array([e["energy_gws"] for e in ev], float), np.array([e["lost_mw"] for e in ev], float)
    if "--forecast" in sys.argv[1:]:
        print(json.dumps(worlds(E, D, np.array([int(e["last_full_utc"][:4]) for e in ev])), indent=1))
        return
    if json.loads(CARD.read_text(encoding="utf-8")).get("status") != "APPROVED":
        raise SystemExit("T064 is not approved; refusing to run")
    if "--fetch" in sys.argv[1:]:
        fetch()
        return
    got = {e["last_full_utc"] + e["cable"]: e for e in registered(FREQUENCY_ID)["events"]}
    rec = [got[e["last_full_utc"] + e["cable"]] for e in ev]
    read = np.array([len(r["hz"]) == BEFORE + AFTER for r in rec])
    good = np.array([on_the_clock(r["hz"], e["clock_s"]) for r, e in zip(rec, ev)])
    seen = np.array([seen_rate(r["hz"]) for r in rec])
    out = judge(E[good], D[good], seen[good], int(read.sum()))
    out["without_a_known_hour"] = int((~read).sum())
    out["each"] = [{"utc": e["last_full_utc"], "cable": e["cable"], "lost_mw": e["lost_mw"], "shift_s": r["shift_s"], "on_the_clock": bool(g),
                    "seen": None if not np.isfinite(s) else round(float(s), 4), "law": round(float(q), 4)} for e, r, g, s, q in zip(ev, rec, good, seen, rate(E, D))]
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
