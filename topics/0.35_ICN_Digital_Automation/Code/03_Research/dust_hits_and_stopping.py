"""What does interplanetary dust do to a pod at 0.01 c, and how far ahead must a self-navigating pod see? (topic 0.35, 2026-12-14).

Follows light_time_control.py (a 0.01 c pod moves 1.6-7.6 million km per Mars round trip of light).
1. Energy of a dust grain hit at v = 0.01 c: E = m v^2 / 2 (the grain's own ~20 km/s is negligible).
2. Grain number density from the Gruen et al. (1985) interplanetary flux at 1 AU, as given on the SPENVIS
   meteoroid background page: F(m) [m^-2 s^-1, m in grams] = F1 + F2 + F3 for a randomly oriented plate.
   For an isotropic population F = n v_d / 4, so n = 4 F / v_d with v_d = 20 km/s [AI choice, typical speed].
   A pod much faster than the grains sweeps n per m^2 of frontal area per metre of path.
3. Hits on a 10 m^2 front [AI choice] over 1 AU of path, per mass threshold.
4. Stopping: distance v^2 / (2 a) and time v / a at a = 1 g and 10 g; distance covered in a 1 ms onboard reaction.
Not UET-distinct: kinetic energy, the Gruen model, kinematics. Note: Doc/NOTE_DUST_HITS_AND_STOPPING_2026-12-14.md.
"""
C, AU, G0, TNT_KG = 2.99792458e8, 1.495978707e11, 9.80665, 4.184e6
V = 0.01 * C
V_DUST = 2.0e4
AREA = 10.0

def gruen_flux(m_g):
    f1 = (2.2e3 * m_g ** 0.306 + 15.0) ** -4.38
    f2 = 1.3e-9 * (m_g + 1e11 * m_g ** 2 + 1e27 * m_g ** 4) ** -0.36
    f3 = 1.3e-16 * (m_g + 1e6 * m_g ** 2) ** -0.85
    return f1 + f2 + f3

def hits(m_g, path=AU, area=AREA):
    return 4.0 * gruen_flux(m_g) / V_DUST * area * path

if __name__ == "__main__":
    for m in (1e-12, 1e-9, 1e-6, 1e-3):
        e = 0.5 * (m * 1e-3) * V ** 2
        print(f"m >= {m:.0e} g: one hit {e:.2e} J = {e/TNT_KG:.2e} kg TNT; hits per AU on {AREA:.0f} m^2: {hits(m):.2e}")
    for a in (1.0, 10.0):
        d = V ** 2 / (2 * a * G0)
        print(f"stop at {a:.0f} g: {d:.2e} m = {d/AU:.2f} AU in {V/(a*G0)/3600:.1f} h")
    print(f"distance in 1 ms reaction: {V*1e-3:.0f} m")
