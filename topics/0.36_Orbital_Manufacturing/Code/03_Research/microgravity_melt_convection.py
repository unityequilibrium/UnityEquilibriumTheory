"""Does orbit calm a semiconductor melt enough to matter, or is the gain from losing wall contact? (topic 0.36, 2026-12-15)

Question (one sentence): for a centimetre-scale germanium melt in Bridgman growth, how far does residual
acceleration in orbit reduce buoyant flow, is solute transport then diffusion-controlled (Peclet below 1), and
how does that compare with the loss of hydrostatic pressure that lets the melt pull away from the crucible wall?

Physics in words, before the numbers:
- A melt heated unevenly flows because warm liquid is lighter; the drive scales with g. In weak flow
  (Grashof number below about 1) viscosity balances buoyancy and the speed is u = g beta dT L^2 / nu.
- Dopant is carried by that flow. Growth is diffusion-controlled, with even dopant and no striations, only when
  the solutal Peclet number u L / D is below about 1.
- Orbit gives quasi-steady 1e-6 g, with g-jitter up to about 1e-4-1e-3 g [recall].
- The field (search results: 2024 meta-analysis of 160 flight experiments; Shuttle USML-1/2 CdZnTe, defects
  75,000 -> 800 cm^-2; Croll et al. detached Ge, about ten times fewer dislocations) mostly credits lower
  defect density to growth without wall contact. That happens because hydrostatic pressure, rho g h, no
  longer presses the melt onto the crucible.
- Expected (AI guess, before the run): even at 1e-6 g, flow over 1 cm keeps Peclet near or above 1, so
  convection suppression alone is marginal. The hydrostatic head falls a millionfold, from kPa to mPa, far
  below the capillary pressure that holds a detached gap. Wall contact, not calm, is the lever.

Values [recall]: liquid Ge beta 1.2e-4 /K, kinematic viscosity 1.3e-7 m^2/s, solute diffusivity 1e-8 m^2/s,
density 5600 kg/m^3, surface tension 0.6 N/m; dT 10 K, a 30 um detached gap. AI choices: L = 1 cm and
h = 5 cm. Nearest field model: low-Prandtl buoyant flow scaling and detached Bridgman theory.
Not UET-distinct. The legacy profile's 45 cm^-2 defect density and 94 % "vacuum dissipation" are
LEGACY_UNREVIEWED.
"""
G0 = 9.81
BETA = 1.2e-4
NU = 1.3e-7
D_SOL = 1e-8
RHO = 5600.0
SIGMA = 0.6
DT = 10.0
L = 0.01
H = 0.05
GAP = 30e-6


def grashof(g, l=L):
    return g * BETA * DT * l ** 3 / NU ** 2


def viscous_speed(g, l=L):
    return g * BETA * DT * l ** 2 / NU


def peclet(g, l=L):
    return viscous_speed(g, l) * l / D_SOL


def main():
    print("Level              Gr        u (um/s)    Peclet")
    for name, f in (("1 g (ground)", 1.0), ("g-jitter 1e-3", 1e-3), ("g-jitter 1e-4", 1e-4), ("quasi-steady 1e-6", 1e-6)):
        g = G0 * f
        print(f"  {name:18s} {grashof(g):9.3g} {viscous_speed(g) * 1e6:11.3g} {peclet(g):9.3g}"
              + ("   (viscous scaling invalid, Gr > 1)" if grashof(g) > 1 else ""))
    g_need = D_SOL * NU / (BETA * DT * L ** 3)
    print(f"\nAcceleration for Peclet = 1 over {L * 100:.0f} cm: {g_need / G0:.2e} g")
    l_need = (D_SOL * NU / (BETA * DT * G0 * 1e-6)) ** (1 / 3)
    print(f"Size for Peclet = 1 at 1e-6 g: {l_need * 1000:.1f} mm")

    cap = SIGMA / GAP
    print(f"\nCapillary pressure across a {GAP * 1e6:.0f} um gap: {cap / 1000:.1f} kPa")
    for name, f in (("1 g", 1.0), ("1e-6 g", 1e-6)):
        p = RHO * G0 * f * H
        print(f"  hydrostatic head over {H * 100:.0f} cm at {name}: {p:.3g} Pa = {p / cap:.2e} of capillary")

    print("\nChecks:")
    print(f"  Peclet scales as g: {peclet(2 * G0) / peclet(G0):.12f}")
    print(f"  Peclet scales as L^3: {peclet(G0, 2 * L) / peclet(G0, L):.12f}")
    print(f"  Peclet = 1 at the computed acceleration: {peclet(g_need):.12f}")


if __name__ == "__main__":
    main()
