"""Wave SF1 (topic 0.2): the loop with stars - where does the floor sit, and what star share does the floor allow?

Question (author 2026-12-08: "อธิบาย SF1 ก่อน", then "คำนวณเลย"; the question is an AI proposal from the brief
topics/0.2_Black_Hole_Physics/Doc/PROPOSAL_SF1_RESIDUAL_STAR_FORMATION_2026-12-08.md). HL1, LD1 and CV1 pin the
condensing share of the cooling gas at the hole's take f (CF1: median 2.6e-3, Rafferty et al. 2006 data), so all
condensed gas feeds the hole and none forms stars. SL1 then used a star share s (1-10 %) as an input. Here the cold
gas is split: the condensing share must be s + f. Two uses of the same relation:
  forward  - for a given s, where is the steady floor x_s = t_cool/t_ff, and is the loop still steady there;
  inverse  - at an observed floor x, which s does a lift spread allow: s = eps Q(U(x)) - f (s < 0 rules it out).
Field: precipitation and chaotic cold accretion link the floor, the cold gas and star formation (Voit et al. 2015,
2017; Gaspari et al. 2013 [recall]); star formation in relaxed cool cores is ~1 % of the cooling rate (McDonald et
al. 2018 [abstract]). Not UET-distinct; new here is only the split inside the one loop. Mapping (cold income split
between hole and stars at a fixed ratio): AI.

Derivation [AI derivation; checked in core/05_tests/physics/test_star_split.py]
1. Condensing share c = s + f. Pinning (LD1 step 2) at c: ln U(x_s) = Q^-1((s + f) / eps).
2. Loop gain: with a fixed split the hole's take is c f / (s + f), so d ln(take) / d ln x = d ln c / d ln x: the
   switch steepness at the new pin is what enters HL1's gain (G = 0.9 x steepness); HL1/LD1 stability carries over.
   The cold gas removed from the hot phase rises from f to s + f of the cooling rate (<= 10 %), not modelled here.
3. Log-logistic spread through a power-law R_crit = A u^g (second route): with n = 1 / (w g) and q = c / eps,
   x_s(s) / x_s(0) = [((1 - q1) / q1) / ((1 - q0) / q0)]^(1/n), about ((s + f) / f)^(-1/n) for small q.
4. Inverse: s(x) = eps Q(U(x)) - f; the floor and the spread give s, with no star data used.
Results (numbers in topics/0.2_Black_Hole_Physics/Result/sf1_star_split_2026-12-08.json, script
core/03_lanes/persistence/sf1_star_split_scan.py; R_crit curves from LD1; eps = 5/8 eta from CV1, eta = 0.1 or 1;
loop delay from CV1 at lam = 2, beta = 0.5; f = 2.648e-3; log-normal lift spreads median 1.2-3, width 0.2-1):
5. Forward (200 cases: 5 drag curves x 2 eta x 20 spreads): a star share of 1 % lowers the floor by a median
   factor 0.73 (0.39-0.91), from a median x_s = 15 without stars to 10; 3 % by 0.55 (0.09-0.86, median x_s 6.9);
   10 % by 0.48, and only half the cases allow it. Before the run the rough guess was 5^(-1/n) = 0.45-0.8 for 1 %.
6. Ceiling: the condensate cannot exceed the lifted gas, so s < eps - f = 5/8 eta - f: at eta = 0.1, s < 6.0 %.
7. Steady and in the observed floor band 10-30 (CV1 delay): 37 % of cases without stars, 38 % at s = 0.3 %, 34 % at
   1 %, 27 % at 3 %, 16 % at 10 %. Small star shares do not break the loop.
8. Inverse at an observed floor of 10: 65 % of the spreads allow s >= 0; their median s = 3.9 %, 10-90 % range
   0.4-42 %. At a floor of 20: 39 %, median 2.5 %; at 30: 26 %, median 1.6 %. Base case (sphere drag, 50 pc blob,
   eta = 0.1, floor 10): median s = 1.7 %, at most 5.5 %. With no drag or axial drag most spreads give s < 0 (the
   loop cannot even feed the hole at a floor of 10-30).
   Inference (no star data used): stars at the measured ~1 % move UP1-sized lifts' floor from ~15 to ~10, closer to
   what is seen; but the loop allows s over two decades, so it bounds s (s < 5/8 eta - f) rather than fixing it.
   A card against McDonald et al. 2018 would test the bound and the drag case, not a narrow value.
Where it fails: the split ratio is not derived (scanned through s); one-zone loop as HL1; R_crit from UP1's single
parcel; spread families are forms; the cold gas removed from the hot phase is not fed back into the cooling rate.
"""

from __future__ import annotations

from math import exp, log

import uet_lift_spread as ls


def condensing_share(s, f):
    """Share of the cooling gas that must condense when a share s forms stars and f feeds the hole."""
    return s + f


def pinned_with_stars(s, f, curve, fam, m, w, eps=1.0):
    """Steady t_cool/t_ff and switch steepness when the condensate feeds stars (s) and the hole (f)."""
    return ls.pinned(condensing_share(s, f), curve, fam, m, w, eps)


def star_share(x, f, curve, fam, m, w, eps=1.0):
    """Star share the loop allows at an observed floor x: condensing share there minus the hole's take."""
    return ls.share(x, curve, fam, m, w, eps) - f


def floor_ratio_loglogistic(s, f, n, eps=1.0):
    """x_s(s) / x_s(0) for a log-logistic spread through a power-law R_crit (n = 1 / (w g)), closed form."""
    q1, q0 = (s + f) / eps, f / eps
    return exp((log((1.0 - q1) / q1) - log((1.0 - q0) / q0)) / n)
