"""How far apart must the sheets of a Whipple-type front be at 0.01 c? (topic 0.35, 2026-12-14).

Follows shield_erosion_per_au.py (average wear is small; rare large grains set the design).
1. Energy per atom: a carbon atom at v = 0.01 c carries m v^2 / 2 = 560 keV, far above any bond (eV), so grain and
   sheet turn to a hot plasma, not fragments.
2. Grain (mass m) hits an equal-mass plug of the first sheet [AI choice; Whipple designs use sheet thickness of
   order the grain size]. Momentum: the cloud moves on at v/2. Inelastic loss: internal energy m v^2 / 4,
   i.e. v^2 / 8 per kg of cloud; expansion speed u = sqrt(2 x v^2/8) = v/2, so the cloud spreads in a cone of
   half-angle atan(u / (v/2)) = 45 degrees, the same as at 7 km/s: the geometry does not depend on v.
3. Rear wall at distance S receives the cloud's energy E = m v^2 / 2 spread over pi (S tan 45)^2 (cone case),
   or half of E over 2 pi S^2 if the plasma radiates isotropically (radiation case; at ~1e5 eV per atom much of
   it leaves as X-rays [AI inference]).
4. S needed so the energy per area would vaporise at most 1 mm of graphite (H_sub 59.7 MJ/kg, 2.2 g/cm^3
   [recall]; 1 mm is an AI choice).
Not UET-distinct: momentum and energy conservation. Note: Doc/NOTE_WHIPPLE_SPACING_AT_001C_2026-12-14.md.
"""
import math
C, AMU, EV = 2.99792458e8, 1.66053907e-27, 1.602176634e-19
V = 0.01 * C
H_SUB_C, RHO_C, DEPTH = 716.7e3 / 12.011e-3, 2200.0, 1e-3

def cloud(m_kg, plug_ratio=1.0):
    """Return cloud speed, expansion speed and cone half-angle (deg) for a grain hitting a plug of mass ratio x m."""
    mt = m_kg * (1 + plug_ratio)
    vc = V * m_kg / mt
    e_int = 0.5 * V ** 2 * m_kg * (m_kg * plug_ratio) / mt
    u = math.sqrt(2 * e_int / mt)
    return vc, u, math.degrees(math.atan(u / vc))

def spacing(m_kg, mode):
    e = 0.5 * m_kg * V ** 2
    areal_limit = DEPTH * RHO_C * H_SUB_C   # J/m^2
    if mode == "cone":
        return math.sqrt(e / (math.pi * areal_limit))
    return math.sqrt(0.5 * e / (2 * math.pi * areal_limit))

if __name__ == "__main__":
    print(f"energy per carbon atom: {0.5*12.011*AMU*V**2/EV/1e3:.0f} keV")
    for r in (0.5, 1.0, 2.0):
        vc, u, th = cloud(1e-9, r)
        print(f"plug/grain {r}: cloud {vc/1e3:.0f} km/s, expansion {u/1e3:.0f} km/s, half-angle {th:.0f} deg")
    print(f"rear-wall limit {DEPTH*RHO_C*H_SUB_C:.2e} J/m^2 (1 mm graphite)")
    for m_g in (1e-6, 1e-3, 1e-1):
        m = m_g * 1e-3
        print(f"grain {m_g:.0e} g ({0.5*m*V**2:.1e} J): S cone {spacing(m,'cone'):.3f} m, S radiation {spacing(m,'rad'):.3f} m")
