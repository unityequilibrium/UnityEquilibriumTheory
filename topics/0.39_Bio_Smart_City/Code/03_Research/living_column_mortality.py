"""Living columns die like trees: how many does a floor need so that tree deaths do not bring it down?

Question (one sentence): with measured urban tree mortality, what is the chance that a floor on living trunks loses
more columns than it can spare before replacements grow, and how many columns make that chance small?

Physics in words, before the numbers:
- The earlier wave (living_column_sizing.py) sized four trunks with a safety factor of 3. If one dies, the
  others carry its share. With N equal columns and a design factor of 3, losing j columns leaves a factor of
  3 (N - j) / N. Keeping at least 1.5 (AI choice) allows losing up to half the columns.
- A dead column is replaced by planting and growing a new trunk, which took 8-21 years in the earlier wave.
  During that time the remaining trees can die too. So the danger is too many deaths inside one regrowth window.
- Measured street-tree mortality is 3.5-5.1 % a year (Roman and Scatena 2011, as cited by Hilbert et al. 2019).
  Those cohorts include young plantings that die more often than established trees, so this is pessimistic.
- Expected (AI guess, before the run): with four columns the chance of losing more than half inside a 21-year
  regrowth window is large, of order tens of per cent; it takes something like 8-12 columns, or a non-living
  backup, to make it small. Trees are not like steel: their loss is a rate, not a rare event.
- Result (recorded after the run): the AI guess was WRONG about the remedy. More columns help only while the
  chance p of one tree dying inside a regrowth window is below the spare fraction (one half). At 21 years p is
  0.53-0.67, so more columns make failure more certain (law of large numbers); at 8 years p is 0.25-0.34 and
  more columns help, slowly. The lever is the regrowth time (or a non-living backup during regrowth).

Model (AI derivation): deaths independent, each column dies within a window tau with p = 1 - (1 - m)^tau;
failure if more than floor(N/2) of N die within one window. Correlated deaths (one storm, one disease) would make
it worse. Not UET-distinct: binomial reliability with field mortality data. Load redistribution is taken as
even, which flatters a corner column's loss.
"""
from math import comb

MORTALITY = (0.035, 0.051)  # per year, street trees
WINDOWS = (8, 21)           # years to regrow a column (earlier wave)
DESIGN_SF, MIN_SF = 3.0, 1.5


def p_die(m, tau):
    return 1 - (1 - m) ** tau


def max_losses(n):
    """Largest j with DESIGN_SF (n - j) / n >= MIN_SF."""
    return max(j for j in range(n + 1) if DESIGN_SF * (n - j) / n >= MIN_SF - 1e-12)


def p_fail(n, p):
    k = max_losses(n)
    return sum(comb(n, j) * p ** j * (1 - p) ** (n - j) for j in range(k + 1, n + 1))


def main():
    for m in MORTALITY:
        print(f"mortality {m:.1%}/yr: a single column survives 50 years with probability {(1 - m) ** 50:.3f}")
    print("\nChance of losing more columns than can be spared inside one regrowth window:")
    print("  N  spare   " + "   ".join(f"m {m:.1%}, tau {t:2d} y" for m in MORTALITY for t in WINDOWS))
    for n in (4, 6, 8, 12, 16, 24):
        cells = [f"{p_fail(n, p_die(m, t)):16.2e}" for m in MORTALITY for t in WINDOWS]
        print(f"  {n:2d}  {max_losses(n):3d}  " + "  ".join(cells))

    print("\nChecks:")
    # 1. Probabilities over all outcomes sum to 1.
    p = p_die(0.05, 21)
    print(f"  binomial sum, N = 8: {sum(comb(8, j) * p ** j * (1 - p) ** (8 - j) for j in range(9)):.12f}")
    # 2. Zero mortality gives zero failure.
    print(f"  m = 0: p_fail {p_fail(8, p_die(0.0, 21)):.1e}")
    # 3. Four columns, factor 3 to 1.5: two may be lost.
    print(f"  spare columns for N = 4: {max_losses(4)}")


if __name__ == "__main__":
    main()
