"""Catching plastic in rivers before it breaks up: how much can passive booms take out?

Question (one sentence): with measured boom retention and the measured spread of river emissions, what share of
the plastic flowing to the sea can passive river booms intercept, and how does that compare with cleaning the
ocean's microplastic?

Physics in words, before the numbers:
- A floating boom across a river uses the river's own current to push floating plastic against it. Nobody
  pumps the water, so the energy per kilogram is close to zero: the opposite of the filtering waves.
- But a boom only stops what floats and what its shape holds. A field test (Blettler et al. 2023) found about
  37 % retention for a C-shaped boom and under 10 % for a slash shape, with 100 % for foam trays and cups,
  20-40 % for food wrappers and 0 % for plates, spoons, straws and fishing line. At high flow more plastic moves
  below the surface (TU Delft interception model).
- Several booms in a row help only for items that each boom can hold. If retention were random, n booms would
  take 1 - (1 - e)^n. If it is set by item type, items that one boom never holds pass all of them, and the total
  stays at the share of holdable items. The truth lies between, and the field test points to the second.
- Rivers carry 0.8-2.7 million t of floating plastic a year, spread over more than 1000 rivers for 80 %
  (Meijer et al. 2021). That inflow is compared with the garbage patch's microplastic stock from the earlier
  wave.
- Expected size (AI guess, before the run): booms on every major river take at most about a third of the
  inflow; yet one year of river inflow is hundreds of times the patch's whole microplastic stock, so even a
  modest interception outweighs any ocean cleanup of microplastic.

Nearest field model: interception efficiency of river capture devices (Blettler et al. 2023; Helinski et al.
2021 review) and the river emission model of Meijer et al. 2021. Not UET-distinct.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from microplastic_filter_energy import AREAL_LOAD, PATCH_AREA  # noqa: E402

EMISSIONS = (0.8e9, 2.7e9)   # kg/yr, Meijer et al. 2021
TOP_SHARE = 0.80             # share carried by the top 1000+ rivers
RETENTION = {"C-shape boom": 0.37, "slash-shape boom": 0.10}


def series_random(e, n):
    return 1 - (1 - e) ** n


def series_by_type(e, n):
    """Item-type limit: the same items are held by every boom, so extra booms add nothing."""
    return e


def main():
    patch_micro = AREAL_LOAD * PATCH_AREA
    print(f"Garbage patch microplastic stock (earlier wave): {patch_micro / 1e3:.0f} t")
    print(f"River inflow per year: {EMISSIONS[0] / 1e9:.1f}-{EMISSIONS[1] / 1e9:.1f} Mt = "
          f"{EMISSIONS[0] / patch_micro:.0f}-{EMISSIONS[1] / patch_micro:.0f}x that stock\n")

    print("Share of the world's river inflow intercepted, booms on all of the top 1000+ rivers:")
    for name, e in RETENTION.items():
        for n in (1, 2, 3, 5):
            lo = TOP_SHARE * series_by_type(e, n)
            hi = TOP_SHARE * series_random(e, n)
            print(f"  {name:16s} x{n}: {lo:.1%} (item-type limit) to {hi:.1%} (random retention)")

    e = RETENTION["C-shape boom"]
    caught = [TOP_SHARE * e * m for m in EMISSIONS]
    print(f"\nOne C-shaped boom on each top river: {caught[0] / 1e6:.0f}-{caught[1] / 1e6:.0f} kt/yr caught, "
          f"{caught[0] / patch_micro:.0f}-{caught[1] / patch_micro:.0f}x the patch's microplastic stock every year")

    print("\nChecks:")
    # 1. One boom: both series models agree.
    print(f"  n = 1: random {series_random(0.37, 1):.6f}, by type {series_by_type(0.37, 1):.6f}")
    # 2. Random retention tends to 1 as n grows; the item-type limit stays fixed.
    print(f"  n = 200: random {series_random(0.37, 200):.6f}, by type {series_by_type(0.37, 200):.6f}")
    # 3. Mass bookkeeping: what is caught plus what passes equals the inflow.
    inflow = EMISSIONS[0]
    caught1 = TOP_SHARE * e * inflow
    passed = inflow - caught1
    print(f"  caught + passed - inflow: {caught1 + passed - inflow:.1e} kg")


if __name__ == "__main__":
    main()
