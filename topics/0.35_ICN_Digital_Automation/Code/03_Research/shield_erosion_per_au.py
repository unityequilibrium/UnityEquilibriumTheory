"""How thick a front shield does a 0.01 c pod burn through per AU of dust? (topic 0.35, 2026-12-14).

Follows dust_hits_and_stopping.py (Gruen et al. 1985 flux at 1 AU, as given on the SPENVIS meteoroid page).
1. Dust mass density: rho = integral of m dn(m), with cumulative n(>m) = 4 F(m) / v_d (v_d = 20 km/s, AI choice).
   Integrated on a log grid from 1e-18 g to 1 g; convergence checked by doubling the grid.
2. Per m^2 of front and per AU: swept mass rho L and impact energy rho L v^2 / 2 at v = 0.01 c.
3. Shield mass removed if all that energy went into turning shield material to vapour: E / H_sub.
   Graphite H_sub = 716.7 kJ/mol [recall] = 59.7 MJ/kg, density 2.2 g/cm^3 [recall].
   At 3000 km/s each grain carries ~7.5e4 times the energy to vaporise its own mass of carbon, so the impact is an
   explosion; part of the energy leaves as radiation and fast vapour (less erosion), part breaks off solid
   fragments (more erosion per joule). The energy route is an order-of-magnitude estimate only [AI choice].
Not UET-distinct: Gruen model, kinetic energy, energy balance. Note: Doc/NOTE_SHIELD_EROSION_PER_AU_2026-12-14.md.
"""
import math
C, AU = 2.99792458e8, 1.495978707e11
V = 0.01 * C
V_DUST = 2.0e4
H_SUB_C = 716.7e3 / 12.011e-3
RHO_C = 2200.0

def gruen_flux(m_g):
    f1 = (2.2e3 * m_g ** 0.306 + 15.0) ** -4.38
    f2 = 1.3e-9 * (m_g + 1e11 * m_g ** 2 + 1e27 * m_g ** 4) ** -0.36
    f3 = 1.3e-16 * (m_g + 1e6 * m_g ** 2) ** -0.85
    return f1 + f2 + f3

def dust_density(n=2000, lo=-18.0, hi=0.0):
    """kg/m^3: sum over mass bins of (bin-centre mass) x (number in bin)."""
    rho = 0.0
    for i in range(n):
        a, b = 10 ** (lo + (hi - lo) * i / n), 10 ** (lo + (hi - lo) * (i + 1) / n)
        dn = 4.0 * (gruen_flux(a) - gruen_flux(b)) / V_DUST
        rho += math.sqrt(a * b) * 1e-3 * dn
    return rho

if __name__ == "__main__":
    r1, r2 = dust_density(2000), dust_density(4000)
    print(f"dust density {r2:.3e} kg/m^3 (grid change {abs(r2-r1)/r2:.1e})")
    m = r2 * AU
    e = 0.5 * m * V ** 2
    eroded = e / H_SUB_C
    print(f"per m^2 per AU: swept {m*1e9:.1f} ug, energy {e:.2e} J, carbon vaporised {eroded*1e3:.1f} g = {eroded/RHO_C*1e6:.2f} um")
    print(f"energy per grain mass / carbon H_sub: {0.5*V**2/H_SUB_C:.2e}")
    for au in (1.5, 5.2, 39.5):
        print(f"  {au:>5} AU of path: {eroded/RHO_C*1e6*au:.1f} um of carbon")
