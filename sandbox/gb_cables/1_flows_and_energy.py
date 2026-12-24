import json,csv,sys,re,urllib.request,urllib.parse
from concurrent.futures import ThreadPoolExecutor
out=sys.argv[1]; N='https://api.neso.energy/api/3/action/'
def j(a,**q):
    for k in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(N+a+'?'+urllib.parse.urlencode(q),headers={'User-Agent':'research-client'}),timeout=60) as r: return json.load(r)['result']
        except Exception as e: err=e
    raise SystemExit(f'{a} {q}: {err}')
def grab(t):
    name,r=t; rows=[]; off=0; fields=None
    while True:
        d=j('datastore_search',resource_id=r['id'],limit=16000,offset=off,sort='_id'); fields=fields or [f['id'] for f in d['fields']]
        rows+=d['records']; off+=16000
        if len(d['records'])<16000: break
    fn=f'{out}/{name}.csv'
    with open(fn,'w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fields); w.writeheader(); w.writerows(rows)
    return name,len(rows),d.get('total')
T=[('inertia_'+r['name'][-9:],r) for r in j('package_show',id='system-inertia')['resources']]
T+=[('demand_'+m.group(),r) for r in j('package_show',id='historic-demand-data')['resources'] if (m:=re.search(r'20(1[7-9]|2\d)',r['name'])) and r['datastore_active']]
with ThreadPoolExecutor(4) as p:
    for x in p.map(grab,T): print(*x,flush=True)
