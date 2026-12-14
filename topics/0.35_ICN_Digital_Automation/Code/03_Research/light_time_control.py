"""Can one controller steer pods across the solar system with 5-15 ms latency? (topic 0.35, 2026-12-13).

1. One-way light time from Earth to the Moon, Mars and Jupiter at closest and farthest approach, circular coplanar
   orbits with mean radii [recall].
2. Distance a pod moving at 0.01 c (the legacy controller's lowest speed) covers during one command round trip.
3. Kinetic energy per kilogram at 0.01 c and 0.1 c, relativistic, in kilotonnes of TNT (4.184e12 J [recall]).
Not UET-distinct: the speed of light and special relativity. Note: Doc/NOTE_LIGHT_TIME_CONTROL_2026-12-13.md.
"""
import numpy as np

C, AU = 2.99792458e8, 1.495978707e11
MOON_KM = 384400.0                      # mean Earth-Moon distance [recall]
ORBIT_AU = {"Mars": 1.524, "Jupiter": 5.203}  # mean orbital radii [recall]
KT_TNT = 4.184e12

def kinetic_per_kg(beta):
    return (1 / np.sqrt(1 - beta ** 2) - 1) * C ** 2

if __name__ == "__main__":
    print(f"Moon one-way {MOON_KM*1e3/C:.2f} s (legacy latency 0.005-0.015 s)")
    for name, r in ORBIT_AU.items():
        near, far = (r - 1) * AU / C, (r + 1) * AU / C
        print(f"{name} one-way {near/60:.1f}-{far/60:.1f} min; at 0.01 c a pod moves "
              f"{2*near*0.01*C/1e3:.2e}-{2*far*0.01*C/1e3:.2e} km in one round trip")
    for beta in (0.01, 0.1):
        print(f"kinetic energy at {beta} c: {kinetic_per_kg(beta)/KT_TNT:.1f} kt TNT per kg")
