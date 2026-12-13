"""What a gravity well can give a spacecraft without propellant (topic 0.31, 2026-12-13).

1. Static well: energy per mass v^2/2 - GM/r is conserved along a geodesic, so falling in and climbing out returns
   the starting speed. Net gain zero (checked here by integrating a radial fall and rebound).
2. Moving planet (gravity assist): in the planet frame the speed is unchanged and only the direction turns; in the
   Sun frame dv = 2 v_inf / (1 + r_p v_inf^2 / mu). Its maximum over v_inf is sqrt(mu / r_p), the circular speed
   at periapsis; with r_p = planet radius this is the most one flyby can give.
3. Oberth effect: a burn dv at perihelion after a fall from rest at infinity gives
   v_inf = sqrt((v_esc + dv)^2 - v_esc^2) = sqrt(2 v_esc dv + dv^2). It needs propellant.
Planet values are recalled (mu in km^3/s^2, radius in km) [recall]. Not UET-distinct: Newtonian mechanics.
Note: Doc/NOTE_GEODESIC_ENERGY_BUDGET_2026-12-13.md.
"""
import math
from scipy.integrate import solve_ivp

PLANETS = {"Venus": (3.2486e5, 6052), "Earth": (3.9860e5, 6371), "Jupiter": (1.26687e8, 69911),
           "Saturn": (3.7931e7, 58232)}
MU_SUN, R_SUN = 1.32712e11, 6.957e5

def flyby_dv(v_inf, mu, r_p):
    return 2 * v_inf / (1 + r_p * v_inf ** 2 / mu)

def static_well_return_speed(v0=5.0, r0=1e7, r_min=7e5):
    """Fall radially in a point-mass well of the Sun from r0 at speed v0 (km/s), bounce elastically at r_min, return."""
    def rhs(t, y):
        r, v = y
        return [v, -MU_SUN / r ** 2]
    hit = lambda t, y: y[0] - r_min; hit.terminal = True
    a = solve_ivp(rhs, (0, 1e9), [r0, -v0], events=hit, rtol=1e-11, atol=1e-6)
    r1, v1 = a.y_events[0][0]
    back = lambda t, y: y[0] - r0; back.terminal = True
    b = solve_ivp(rhs, (0, 1e9), [r1, -v1], events=back, rtol=1e-11, atol=1e-6)
    return b.y_events[0][0][1], abs(v1)

def oberth_v_inf(dv, r_p):
    v_esc = math.sqrt(2 * MU_SUN / r_p)
    return math.sqrt(2 * v_esc * dv + dv ** 2), v_esc

if __name__ == "__main__":
    v_out, v_peak = static_well_return_speed()
    print(f"static well: in 5.000 km/s, peak {v_peak:.1f} km/s, out {v_out:.6f} km/s")
    for name, (mu, r) in PLANETS.items():
        print(f"{name:8s} max flyby dv = {math.sqrt(mu / r):5.1f} km/s (at v_inf = {math.sqrt(mu / r):.1f})")
    for k in (3, 10):
        vi, ve = oberth_v_inf(1.0, k * R_SUN)
        print(f"Oberth burn 1 km/s at {k} R_sun (v_esc {ve:.0f} km/s): v_inf = {vi:.1f} km/s = {vi/4.740:.1f} AU/yr")
