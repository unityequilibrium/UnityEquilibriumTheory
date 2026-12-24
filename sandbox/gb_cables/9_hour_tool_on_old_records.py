"""Does hour_of of T064 find the known shift in records of T063 that were already read? No loss of T064 is touched."""
import datetime as dt, importlib, json, sys, urllib.parse, urllib.request
sys.path.insert(0, '.')
t64 = importlib.import_module('core.03_lanes.persistence.t064_other_losses')
for e in json.load(open('docs/data/external/grid/gb_cables/t063_eight_wide.json'))['events']:
    t = dt.datetime.fromisoformat(e['last_full_utc'][:-1]); q = t - dt.timedelta(minutes=30)            # 30 min inside the three hours read before
    u = urllib.parse.urlencode(dict(measurementDateTimeFrom=q.strftime('%Y-%m-%dT%H:%MZ'), measurementDateTimeTo=(q + dt.timedelta(minutes=30)).strftime('%Y-%m-%dT%H:%MZ'), format='json'))
    with urllib.request.urlopen(urllib.request.Request('https://data.elexon.co.uk/bmrs/api/v1/datasets/FREQ?' + u, headers={'User-Agent': 'research-client'}), timeout=40) as r:
        ref = json.load(r)['data']
    other = {int((dt.datetime.fromisoformat(x['measurementTime'][:-1]) - q).total_seconds()): float(x['frequency']) for x in ref}
    other = {k: v for k, v in other.items() if 0 <= k <= 1799}
    k0 = 5400 - 1800                                                                                    # index of q in the record
    own = [None] * 0 + e['hz'][k0 - 3600:k0 + 1800 + 3600 + 1]
    import numpy as np
    at = np.array(sorted(other)); o = np.array(e['hz']); w = np.array([other[a] for a in at])
    print(e['last_full_utc'], len(other), 'rms by shift', {s: round(float(np.sqrt(np.mean((o[k0 + at + s] - w) ** 2))), 4) for s in (-3600, 0, 3600) if 0 <= k0 + s and k0 + s + 1800 <= len(o)}, 'found', t64.hour_of(own, other) if len(own) >= 9000 and k0 >= 3600 else '-')
