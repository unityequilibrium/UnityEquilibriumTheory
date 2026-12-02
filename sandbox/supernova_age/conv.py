# level: L0_SPECULATIVE (sandbox; not citable as a claim)
import numpy as np, massstep as m, snage as s
np.set_printoptions(precision=3, suppress=True)
for dt in (.01,.005,.0025):
    tr=m.tracks(dt=dt); r=m.epoch(tr,0.,"C14",s.schechter); r2=m.epoch(tr,.875,"C14",m.dsch(m.TOM[.875])); print(dt, r[0][0], r2[0][0], r[1][0])
tr=m.tracks(); print("no mass noise", m.epoch(tr,0.,"C14",s.schechter,noise=0)[0][0])
for sig in (1.5,1.1):
    tr=m.tracks(sig=sig); ts=s.tracks(sig=sig)
    for k,kk in (("C14",(-1.,.3)),((-1.13,.04),(-1.13,.04))):
        st=m.epoch(tr,0.,k,s.schechter)[0][0]; r,q=s.hosts(ts,kk[1],kk[0],[1.]); sl=s.slope(r[q,1],r[q,2],r[q,4]); print(sig,k,"step .030/prog %.3f  step with host slope converted %.3f  correction unconverted %.3f converted %.3f"%(.03*st,.03*st/sl,.03*m.cosmic(k)[0][0],.03*m.cosmic(k)[0][0]/sl))
