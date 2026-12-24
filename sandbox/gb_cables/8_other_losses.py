"""Sudden losses of cable flow that T063 did not use, from the 5-minute flows alone (whole cable or a part of it)."""
import collections, csv, datetime as dt, glob, json, os, sys
import numpy as np
from zoneinfo import ZoneInfo
D = 'docs/data/external/grid/gb_cables/'
m = dt.timedelta(minutes=5)
STEP = collections.defaultdict(lambda: 520, INTEW=200, INTIRL=200, INTGRNL=200, INTNSL=350)      # above the scheduled steps of each cable
MOST = dict(INTFR=2009, INTNED=1073, INTNEM=1020, INTIFA2=994, INTNSL=1402, INTELEC=1002, INTVKL=1430, INTGRNL=505, INTEW=504, INTIRL=403)   # 99.9 % of its flow
LEAST = 300
at = lambda s: dt.datetime.fromisoformat(s.replace('Z', '+00:00'))
X = collections.defaultdict(dict)
for fn in glob.glob(D + 'flows/*.csv'):
    c = os.path.basename(fn).split('_')[0]
    for r in csv.reader(open(fn)):
        if r[0] != 'start_utc':
            X[c][at(r[0])] = int(float(r[1]))
energy = {}
for fn in glob.glob(D + 'inertia_*.csv'):
    for r in csv.DictReader(open(fn, encoding='utf-8')):
        if r['Outturn Inertia']:
            d = dt.datetime.fromisoformat(r['Settlement Date'][:10])
            energy[dt.datetime(d.year, d.month, d.day, tzinfo=ZoneInfo('Europe/London')).astimezone(dt.timezone.utc) + dt.timedelta(minutes=30 * (int(float(r['Settlement Period'])) - 1))] = float(r['Outturn Inertia'])
old = [at(e['last_full_utc']) for e in json.load(open(D + 'gb_cable_losses.json'))['events']]
out, why = [], collections.Counter()
for c, x in X.items():
    for t in sorted(x):
        d0 = x.get(t + m)
        if d0 is None or x[t] - d0 < 30:
            continue
        w = [x.get(t + k * m) for k in range(-2, 5)]
        if None in w:
            continue
        a, b, p, d, e, f, g = w
        if max(p - d, d - e) < STEP[c]:
            continue
        hit = None
        for n, after, steps in ((1, (d, e, f), (p - d,)), (2, (e, f, g), (p - d, d - e))):
            if max(after) - min(after) <= 30 and max(steps) >= STEP[c] and min(steps) > 30:
                hit = (n, float(np.median(after)), d); break
        if not hit:
            why['not settled in two steps'] += 1; continue
        if max(a, b, p) - min(a, b, p) > 60:
            why['not steady before'] += 1; continue
        n, left, mid = hit
        if p > 1.03 * MOST[c]:
            why['more than the cable carries: recorder'] += 1; continue
        if p - left < LEAST:
            why['small'] += 1; continue
        if left < -30:
            why['turned to export'] += 1; continue
        zero = [q for q, y in X.items() if q != c and y.get(t, 0) != 0 and y.get(t + n * m) == 0]
        if zero:
            why['another cable goes to exactly 0 at once: recorder'] += 1; continue
        v = [x.get(t + k * m) for k in range(n, 25)]
        if any(i is not None and j is not None and j - i >= STEP[c] for i, j in zip(v, v[1:])):
            why['back in one step within 2 h: recorder'] += 1; continue
        if any(abs(t - o) < dt.timedelta(hours=1) for o in old):
            why['used by T063'] += 1; continue
        k = t + n * m; k = k.replace(minute=k.minute // 30 * 30)
        out.append(dict(last_full_utc=t.strftime('%Y-%m-%dT%H:%MZ'), cable=c, before_mw=p, after_mw=left, lost_mw=p - left, steps=n,
                        clock_s=round(300 * ((mid - left) / (p - left) if n == 2 else 0)), energy_gws=energy.get(k)))
out.sort(key=lambda e: e['last_full_utc'])
print({c: len(x) for c, x in X.items()}); print(len(out), dict(why))
print(collections.Counter(e['cable'] for e in out), sorted(collections.Counter(e['last_full_utc'][:4] for e in out).items()), 'whole', sum(abs(e['after_mw']) <= 30 for e in out))
for e in out:
    print(*e.values())
json.dump(out, open(sys.argv[1], 'w'))
