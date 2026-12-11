"""Wave NP3 (core, matter sector): how m_p/m_e moves with psi in route B, and what that does to MR1 and T050.

Question: MR1 and T050 used the old nucleon-number lane: the portal moves the nucleon mass (charge 1) and not the
electron (charge 0), so Delta ln mu = Delta ln s. In route B (Theory Card 1b) the electron mass scales fully with s and the
proton only with Q_p (wave NP1). What is Delta ln mu now?

[AI derivation; core/05_tests/physics/test_mu_route_b.py]
1. Same psi dependence as the old lane: s(psi) = sqrt(1 - g_c psi/m_chi^2), and with m_chi = m_N (the old normalisation,
   AI choice) ln s = (1/2) ln(1 - c psi), c = g_c M_Pl/m_N^2, so Delta ln s equals MR1's old Delta ln mu.
2. Proton: m_p(s) = (m_p - sigma) s^(2/9) + sigma s at one loop and leading order in the light-quark masses (gluon part
   follows Lambda_3, NP1; sigma = light sigma terms of the proton). Electron: m_e(s) = m_e s.
3. ln mu(s) - ln mu(1) = ln[(1 - w) s^(2/9) + w s] - ln s, w = sigma/m_p; for small shifts Delta ln mu = (Q_p - 1) Delta ln s,
   Q_p - 1 = -(7/9)(1 - w) = -0.696 (w from Hoferichter 2015 eq. 23 and FLAG 2024 sigma_s, as in NP2).
4. Consequence: every MR1/T050 number is multiplied by -0.696: the sign flips and the size falls by 30 percent.
Not included: the electromagnetic part of m_p and the running of alpha (order 1e-3 of the effect).
Nearest known theory: varying-constant analyses with a dilaton (Damour and Donoghue 2010). Not UET-distinct.
"""

from __future__ import annotations

import importlib
import math

mq = importlib.import_module("core.03_lanes.scalar_tensor.uet_material_psi_charge")


def proton_light_fraction():
    """w = sigma_light(p)/m_p, the same input as NP2's Q_p."""
    return (mq.M_P * mq.F_UD["p"] + mq.SIGMA_S) / mq.M_P


def dln_mu_exact(dln_s, w=None):
    w = proton_light_fraction() if w is None else w
    # ln[(1-w) s^(2/9) + w s] written with log1p/expm1 so shifts of 1e-9 keep full precision
    return math.log1p((1.0 - w) * math.expm1(2.0 / 9.0 * dln_s) + w * math.expm1(dln_s)) - dln_s


def mu_charge(w=None):
    w = proton_light_fraction() if w is None else w
    return 2.0 / 9.0 + 7.0 / 9.0 * w - 1.0


def route_b_from_old(old_dln_mu, old_drift):
    """Map the old-lane MR1 numbers (Delta ln mu = Delta ln s; drift = d ln s/dt) to route B."""
    return dln_mu_exact(old_dln_mu), mu_charge() * old_drift


def report() -> dict:
    mr = importlib.import_module("core.03_lanes.observation.uet_mass_ratio_drift")
    old = mr.report()
    dl, dr = route_b_from_old(old["best_dlnmu_z089"], old["best_drift_per_yr"])
    return {"mu_charge": mu_charge(), "old_dlnmu_z089": old["best_dlnmu_z089"], "old_drift": old["best_drift_per_yr"],
            "route_b_dlnmu_z089": dl, "route_b_dmu_over_mu_z089": math.expm1(dl), "route_b_drift_per_yr": dr}


if __name__ == "__main__":  # pragma: no cover
    print(report())
