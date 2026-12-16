"""What does it cost in energy to filter microplastics out of the open ocean, per kilogram caught?

Question (one sentence): at the measured microplastic load of the Great Pacific Garbage Patch, how much energy
does each kilogram cost to filter out, compared with the energy the plastic itself contains, and at what
concentration does filtering break even?

Physics in words, before the numbers:
- Microplastics are very dilute. To catch a kilogram you must push a huge volume of water through a mesh, and
  each cubic metre costs the pressure drop across the mesh, divided by the efficiency of the pump or tow.
  So the energy per kilogram is dp / (eta c): it scales inversely with concentration, and the capture fraction
  (the legacy's typed 99 % per pass) only multiplies it by a factor near 1.
- A finer mesh catches smaller particles but needs a larger pressure drop, so catching the small particles that
  dominate the counts costs much more per cubic metre.
- A towed coarse barrier is the cheap end: its drag per square metre of mouth is about half rho v^2.
- The legacy "cycles" over a closed zone hide the second cost: the area. Sweeping an ocean region once takes
  area / (speed x width).
- Expected size (AI guess, before the run): at the patch's load even the cheapest towed mesh costs several times
  the plastic's own energy per kilogram, and pumped fine filtration costs a hundred to thousand times more, so
  the lever is upstream where concentrations are far higher.

Nearest field model: filtration energy (pressure drop times volume) and towed-net drag; Lebreton et al. 2018
(Sci. Rep. 8, 4666) for the patch: 1.6 million km^2, microplastics (0.05-0.5 cm) about 2.5 kg/km^2 by Manta
trawl (sum of Table 2 rows as returned by search), 8 % of the patch's plastic mass but 94 % of its pieces.
Not UET-distinct. The legacy 99 % graphene-aerogel capture and the 70 % micro share are LEGACY_UNREVIEWED.

Values [recall] or AI choices: sampled depth 0.5 m to turn areal load into concentration (AI choice; the Manta
trawl samples roughly the top 0.15-0.25 m, so this lowers the concentration and is conservative only if the
plastic is spread that deep); pressure drops 0.3 kPa (towed coarse net, half rho v^2 at 0.75 m/s), 10 kPa
(pumped fine mesh) and 100 kPa (microfiltration membrane, about 1 bar) [recall]; efficiency 0.5 for towing and
0.7 for pumping (AI choice); plastic heating value 40 MJ/kg [recall]; barrier width 1 km (AI choice).
"""

RHO = 1025.0
AREAL_LOAD = 2.5e-6     # kg/m^2 (2.5 kg/km^2), Lebreton et al. 2018 as returned by search
SAMPLED_DEPTH = 0.5     # m, AI choice
PATCH_AREA = 1.6e12     # m^2
E_PLASTIC = 40e6        # J/kg [recall]
TOW_SPEED = 0.75        # m/s
WIDTH = 1000.0          # m, AI choice

METHODS = {  # name: (pressure drop Pa, efficiency)
    "towed coarse net": (0.5 * RHO * TOW_SPEED ** 2, 0.5),
    "pumped fine mesh": (10e3, 0.7),
    "microfiltration membrane": (100e3, 0.7),
}


def energy_per_kg(dp, eta, conc, capture=1.0):
    return dp / (eta * conc * capture)


def breakeven_conc(dp, eta):
    """Concentration at which filtering costs as much energy as the plastic contains."""
    return dp / (eta * E_PLASTIC)


def sweep_time_years(area=PATCH_AREA, speed=TOW_SPEED, width=WIDTH):
    return area / (speed * width) / (365.25 * 86400)


def main():
    conc = AREAL_LOAD / SAMPLED_DEPTH
    print(f"Patch microplastic concentration: {conc * 1e6:.1f} mg/m^3 (areal {AREAL_LOAD * 1e6:.1f} mg/m^2 over {SAMPLED_DEPTH} m)")
    print(f"Total microplastic in the patch from this load: {AREAL_LOAD * PATCH_AREA / 1e3:.0f} t\n")
    for name, (dp, eta) in METHODS.items():
        e = energy_per_kg(dp, eta, conc)
        c_star = breakeven_conc(dp, eta)
        print(f"  {name:26s}: dp {dp / 1e3:7.2f} kPa, {e / 3.6e6:8.1f} kWh/kg = {e / E_PLASTIC:7.1f}x the plastic's energy; "
              f"break-even at {c_star * 1e3:.4f} g/m^3 = {c_star / conc:6.0f}x the patch")

    print(f"\nLegacy 99 % capture against 50 %: energy per kg changes by {0.99 / 0.5:.2f}x only")
    print(f"One sweep of the patch with a {WIDTH / 1000:.0f} km barrier at {TOW_SPEED} m/s: {sweep_time_years():.0f} years")
    tow_e = METHODS["towed coarse net"]
    print(f"Energy for that sweep (towed): {energy_per_kg(*tow_e, conc) * AREAL_LOAD * PATCH_AREA / 3.6e12:.1f} GWh "
          f"for {AREAL_LOAD * PATCH_AREA / 1e3:.0f} t")

    print("\nChecks:")
    # 1. Towed-net route two ways: drag force x distance equals dp x swept volume.
    dp, eta = tow_e
    distance = 1000.0
    drag_work = dp * (WIDTH * SAMPLED_DEPTH) * distance / eta
    volume_work = dp * (WIDTH * SAMPLED_DEPTH * distance) / eta
    print(f"  drag x distance {drag_work:.6e} J vs dp x volume {volume_work:.6e} J")
    # 2. At the break-even concentration the energy per kg equals the heating value.
    for name, (dp, eta) in METHODS.items():
        print(f"  {name:26s}: energy at break-even / heating value = {energy_per_kg(dp, eta, breakeven_conc(dp, eta)) / E_PLASTIC:.12f}")
    # 3. Mass from the swept volume equals areal load times swept area.
    swept_area = PATCH_AREA
    print(f"  mass from volume {conc * swept_area * SAMPLED_DEPTH / 1e3:.6f} t vs areal {AREAL_LOAD * swept_area / 1e3:.6f} t")


if __name__ == "__main__":
    main()
