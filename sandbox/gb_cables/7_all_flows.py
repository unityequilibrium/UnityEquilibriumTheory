"""Flow of every cable that feeds Great Britain, 5-minute values, April 2017 to November 2026, into one compact csv a cable (git-ignored)."""
import datetime as dt, gzip, json, os, sys, time, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor
D = 'docs/data/external/grid/gb_cables/flows/'
os.makedirs(D, exist_ok=True)
FROM = dict(INTFR='2017-04', INTNED='2017-04', INTNEM='2019-01', INTIFA2='2021-01', INTNSL='2021-09', INTELEC='2022-02', INTVKL='2023-12', INTGRNL='2024-12', INTEW='2017-04', INTIRL='2017-04')
def months(a, b='2026-12'):
    y, m = map(int, a.split('-'))
    while f'{y}-{m:02d}' < b:
        yield y, m
        y, m = (y, m + 1) if m < 12 else (y + 1, 1)
wire = 0
def get(j):
    global wire
    c, (y, m) = j; fn = f'{D}{c}_{y}-{m:02d}.csv'
    if os.path.exists(fn):
        return 0
    a = dt.datetime(y, m, 1); b = dt.datetime(y + m // 12, m % 12 + 1, 1)
    q = urllib.parse.urlencode(dict(publishDateTimeFrom=a.strftime('%Y-%m-%dT00:00Z'), publishDateTimeTo=b.strftime('%Y-%m-%dT00:10Z'), fuelType=c))
    for k in range(6):
        try:
            with urllib.request.urlopen(urllib.request.Request('https://data.elexon.co.uk/bmrs/api/v1/datasets/FUELINST/stream?' + q, headers={'User-Agent': 'research-client', 'Accept-Encoding': 'gzip'}), timeout=60) as r:
                raw = r.read(); wire += len(raw)
                rows = json.loads(gzip.decompress(raw) if r.headers.get('Content-Encoding') == 'gzip' else raw)
            x = sorted({(v['startTime'], v['generation']) for v in rows})
            open(fn, 'w', newline='\n').write('start_utc,mw\n' + ''.join(f'{t},{g}\n' for t, g in x))
            return len(x)
        except Exception as e:
            err = e; time.sleep(3 * (k + 1))
    print(fn, err, flush=True); return -1
J = [(c, m) for c, a in FROM.items() for m in months(a)]
with ThreadPoolExecutor(5) as p:
    n = list(p.map(get, J))
print(len(J), 'files', sum(v < 0 for v in n), 'failed', round(wire / 1e6, 1), 'MB received')
