"""After the run of T063, no verdict: where is the fall in the 8 records that showed none? Reads 1.5 h before and after each."""
import calendar, datetime as dt, json, sys, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor
D = 'docs/data/external/grid/gb_cables/'
N = 'https://api.neso.energy/api/3/action/'
def ask(a, **q):
    for _ in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(N + a + '?' + urllib.parse.urlencode(q), headers={'User-Agent': 'research-client'}), timeout=60) as r:
                return json.load(r)['result']
        except OSError as e:
            err = e
    raise SystemExit(str(err))
T = {r['name']: r['id'] for r in ask('package_show', id='system-frequency-data')['resources']}
bad = [e['utc'] for e in json.load(open(D + 't063_run_output.json'))['each'] if e['seen'] < 0.03]
def one(u):
    t = dt.datetime.fromisoformat(u.rstrip('Z')); s = t - dt.timedelta(seconds=5400)
    rid = next(v for k, v in T.items() if k.startswith(f'{calendar.month_name[t.month]} {t.year}'))
    d = ask('datastore_search', resource_id=rid, limit=10800, offset=int((s - dt.datetime(s.year, s.month, 1)).total_seconds()), sort='_id', fields='_id,dtm,f')['records']
    return {'last_full_utc': u, 'first_label': d[0]['dtm'], 'hz': [None if r['f'] is None else float(r['f']) for r in d]}
with ThreadPoolExecutor(4) as p:
    out = list(p.map(one, bad))
open(D + 't063_eight_wide.json', 'w', newline='\n').write(json.dumps({'source': 'NESO System Frequency Data, read after the run of T063', 'window_s': [-5400, 5400], 'events': out}, separators=(',', ':')).replace('{"last', '\n{"last') + '\n')
print(len(out), [len(o['hz']) for o in out])
