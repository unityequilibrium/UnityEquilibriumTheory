"""After the run of T063, no verdict: does the fall sit at the moment the cable flow gives, and what does the comparison look like with the hour put right?"""
import csv, datetime as dt, importlib, json, sys
import numpy as np
sys.path.insert(0, '.')
t63 = importlib.import_module('core.03_lanes.persistence.t063_cable_losses')
D = 'docs/data/external/grid/gb_cables/'
ev = json.load(open(D + 'gb_cable_losses.json'))['events']
F = {e['last_full_utc']: e['hz'] for e in json.load(open(D + 'gb_cable_frequency.json'))['events']}
W = {e['last_full_utc']: e['hz'] for e in json.load(open(D + 't063_eight_wide.json'))['events']}
flow = {}
for r in csv.reader(open(D + 'fuelinst_windows.csv')):
    flow.setdefault(r[0], {})[r[1]] = r[2]
def clock(e, hz):
    """Seconds between the largest 5 s fall and the moment given by the share of the lost flow left in the step."""
    h = np.array(hz); k = int(np.argmax(h[:-5] - h[5:])) - 300; part = 0.0
    if e['steps'] == 2:
        t = dt.datetime.fromisoformat(e['last_full_utc'][:-1]) + dt.timedelta(minutes=5)
        part = float(flow[e['cable']][t.strftime('%Y-%m-%dT%H:%M:00Z')]) / e['lost_mw']
    return k - 300 * part
seen, off, kind = [], [], []
for e in ev:
    u = e['last_full_utc']; hz = F[u]; a = 'as run'
    if '2025-04' <= u < '2025-10':                       # tables of April to September 2025: rows one hour late
        hz = W[u][5400 + 3600 - 300:5400 + 3600 + 900]; a = 'hour put right'
    seen.append(t63.seen_rate(hz)); off.append(clock(e, hz)); kind.append(a)
seen, off, kind = map(np.array, (seen, off, kind))
E = np.array([e['energy_gws'] for e in ev]); P = np.array([e['lost_mw'] for e in ev])
good = np.abs(off - np.median(off)) < 90
for a in ('as run', 'hour put right'):
    m = kind == a; print(a, m.sum(), 'offsets', np.percentile(off[m & good], [0, 50, 100]).round(), 'away from the clock', (m & ~good).sum())
print('away:', [(e['last_full_utc'], e['cable'], round(float(o)), round(float(s), 3)) for e, o, s, g in zip(ev, off, seen, good) if not g])
print('all 48, hour put right:', json.dumps(t63.judge(E, P, seen)))
print('those on the clock:', good.sum(), json.dumps(t63.judge(E[good], P[good], seen[good])))
r = seen / t63.rate(E, P); y = np.array([int(e['last_full_utc'][:4]) for e in ev])
print({int(Y): (int((good & (y == Y)).sum()), round(float(np.exp(np.log(r[good & (y == Y)]).mean())), 2)) for Y in sorted(set(y))})
