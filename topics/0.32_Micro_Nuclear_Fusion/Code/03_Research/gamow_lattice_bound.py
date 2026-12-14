"""Upper bound on p-B11 and D-D fusion power in a solid at rest with electron screening U_e (topic 0.32, 2026-12-13).

Generous assumption: every proton collides at E = U_e all the time. sigma = S/E exp(-2 pi eta),
eta = Z1 Z2 alpha sqrt(mu c^2 / 2E). S-factors are recalled values (p-B11 2e5 keV b, D-D 55 keV b), not re-checked.
Not UET-distinct: standard Gamow tunnelling. Note: Doc/NOTE_LATTICE_BARRIER_P_B11_2026-12-13.md.
"""
import math
alpha=1/137.036; amu=931.494e3 # keV
def rate(Z1,Z2,A1,A2,S_keVb,E,n2=1e23):
    mu=A1*A2/(A1+A2)*amu
    eta=Z1*Z2*alpha*math.sqrt(mu/(2*E))
    sig=S_keVb/E*math.exp(-2*math.pi*eta)*1e-24 # cm2
    v=math.sqrt(2*E/mu)*3e10
    return 2*math.pi*eta, sig, n2*sig*v
Q={'pB11':8.68e3*1.602e-16,'DD':3.65e3*1.602e-16} # J per reaction (avg DD ~3.65 MeV)
for name,(Z1,Z2,A1,A2,S) in {'pB11':(1,5,1,11,2e5),'DD':(1,1,2,2,55)}.items():
    print(name)
    for E in [0.3,1,3,10,30,100,300]:
        g,s,r=rate(Z1,Z2,A1,A2,S,E)
        P=r*1e22*Q[name]  # W/cm3 if 1e22 protons/cm3 all at E
        print(f"  E={E:6} keV 2pi eta={g:8.1f} sigma={s:.2e} cm2 rate/proton={r:.2e}/s P={P:.2e} W/cm3")
lo,hi=3.0,10.0
for _ in range(60):
    m=(lo*hi)**0.5
    _,_,r=rate(1,5,1,11,2e5,m); P=r*1e22*Q['pB11']
    lo,hi=(m,hi) if P<1 else (lo,m)
print("pB11 E for 1 W/cm3:",round(m,2),"keV")
