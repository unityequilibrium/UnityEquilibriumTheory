"""Wave PB1 (topic 0.2): who pays for each jet - hot gas, cold gas through a disc, a MAD jet, or the spin store?

Question (author 2026-12-07: "Per-system budget", then "คำนวณเลย"; the rules below were stated to the author before
the combined table was computed, and are AI choices). Joins JF1 (hot-gas efficiency eta_hot), CF1 (fraction f of the
cooling gas the hole must take), LS1 (disc alpha needed) and JL1 (spin-store half time) for each Rafferty et al. 2006
system that has all four.

Rules, at jet efficiency eta (0.1 baseline) and effective disc sound speed c_s (10 km/s baseline):
  1. "hot gas pays"            eta_hot <= 1;
  2. "cold gas through a disc" else f(eta) < F_MAX and alpha_need(eta, c_s) <= A_MAX (0.1 baseline);
  3. "needs a MAD jet"         else rule 2 holds at eta = 1.4;
  4. "needs the spin store"    else; reported with the JL1 time the store alone carries today's power.
f and alpha_need both scale as 1 / eta (CF1, LS1), alpha_need as c_s^-3; the spin-store time as M / P (JL1).
No new physics: this is the store / income ledger of BH2, JL1, JF1, CF1, CD1 and LS1 per system. Not UET-distinct.

Result (20 systems, baseline c_s = 10 km/s, A_MAX = 0.1): hot gas pays 3 (Centaurus, M84, M87); cold gas through a disc
9; needs a MAD jet 6 (A133, Cygnus A, Hydra A, MKW 3S, PKS 0745-191, Sersic 159/03); needs the spin store 2
(MS 0735.6+7421, store half time 0.52 Gyr; Zw 3146, 2.3 Gyr). Sensitivity: with c_s 5 or 20 km/s or A_MAX = 1, 4 to 9
systems change class, moving between "disc", "MAD" and "spin store"; the 3 hot-gas systems never move, and
MS 0735.6+7421 and Zw 3146 need a MAD jet or the spin store in every variant. So the split between disc and MAD
feeding is set by the AI's choices, not the data; the hardest two are robust.
Numbers: topics/0.2_Black_Hole_Physics/Result/pb1_jet_budget_2026-12-07.json (script
core/03_lanes/persistence/pb1_jet_budget_rafferty.py); checked in core/05_tests/physics/test_jet_budget.py.
Where it fails: hole masses from sigma or K-band (eta_hot ~ M^-2, store time ~ M); eta, c_s, alpha and the
thresholds are not measured per system; P_cav is a lower limit; CD1's delivery to the disc is assumed to work.
"""

from __future__ import annotations

ETA_BASE, ETA_MAD = 0.1, 1.4
F_MAX, A_MAX = 0.1, 0.1
CLASSES = ("hot gas pays", "cold gas through a disc", "needs a MAD jet", "needs the spin store")


def scaled(value_at_base: float, eta: float, c_s: float = 10.0, c_s_power: float = 0.0) -> float:
    """A quantity known at eta = 0.1, c_s = 10 km/s, scaled as 1 / eta and c_s^power."""
    return value_at_base * (ETA_BASE / eta) * (c_s / 10.0) ** c_s_power


def cold_ok(f_base: float, alpha_base: float, eta: float, c_s: float, a_max: float) -> bool:
    return scaled(f_base, eta) < F_MAX and scaled(alpha_base, eta, c_s, -3.0) <= a_max


def classify(eta_hot: float, f_base: float, alpha_base: float, c_s: float = 10.0, a_max: float = A_MAX) -> str:
    if eta_hot <= 1.0:
        return CLASSES[0]
    if cold_ok(f_base, alpha_base, ETA_BASE, c_s, a_max):
        return CLASSES[1]
    if cold_ok(f_base, alpha_base, ETA_MAD, c_s, a_max):
        return CLASSES[2]
    return CLASSES[3]
