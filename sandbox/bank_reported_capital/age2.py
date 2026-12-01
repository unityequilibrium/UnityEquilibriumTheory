# level: L0_SPECULATIVE (sandbox): does the hole scale with the recognised loss rate? (gap = rate x age predicts slope 1 in logs)
import numpy as np, age as a
from scipy.stats import spearmanr, theilslopes
X, H = a.X, a.H
for k in ("r2","r4","r8"):
    m=(X[k]>1e-3)&(H>1e-3); s=theilslopes(np.log(H[m]),np.log(X[k][m])); print(k,"log-log slope H vs rate %.3f [%.3f, %.3f]"%(s[0],s[2],s[3]),"n",m.sum())
m=(X["r4"]>1e-3)&(H>1e-3)
for lab,sel in (("2008-10",X["yr"]<=2010),("2011+",X["yr"]>2010),("small",X["A"]<np.median(X["A"])),("large",X["A"]>=np.median(X["A"]))):
    q=m&sel; print(lab,"slope %.3f"%theilslopes(np.log(H[q]),np.log(X["r4"][q]))[0],"rho H,r4 %+.3f"%spearmanr(H[q],X["r4"][q])[0],"rho H,bad %+.3f"%spearmanr(H[q],X["bad"][q])[0], q.sum())
# noise in the rate alone attenuates the slope: reliability from r over quarters 1-4 vs 5-8 (needs r8): r(5-8)=2*r8-r4
r58=2*X["r8"]-X["r4"]; q=m&(r58>1e-3); print("rank corr of the rate in the last year and the year before %.3f"%spearmanr(X["r4"][q],r58[q])[0])
tot=H+X["rec"]; print("rho(H, recognised 3 yr) %+.3f"%spearmanr(H,X["rec"])[0])
