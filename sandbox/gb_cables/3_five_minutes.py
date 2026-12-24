import json,sys,os,time,urllib.request,urllib.parse,urllib.error,datetime as dt
from concurrent.futures import ThreadPoolExecutor
S=sys.argv[1]; C=json.load(open(S+'/cand.json')); O=S+'/five.jsonl'
F=dict(BRITNED='INTNED',EAST_WEST='INTEW',ELECLINK='INTELEC',GREENLINK='INTGRNL',IFA='INTFR',IFA2='INTIFA2',NEMO='INTNEM',NSL='INTNSL',VIKING='INTVKL')
have={tuple(json.loads(l)['key']) for l in open(O)} if os.path.exists(O) else set()
todo=[c for c in C if (c[0],c[1]) not in have]; print('todo',len(todo)); T0=time.time(); nb=0
def get(c):
    global nb
    if time.time()-T0>560: return None
    t=dt.datetime.fromisoformat(c[0]); f=lambda x:x.strftime('%Y-%m-%dT%H:%MZ')
    u='https://data.elexon.co.uk/bmrs/api/v1/datasets/FUELINST?'+urllib.parse.urlencode(dict(publishDateTimeFrom=f(t-dt.timedelta(minutes=35)),publishDateTimeTo=f(t+dt.timedelta(minutes=70)),fuelType=F[c[1]],format='json'))
    for k in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'research-client'}),timeout=30) as r: b=r.read()
            nb+=len(b); return dict(key=c[:2],x=sorted((r['startTime'],r['generation'],r['fuelType']) for r in json.loads(b)['data']))
        except urllib.error.HTTPError as e:
            if e.code==429: time.sleep(5*(k+1))
            else: return dict(key=c[:2],x=[],err=e.code)
        except Exception: time.sleep(1)
with open(O,'a') as o, ThreadPoolExecutor(6) as p:
    n=0
    for r in p.map(get,todo):
        if r: o.write(json.dumps(r)+'\n'); n+=1
print('got',n,'MB',nb/1e6,'s',time.time()-T0)
