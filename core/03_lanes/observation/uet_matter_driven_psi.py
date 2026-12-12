"""Sandbox (no claim): how far does a massless psi move if matter alone drives it, with the coupling at the T051 MICROSCOPE bound?

Note: core/NOTE_MATTER_DRIVEN_PSI_2026-12-12.md. [AI sketch] Field class: matter-driven dilaton motion (Damour-Nordtvedt 1993,
Damour-Polyakov 1994 [recall]). Klein-Gordon in N = ln a, phi in reduced Planck units, no potential:
    phi'' + (3 + dlnH/dN) phi' = -3 Omega_m(N) beta_eff
beta_N = sqrt(alpha/2) with alpha the T051 bound at lambda >= 1e8 m; route B: beta_s = beta_N / 0.30 (nucleon mass moves 0.30 as
fast as s, wave NP3); dln s = beta_s dphi. Cosmology values are [recall] (Planck 2018-like). Not UET-distinct.
Two AI cases for what drives psi: baryons only, or dark matter with the full s charge plus baryons.
"""
import numpy as np
from scipy.integrate import solve_ivp
Om,Ob,Or,H0=0.315,0.049,9.1e-5,67.4
OL=1-Om-Or; Oc=Om-Ob
alpha=(1.911e-15/5.1198e-10)**2        # T051 strength at lambda>=1e8 m (nucleon-nucleon)
bN=np.sqrt(alpha/2); bs=bN/0.30         # route B: nucleon mass moves 0.30 as fast as s
def E2(N): a=np.exp(N); return Om/a**3+Or/a**4+OL
def dlnE(N):
    a=np.exp(N); return 0.5*(-3*Om/a**3-4*Or/a**4)/E2(N)
def run(beff):
    def f(N,y):
        a=np.exp(N); om=Om/a**3/E2(N)
        return [y[1], -(3+dlnE(N))*y[1]-3*om*beff]
    N0=np.log(1/(1+4e8)); s=solve_ivp(f,[N0,0],[0,0],rtol=1e-10,atol=1e-16,dense_output=True)
    phi=s.sol
    dls_bbn=bs*(phi(0)[0]-phi(N0)[0])
    dls_oklo=bs*(phi(0)[0]-phi(np.log(1/(1+0.14)))[0])  # z~0.14 for 1.8 Gyr [recall]
    H0yr=H0/3.0857e19*3.156e7
    drift=bs*phi(0)[1]*H0yr
    return dls_bbn,dls_oklo,drift
print('alpha',alpha,'beta_N',bN,'beta_s',bs)
for name,beff in [('baryons only',bN*Ob/Om),('DM full + baryons',(Oc*bs+Ob*bN)/Om)]:
    print(name, ['%.2e'%x for x in run(beff)])
