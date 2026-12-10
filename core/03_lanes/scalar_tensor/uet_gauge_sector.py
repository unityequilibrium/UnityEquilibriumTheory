"""Wave GS1 (topic 0.21): the Standard Model gauge sector added to the parent action as given.

Question (author, chat 2026-12-10, "Add SM gauge as given"): if the SU(3) x SU(2) x U(1) fields and quarks are added
to the parent action exactly as the Standard Model has them, minimally coupled to the metric in which the parent
action's matter lives (the observer's, Jordan, frame), what do they feel of psi, and where does the mass gap scale
Lambda_QCD sit?

Physics (plain): in four dimensions the gauge-field energy is unchanged when lengths are stretched by the same factor
everywhere, so classically gluons and light do not feel F(psi) at all and do not push on psi (their energy has no
trace). Only the quantum trace anomaly gives QCD a scale, Lambda_QCD = mu exp(-8 pi^2 / (b0 g^2(mu))), and where
that scale sits depends on which frame holds the renormalization scale mu fixed.

[AI derivation; core/05_tests/physics/test_gauge_sector.py]
1. Weyl scaling: sqrt(-g) g^ma g^nb F_mn F_ab -> Omega^(D-4) times itself under g -> Omega^2 g; invariant only in D = 4.
2. Trace: T^m_m = (1 - D/4) F_ab F^ab, zero in D = 4; so the gauge sector does not source psi classically.
3. Radiation: rho_E a_E^4 = rho a^4 with rho_E = rho/F^2 and a_E = sqrt(F) a; the same in both frames.
4. Dimensional transmutation: one-loop Lambda_QCD is the same at every mu along the running (identity).
5. Scale held in the observer frame (as for every other mass of the parent action): Lambda_QCD / m_e is fixed and
   mu = m_p/m_e cannot move through gravity; the only species-dependent channel stays the portal g_c (MR1).
6. Scale held in the frame where gravity is fixed instead: Lambda_QCD,J proportional to sqrt(F), so
   Delta ln mu = (1/2) ln[F(z)/F(0)] (proton mass taken as all QCD scale). At T040's best point this gives a number
   far above the methanol and clock data (reported, no card), so the scale must sit with the other masses.

Nearest known theory: scalar-tensor gravity with minimally coupled matter (conformal invariance of 4D Maxwell and
Yang-Mills); the trace anomaly and the frame of the renormalization scale as in Damour & Donoghue 2010 and
Shaposhnikov & Zenhaeusern 2009 (Card v2 decision 5 is the same choice in the scale-invariant model). Not
UET-distinct. What this does NOT do: prove the mass gap (the Clay problem is pure Yang-Mills on flat space).
"""

from __future__ import annotations

import importlib
import math

import numpy as np

mr = importlib.import_module("core.03_lanes.observation.uet_mass_ratio_drift")
cf, frw = mr.cf, mr.frw

B0_PURE_SU3 = 11.0  # b0 = 11 N/3 for SU(3) without quarks


def inverse(g):
    return np.linalg.inv(g)


def ym_density(g, Fmn):
    """sqrt(-g) g^ma g^nb F_mn F_ab for one field-strength component set (any D, Lorentzian g)."""
    gi = inverse(g)
    F_up = gi @ Fmn @ gi.T
    return math.sqrt(abs(np.linalg.det(g))) * float(np.sum(Fmn * F_up))


def weyl_ratio(g, Fmn, omega):
    return ym_density(omega**2 * g, Fmn) / ym_density(g, Fmn)


def stress_tensor(g, Fmn):
    """T_mn = F_ma F_n^a - (1/4) g_mn F^2 (lower indices)."""
    gi = inverse(g)
    F2 = float(np.sum(Fmn * (gi @ Fmn @ gi.T)))
    return Fmn @ gi @ Fmn.T - 0.25 * g * F2, F2


def stress_trace(g, Fmn):
    T, _ = stress_tensor(g, Fmn)
    return float(np.trace(inverse(g) @ T))


def radiation_einstein(rho, a, F):
    return rho / F**2, math.sqrt(F) * a


def running_coupling(g2_ref, mu_ref, mu, b0=B0_PURE_SU3):
    """One-loop 1/g^2(mu) = 1/g^2(mu_ref) + (b0 / 8 pi^2) ln(mu/mu_ref)."""
    return 1.0 / (1.0 / g2_ref + b0 / (8.0 * math.pi**2) * math.log(mu / mu_ref))


def lambda_qcd(g2, mu, b0=B0_PURE_SU3):
    return mu * math.exp(-8.0 * math.pi**2 / (b0 * g2))


def dln_mu_scheme(F_z, F_0, scheme):
    """Change of ln(Lambda_QCD/m_e) between z and today for the two frames holding the renormalization scale."""
    if scheme == "observer":
        return 0.0
    if scheme == "gravity_fixed":
        return 0.5 * math.log(F_z / F_0)
    raise ValueError(scheme)


def drift_scheme(F_0, dF_0, dpsi_dN, scheme, h0_per_yr=mr.H0_PER_YR):
    if scheme == "observer":
        return 0.0
    return 0.5 * dF_0 * dpsi_dN / F_0 * h0_per_yr


def report() -> dict:
    bg, _ = frw.calibrated(cf.BEST[1], cf.BEST[2], cf.BEST[0], omega_m0=cf.OM, steps=1200)
    pz, p0, d0 = mr.history_point(bg, cf.BEST[0], z=0.88582)
    out = {}
    for s in ("observer", "gravity_fixed"):
        out[s] = {"dln_mu_z0886": dln_mu_scheme(bg.F(pz), bg.F(p0), s),
                  "drift_per_yr": drift_scheme(bg.F(p0), bg.dF(p0), d0, s)}
    out["psi_z"], out["psi_0"], out["dpsi_dN_0"] = pz, p0, d0
    return out


if __name__ == "__main__":  # pragma: no cover
    print(report())
