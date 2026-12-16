"""How close is the field to the detailed-balance limit, at its own conditions? (topic 0.37, 2026-12-14).

Closes the 0.37 series of 2026-12-14 (one layer 30.5 %, two 42 %, three 48 %, temperature -0.13 %/K, cooling) by
putting each limit next to a measured record, computed at the conditions that record was measured under.

Physics in words: a record cell is compared fairly only against the limit for its own number of junctions, its own
concentration and its own temperature. The field measures at 25 C, so that is the cell temperature used here, and a
concentrator record at 665 suns must be compared against the limit at 665 suns, not at one sun. What is left over
after that is the real engineering gap: non-radiative recombination, optical and resistive losses, and the difference
between the real AM1.5G spectrum and the blackbody sun used throughout these waves.

Records used (web search 2026-12-14, read not downloaded; marked where a primary source was not reached):
  - four junctions, 665 suns, 47.6 %: Fraunhofer ISE 2022, entered the efficiency tables at version 61 (pv-magazine,
    pv-tech, and a 2026 Fraunhofer CalLab release still calling it the most efficient cell);
  - silicon-perovskite two-junction, 1 sun, 35.5 %: LONGi, reported by pv-tech July 2026 [one trade source only];
  - silicon module 26.2 %: LONGi 2025, Fraunhofer CalLab release;
  - single-junction GaAs 29.1 % and silicon cell about 27 %: [recall, unverified: the search did not confirm them].
Not UET-distinct; no UET equation enters. Note: Doc/SUMMARY_LIMITS_VS_RECORDS_2026-12-14.md.
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tandem_temperature as tt

T_STC = 298.15          # the field measures records at 25 C

def best_gaps(n, conc, t_cell=T_STC, step=0.06, lo=0.4, hi=2.9):
    """Coarse search for the best gap set of n junctions (series wiring)."""
    grid = np.round(np.arange(lo, hi + 1e-9, step), 3)
    best = (0.0, None)
    def walk(prefix):
        nonlocal best
        if len(prefix) == n:
            e = tt.eff(list(prefix), t_cell, conc)
            if e > best[0]:
                best = (e, tuple(prefix))
            return
        top = prefix[-1] if prefix else None
        for g in grid:
            if top is not None and g >= top - step / 2:
                continue
            if not prefix and g < 1.0:
                continue
            walk(prefix + (g,))
    walk(())
    return best

if __name__ == "__main__":
    # check: the 300 K one-sun numbers of the earlier waves are reproduced by this search
    for n, previous in ((1, 30.5), (2, 41.9), (3, 47.8)):
        e, gaps = best_gaps(n, 1.0, 300.0)
        print(f"check {n} junction(s) at 300 K, 1 sun: {e*100:.1f} % (earlier wave {previous}) at "
              f"{'/'.join(f'{g:.2f}' for g in gaps)} eV")

    print("\nlimits at the conditions the records were measured under (cell 25 C, series wiring):")
    rows = []
    for label, n, conc, record, src in (
        ("one junction, 1 sun", 1, 1.0, 29.1, "GaAs [recall, unverified]"),
        ("one junction, 1 sun", 1, 1.0, 26.2, "Si module, CalLab 2025"),
        ("two junctions, 1 sun", 2, 1.0, 35.5, "Si-perovskite, LONGi, pv-tech 2026"),
        ("four junctions, 665 suns", 4, 665.0, 47.6, "Fraunhofer ISE 2022, tables v61"),
    ):
        e, gaps = best_gaps(n, conc)
        rows.append((label, e * 100, record, record / (e * 100) * 100, src, gaps))
        print(f"   {label:26s} limit {e*100:5.1f} % at {'/'.join(f'{g:.2f}' for g in gaps):>22s} eV | "
              f"record {record:4.1f} % ({record/(e*100)*100:4.1f} % of the limit) | {src}")

    print("\nfor reference, the same stacks unconcentrated at 25 C:")
    for n in (1, 2, 3, 4):
        e, gaps = best_gaps(n, 1.0)
        print(f"   {n} junction(s): {e*100:5.1f} % at {'/'.join(f'{g:.2f}' for g in gaps)} eV")
    e3, g3 = best_gaps(3, 665.0)
    print(f"\nthree junctions at 665 suns: {e3*100:.1f} % at {'/'.join(f'{g:.2f}' for g in g3)} eV "
          f"(the 47.6 % record needed four junctions to reach this range)")
