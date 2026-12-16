"""Living columns and deaths that come together: one pest or disease taking a whole species. (topic 0.39, 2026-12-15)

Question (one sentence): if a pest or disease can kill every tree of one species at once, how many species must
the columns be spread over so that such an event leaves the floor standing, given background deaths as well?

Physics in words, before the numbers:
- The last two waves treated tree deaths as independent. Real urban forests have lost whole species at once:
  Dutch elm disease, emerald ash borer. A common-cause event breaks independence, and redundancy in number alone
  does nothing against it when all columns are the same species.
- With s species sharing N columns evenly, a wipeout of one species removes N/s columns at once. The floor fails
  if that plus the background deaths inside the regrowth window exceeds the spare half.
- The field's planting guideline points the same way: no more than 10 % of one species, 20 % of one genus, 30 % of
  one family (Santamour 1990) [recall, unverified].
- The rate of such events, lambda, is not known here and is not guessed. The script reports the failure chance
  given that an event happens, and the total as a function of lambda for a few illustrative values that are
  NOT field data.
- Expected (AI guess, before the run): one species is certain failure; two species almost certain; about four or
  more species bring the conditional failure below about 10 % at established-tree mortality.
"""
import math
import os
import sys
from math import comb

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from living_column_mortality import max_losses, p_die, p_fail  # noqa: E402

N = 16
M_BACKGROUND = 0.014  # healthy urban trees (previous wave)
TAU = 21


def p_fail_given_wipeout(n, s, p):
    """One species (n/s columns) lost at once, the rest die independently with p inside the window."""
    lost = n // s
    rest = n - lost
    spare = max_losses(n)
    if lost > spare:
        return 1.0
    need = spare - lost + 1  # further deaths that cause failure
    return sum(comb(rest, j) * p ** j * (1 - p) ** (rest - j) for j in range(need, rest + 1))


def main():
    p = p_die(M_BACKGROUND, TAU)
    base = p_fail(N, p)
    print(f"N = {N} columns, background {M_BACKGROUND:.1%}/yr, window {TAU} y: p = {p:.3f}, "
          f"independent-only failure {base:.2e}\n")
    print("Failure chance given one species is wiped out inside the window:")
    for s in (1, 2, 4, 8, 16):
        print(f"  {s:2d} species ({N // s:2d} columns each, {1 / s:5.1%} share): {p_fail_given_wipeout(N, s, p):.3e}")

    print("\nTotal per window for illustrative event rates (NOT field values):")
    for lam in (1e-3, 1e-2):
        p_event = 1 - math.exp(-lam * TAU)
        cells = []
        for s in (1, 4, 8, 16):
            total = base + p_event * (p_fail_given_wipeout(N, s, p) - base)
            cells.append(f"s{s}: {total:.2e}")
        print(f"  lambda {lam:.0e}/yr (event in window {p_event:.3f}): " + "  ".join(cells))

    print("\nChecks:")
    # 1. With N species of one column each, a wipeout removes one column: the result must equal the chance
    #    of losing more than spare-1 of the remaining N-1 columns, by a direct sum.
    direct = sum(comb(N - 1, j) * p ** j * (1 - p) ** (N - 1 - j) for j in range(max_losses(N), N))
    print(f"  s = N: function {p_fail_given_wipeout(N, N, p):.12f} vs direct {direct:.12f}")
    # 2. With p = 0, only the wipeout matters: fails exactly when N/s exceeds the spare half.
    print(f"  p = 0: s=1 {p_fail_given_wipeout(N, 1, 0.0):.1f}, s=2 {p_fail_given_wipeout(N, 2, 0.0):.1f}, "
          f"s=4 {p_fail_given_wipeout(N, 4, 0.0):.1f}")


if __name__ == "__main__":
    main()
