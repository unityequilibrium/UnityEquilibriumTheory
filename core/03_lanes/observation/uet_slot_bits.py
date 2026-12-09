"""Wave BT1 (topics 0.26, 0.12 and 0.13): if the slots on the seed are bits, which count is consistent?

Question (author, plan LAMBDA_LINE_PLAN_2026-12-09.md, "คำนวณเลยทั้งหมด"): information is state numbers that
changed, always on a carrier (author). If the horizon slots are bits, the count could be read from the entropy
(bits = S / ln 2, mu = 1 / (4 ln 2) = 0.361) or from energy with Landauer's k T ln 2 per bit. Do these agree with
what gravity fixes (wave HE1: mu eta = 1/2, energy per slot eta k T)?

Established models used: Bekenstein-Hawking S = A / 4 L_P^2; Landauer's bound k T ln 2 per erased bit [recall];
horizon temperature T = H / 2 pi; holographic equipartition normalisation from HE1.

[AI derivation; checked in core/05_tests/physics/test_slot_bits.py]
1. Entropy count: mu_S = S / (A ln 2) = 1 / (4 ln 2) = 0.361. Gravity then needs eta = 1 / (2 mu_S) = 2 ln 2:
   each bit must carry 2 k T ln 2, twice Landauer.
2. Landauer energy: eta = ln 2 gives mu_L = 1 / (2 ln 2) = 0.721 slots per Planck area, which is 2 S / ln 2 bits,
   twice the entropy count.
3. So "bits counted from the entropy, each with Landauer's energy" misses gravity by a factor 2 (mu eta = 1/4).
   Either the bit count is twice the entropy, or each bit holds two Landauer units. One reading (AI, not the
   author's): a bit that is copied and then killed costs two Landauer units; whether that is the author's
   "คิวบิต" (a bit copied then killed) is a question for the author.
4. Both bit rules lie inside SR1's window (0.326-1.038). Wave RH1 tests them against the spectral index.

What this does NOT fix: whether slots are bits at all. Not UET-distinct.
"""

from __future__ import annotations

import importlib
import math

he = importlib.import_module("core.03_lanes.observation.uet_slot_one_planck")
sr1 = he.sr1

LN2 = math.log(2.0)
MU_ENTROPY_BITS = 1.0 / (4.0 * LN2)
MU_LANDAUER_BITS = 1.0 / (2.0 * LN2)


def gravity_product(mu: float, eta: float) -> float:
    """mu eta: gravity (HE1) requires 1/2."""
    return mu * eta


def report() -> dict:
    lo, hi = sr1.mu_range(stiff=True)
    return {
        "mu_entropy_bits": MU_ENTROPY_BITS, "eta_needed_for_entropy_bits": he.mu_of_eta(MU_ENTROPY_BITS),
        "mu_landauer_bits": MU_LANDAUER_BITS,
        "entropy_count_with_landauer_energy": gravity_product(MU_ENTROPY_BITS, LN2),
        "both_in_sr1_window": lo <= MU_ENTROPY_BITS <= hi and lo <= MU_LANDAUER_BITS <= hi,
    }


if __name__ == "__main__":  # pragma: no cover
    print(report())
