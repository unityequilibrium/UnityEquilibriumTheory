import csv,glob,sys,collections,datetime as dt,json
import numpy as np
from zoneinfo import ZoneInfo
D=sys.argv[1]; L=ZoneInfo('Europe/London'); U=dt.timezone.utc
def day(s):
    s=s[:10]
    for f in ('%Y-%m-%d','%d-%b-%Y','%d-%b-%y','%d/%m/%Y'):
        try: return dt.datetime.strptime(s if f!='%d-%b-%Y' else s0,f).date()
        except ValueError: pass
    raise ValueError(s0)
rows={}
for fn in sorted(glob.glob(D+'/demand_*.csv')):
    for r in csv.DictReader(open(fn,encoding='utf-8')):
        s0=r['SETTLEMENT_DATE']; d=day(s0); t=dt.datetime(d.year,d.month,d.day,tzinfo=L).astimezone(U)+dt.timedelta(minutes=30*(int(float(r['SETTLEMENT_PERIOD']))-1))
        rows[t]={k[:-5]:float(v) for k,v in r.items() if k.endswith('_FLOW') and v not in ('',None)}
T=sorted(rows); print(T[0],T[-1],len(T)); cab=sorted({k for r in rows.values() for k in r}); print(cab)
H=dt.timedelta(minutes=30); C=[]
for c in cab:
    n=z=0
    for t in T:
        a,b,e=(rows.get(t+k*H,{}).get(c) for k in (-1,0,1))
        if None in (a,b,e) or t<dt.datetime(2017,4,1,tzinfo=U): continue
        if a-e>=400 and a>=b-20 and b>=e-20:
            n+=1
            if abs(e)<=30: z+=1; C.append((t.isoformat(),c,a,b,e))
    print(c,'falls of 400+ MW in an hour',n,'to about zero',z)
json.dump(C,open(sys.argv[2],'w')); print(len(C)); print(collections.Counter(x[0][:4] for x in C))
