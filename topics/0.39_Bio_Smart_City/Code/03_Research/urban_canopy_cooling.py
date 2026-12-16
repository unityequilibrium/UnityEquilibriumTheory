"""How much tree canopy would the legacy 2.8 degC city cooling need? (topic 0.39, 2026-12-15)

Question (one sentence): using the field's measured cooling per 10 % of canopy, and separately the energy that
trees can evaporate into a ventilated city boundary layer, how much canopy does the legacy profile's 2.8 degC of
urban cooling require?

Physics in words, before the numbers:
- Trees cool air mainly by shade and by evaporating water: each kilogram of transpired water takes 2.45 MJ out
  of the air as latent heat. Wind and mixing then spread that deficit through a deep daytime layer of air.
- Field scalings (search results): a global meta-analysis summarised by WRI gives about 0.3 degC per +10 %
  canopy; modelling gives 0.5 degC (Athens) to 1.4 degC (Phoenix) per +10 %; Ziter et al. find cooling grows
  fastest above about 40 % canopy. Most of these are near-ground, street-level values.
- Second route (energy): city-mean air cooling = f * LE / (rho c_p u H / L). Here f is the canopy fraction,
  LE the canopy latent flux, u the wind, H the mixed-layer depth and L the city length crossed by the air.
- Expected (AI guess, before the run): 2.8 degC needs +60 to +90 points of canopy on the field's scalings,
  which is impossible in a built city; the mixed-layer energy route gives only tenths of a degree city-mean.
  So 2.8 degC can only be a local, shaded street value, not city-wide.
- Result (recorded after the run): the first half of the guess was WRONG for the arid-city scaling. With
  Phoenix's 1.4 degC per +10 %, 2.8 degC needs only +20 points, which is reachable. The meta-analysis (+93) and
  Athens (+56) values matched the guess. The energy route matched: 0.03-0.67 degC city-mean, and 2.8 degC
  would need a canopy fraction of 1.68 even in the most favourable case.

Values [recall]: canopy midday latent flux 100-200 W/m^2, wind 2-4 m/s, daytime mixed layer 500-1500 m, city
length 10 km (AI choice). Nearest field model: urban canopy energy balance. Not UET-distinct.
The 2.8 degC and 68 % waste conversion figures are LEGACY_UNREVIEWED.
"""
RHO_CP = 1200.0  # J/m^3/K
TARGET = 2.8
PER10 = {"meta-analysis (WRI)": 0.3, "Athens model": 0.5, "Phoenix model": 1.4}


def canopy_points_needed(per10, target=TARGET):
    return 10 * target / per10


def mixed_layer_cooling(f, le, u, h, l=10_000.0):
    return f * le / (RHO_CP * u * h / l)


def main():
    print(f"Canopy increase needed for {TARGET} degC:")
    for name, k in PER10.items():
        print(f"  {name:20s} {k:.1f} degC per +10 %: +{canopy_points_needed(k):.0f} percentage points")
    print("\nCity-mean cooling from evaporation into the mixed layer (L = 10 km):")
    for f in (0.2, 0.4):
        lo = mixed_layer_cooling(f, 100.0, 4.0, 1500.0)
        hi = mixed_layer_cooling(f, 200.0, 2.0, 500.0)
        print(f"  canopy {f * 100:.0f} %: {lo:.3f} - {hi:.2f} degC")
    f_need = TARGET * RHO_CP * 2.0 * 500.0 / 10_000.0 / 200.0
    print(f"Canopy fraction for {TARGET} degC even in the most favourable case: {f_need:.2f}")

    print("\nChecks:")
    print(f"  cooling linear in canopy: {mixed_layer_cooling(0.4, 150, 3, 1000) / mixed_layer_cooling(0.2, 150, 3, 1000):.12f}")
    print(f"  inverse: f_need returns {mixed_layer_cooling(f_need, 200.0, 2.0, 500.0):.6f} degC")


if __name__ == "__main__":
    main()
