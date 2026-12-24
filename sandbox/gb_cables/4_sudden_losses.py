import json,sys,datetime as dt,collections,csv,glob
import numpy as np
from zoneinfo import ZoneInfo
S,D=sys.argv[1:3]; m=dt.timedelta(minutes=5); X=collections.defaultdict(dict)
for l in open(S+'/five.jsonl'):
    r=json.loads(l)
    for t,g,_ in r['x']: X[r['key'][1]][dt.datetime.fromisoformat(t.replace('Z','+00:00'))]=g
inert={}
for fn in glob.glob(D+'/inertia_*.csv'):
    for r in csv.DictReader(open(fn,encoding='utf-8')):
        if r['Outturn Inertia']:
            d=dt.datetime.fromisoformat(r['Settlement Date'][:10]); q=dt.datetime(d.year,d.month,d.day,tzinfo=ZoneInfo('Europe/London')).astimezone(dt.timezone.utc)+dt.timedelta(minutes=30*(int(float(r['Settlement Period']))-1)); inert[q]=float(r['Outturn Inertia'])
ev=[]
for c,x in X.items():
    for t in sorted(x):
        w=[x.get(t+k*m) for k in range(-1,5)]
        if None in w: continue
        b,p,d,e,f,g=w
        if abs(b-p)>60: continue
        for n,after,steps in ((1,(d,e,f),(p-d,)),(2,(e,f,g),(p-d,d-e))):
            if max(after)-min(after)<=30 and max(steps)>=520 and (n==1 or min(steps)>30):
                h=(t+n*m); h=h.replace(minute=h.minute//30*30); ev.append((t.isoformat()[:16],c,p-float(np.median(after)),inert.get(h),n)); break
ev=sorted(set(ev));
print('sudden losses',len(ev),collections.Counter(e[1] for e in ev),sorted(collections.Counter(e[0][:4] for e in ev).items()))
g=[e for e in ev if e[3]]; H=np.array([e[3] for e in g]); P=np.array([e[2] for e in g])
print('with energy',len(g),'H',H.min(),H.max(),'P',P.min(),P.max(),'sd ln',np.log(H).std().round(3),np.log(P).std().round(3),'corr',np.corrcoef(np.log(H),np.log(P))[0,1].round(2),'law Hz/s',(50*P/2000/H).min().round(3),(50*P/2000/H).max().round(3))
json.dump(g,open(S+'/events.json','w'))
rng=np.random.default_rng(3); h,p=np.log(H),np.log(P); lw=p-h; sp=lambda y,q:np.sqrt(np.mean((y-q-np.mean(y-q,axis=1,keepdims=True))**2,axis=1))
for sub,idx in (('all',np.arange(len(g))),('before 2020-10',np.array([i for i,e in enumerate(g) if e[0]<'2020-10'])),('random 30',rng.choice(len(g),min(30,len(g)),False))):
  for truth,q in (('law',lw),('store does not matter',p),('deficit does not matter',-h),('one rate',0*h)):
    for s in (.2,.3):
        y=q[idx]+s*rng.normal(size=(6000,len(idx))); L=sp(y,lw[idx]); A=[sp(y,k[idx]) for k in (p,-h,0*h)]; n=len(idx)
        win=[np.mean(n*np.log((a/L)**2)>4) for a in A]; print(f'{sub:15} n={n:2} truth: {truth:24} scatter {s}  law beats store/deficit/one by >4: ',np.round(100*np.array(win)).astype(int),' all three',int(round(100*np.mean(np.all([n*np.log((a/L)**2)>4 for a in A],axis=0)))))
