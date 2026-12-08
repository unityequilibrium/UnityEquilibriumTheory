"""Wave QH3 (topic 0.3): psi with a negative curvature coupling xi_c: stronger early gravity, BBN and the CMB angle.

Question
    With xi_c > 0 (EMG, QH1, QH2) a displaced psi makes F = 1 + xi_c psi^2 larger early on, so cosmological gravity
    (G proportional to 1/F) is weaker before recombination, and the quartic swing that fades it costs the CMB angle.
    With xi_c < 0 a displaced psi makes early gravity stronger, the sign Ye (2026, PRD 114, L061301) reports (about 5
    percent), and the curvature term pulls psi back toward zero once matter dominates, so psi fades without a quartic
    term. For which (xi_c, xi_c psi_i^2) does that happen within Cassini and lunar laser ranging today, how strong is
    gravity at BBN and at recombination, and which way, and how far, does H0 move when the CMB angle is held fixed?

Field (B1): nonminimal coupling with negative xi is studied as a scalar-tensor answer to the H0 tension; Ballardini et
al. 2020 (JCAP 10, 044, arXiv:2004.14349 [abstract]) fit F = N_pl^2 + xi sigma^2 with conformal coupling xi = -1/6
to Planck 2018 + BAO and report a higher H0 (tension 4.4 sigma -> 2.3 sigma). BBN bound: G_BBN/G0 = 0.99 +0.06 -0.05
at 2 sigma (Alvey et al. 2020, arXiv:1910.10730 [abstract]). Neutron stars: T001's map beta0 = -2 xi_c puts xi_c < 0
at beta0 > 0, where spontaneous scalarization does not occur (it needs beta0 below about -4.35; Damour and
Esposito-Farese 1993 [memory]). Not UET-distinct: the parent action with m_psi = lambda_psi = 0 is this field model.

[AI derivation] steps
    1. Radiation era: R is fixed by the small matter trace only, so psi stays at psi_i and
       G_BBN/G0 = F0 / F(psi_i) = F0 / (1 + s), s = xi_c psi_i^2 < 0 (F0 -> 1 when psi0 -> 0). s = -0.05 gives 1.053.
    2. Matter era (small psi, no potential): psi_NN + (3/2) psi_N - 3 xi_c psi = 0. For -3/16 < xi_c < 0 both roots
       are negative: psi ~ a^q, q = (-3/2 + sqrt(9/4 + 12 xi_c))/2 (slow decay). For xi_c < -3/16 psi oscillates under
       an envelope a^(-3/4). From matter-radiation equality to today a^(-3/4) is a factor of about 450.
    3. Today: Cassini |gamma - 1| = F'^2/(F + 2F'^2) < 2.3e-5 and LLR |dG/dt / G| < 2.2e-3 H0 bound xi_c psi0.
    4. CMB angle: stronger gravity before recombination raises H there and shrinks r_s, so theta* falls at fixed
       densities; holding theta* fixed then needs a smaller D_M, i.e. a higher H0. C2's cmb_angle and the QH2 search
       (h moved in both directions) give the H0 needed and the BAO-like ratios D_M/r_s there (r_s(z*) in place of
       r_drag; z* fit and sound speed as in GR: AI approximations, as in C2 and QH2).

Results (15 runs, xi_c in {-0.05, -1/6, -0.5, -1, -3}, s in {-0.02, -0.05, -0.08}; numbers in
docs/standard/results/R_QH3_NEGATIVE_XI_EARLY_GRAVITY.json)
    a. G_BBN/G0 = 1/(1 + s) for |xi_c| >= 1/6: 1.020, 1.053, 1.087. Ye's 5 percent (s = -0.05) sits just above the
       BBN 2-sigma edge 1.05; s = -0.08 is outside it.
    b. Slow decay (xi_c = -0.05) keeps gravity strong at recombination (G_rec/G0 = 1.012-1.052) and the h that
       restores theta* is 0.709-0.774 (reference 0.689), but gamma - 1 = -(0.7-3.0)e-3 and dG/dt/G = -(1.2-5.0)e-3 H0
       break Cassini and LLR at all three s.
    c. Fast decay (xi_c <= -0.5) passes Cassini and LLR by orders of magnitude, but psi has faded by recombination
       (G_rec/G0 <= 1.006), so h rises at most to 0.711 (xi_c = -0.5, s = -0.08, whose G_BBN 1.087 breaks BBN).
    d. xi_c = -1/6 (conformal) passes today only at s = -0.02 (h = 0.707, gamma - 1 = -1.3e-5).
    e. At the matched points D_M/r_s at z = 0.51, 1.32, 2.33 is lower than LambdaCDM's, by about three times the
       fixed-density angle shift (-0.3 to -6.5 percent).
    So among runs allowed today and inside the BBN 2-sigma band h is at most 0.707 (+2.6 percent), short of the local
    0.73; the trade-off is set by one number, how fast psi decays in the matter era. Same direction as Ballardini et
    al. 2020 (tension reduced, not removed). Background forecast, no data opened.

What the action does NOT fix: xi_c, psi_i (scan values are AI choices around Ye's 5 percent and the EMG size). m_psi
and lambda_psi set to zero (their effect is the subject of QH1/QH2). Natural units, kappa = 1, rho_m0 = 1.
"""

from __future__ import annotations

import importlib
import math
from dataclasses import dataclass

import numpy as np

c2 = importlib.import_module("docs.core.03_lanes.scalar_tensor.uet_frw_cmb")
qh2 = importlib.import_module("docs.core.03_lanes.scalar_tensor.uet_one_psi_cmb_forecast")

OMEGA_B, OMEGA_M_H2 = c2.OMEGA_B_REF, c2.OMEGA_M_REF
OM_REF = qh2.OM_REF
H_REF = math.sqrt(OMEGA_M_H2 / OM_REF)
Z_REC = 1090.0
CASSINI_GAMMA = 2.3e-5
LLR_GDOT_H0 = 2.2e-3
BBN_2SIGMA = (0.94, 1.05)       # Alvey et al. 2020: 0.99 +0.06 -0.05 (2 sigma)
OM_RANGE = (0.15, 0.45)         # h from 0.974 to 0.562 at omega_m = 0.14237 (AI search range)


def matter_era_exponent(xi: float) -> complex:
    """Growing (least decaying) root of q^2 + (3/2) q - 3 xi = 0; complex for xi < -3/16."""
    d = 2.25 + 12.0 * xi
    return complex((-1.5 + math.sqrt(d)) / 2.0) if d >= 0 else complex(-0.75, math.sqrt(-d) / 2.0)


def model(xi: float, s: float, Om: float = OM_REF, steps: int = 4000):
    """Massless psi, no quartic, released at rest at z = 1e6 with xi psi_i^2 = s (s and xi of the same sign)."""
    psi_i = math.sqrt(s / xi)
    return c2.calibrated(0.0, xi, psi_i, Om, c2.r_ratio(OMEGA_M_H2), lam=0.0, steps=steps)


def g_ratio(md, rn, z: float) -> float:
    """Cosmological G(z)/G0 = F0 / F(z)."""
    F = md.F(rn.psi)
    return float(F[-1] / np.interp(-math.log1p(z), rn.N, F))


def today(md, rn) -> tuple[float, float]:
    F0, dF0 = float(md.F(rn.psi[-1])), float(md.dF(rn.psi[-1]))
    return -dF0 * dF0 / (F0 + 2.0 * dF0 * dF0), -dF0 * float(rn.pi[-1]) / F0 / rn.H0


def theta_shift(xi: float, s: float, Om: float, steps: int = 4000) -> float:
    md, rn = model(xi, s, Om, steps)
    return c2.cmb_angle(md, rn, OMEGA_B, OMEGA_M_H2).theta_star / c2.theta_lcdm(OMEGA_B, OMEGA_M_H2, OM_REF) - 1.0


@dataclass(frozen=True)
class Point:
    xi: float
    s: float
    G_bbn: float
    G_rec: float
    gamma_minus_1: float
    gdot_over_G_H0: float
    theta_shift_fixed: float
    h_match: float
    bao_shift: tuple

    @property
    def allowed_today(self) -> bool:
        return abs(self.gamma_minus_1) < CASSINI_GAMMA and abs(self.gdot_over_G_H0) < LLR_GDOT_H0

    @property
    def bbn_ok(self) -> bool:
        return BBN_2SIGMA[0] <= self.G_bbn <= BBN_2SIGMA[1]


def point(xi: float, s: float, steps: int = 4000, n_scan: int = 7) -> Point:
    md, rn = model(xi, s, OM_REF, steps)
    gm1, gdot = today(md, rn)
    t0 = c2.cmb_angle(md, rn, OMEGA_B, OMEGA_M_H2).theta_star / c2.theta_lcdm(OMEGA_B, OMEGA_M_H2, OM_REF) - 1.0
    # theta* falls with stronger early gravity: lower Omega_m (higher h) to restore it, and vice versa
    lo_end = OM_RANGE[0] if t0 < 0 else OM_RANGE[1]
    grid = np.linspace(OM_REF, lo_end, n_scan)
    vals = [t0] + [theta_shift(xi, s, Om, steps) for Om in grid[1:]]
    h, bao = float("nan"), (float("nan"),) * len(qh2.BAO_Z)
    for i in range(1, len(grid)):
        if np.sign(vals[i]) != np.sign(vals[i - 1]):
            a, b, fa = grid[i - 1], grid[i], vals[i - 1]
            for _ in range(25):
                mid = 0.5 * (a + b)
                fm = theta_shift(xi, s, mid, steps)
                if np.sign(fm) == np.sign(fa):
                    a, fa = mid, fm
                else:
                    b = mid
            Om_m = 0.5 * (a + b)
            h = math.sqrt(OMEGA_M_H2 / Om_m)
            mdm, rnm = model(xi, s, Om_m, steps)
            rs = c2.cmb_angle(mdm, rnm, OMEGA_B, OMEGA_M_H2).r_s
            bao = tuple(qh2.d_m(rnm, z) / rs / (qh2.d_m_lcdm(z, OM_REF) / qh2.rs_lcdm(OM_REF)) - 1.0
                        for z in qh2.BAO_Z)
            break
    return Point(xi, s, g_ratio(md, rn, 1e6), g_ratio(md, rn, Z_REC), gm1, gdot, float(t0), h, bao)


SCAN_XI = (-0.05, -1.0 / 6.0, -0.5, -1.0, -3.0)
SCAN_S = (-0.02, -0.05, -0.08)


def report(steps: int = 4000) -> dict:
    pts = [point(xi, s, steps) for xi in SCAN_XI for s in SCAN_S]
    ok = [p for p in pts if p.allowed_today]
    return {
        "runs": len(pts),
        "allowed_today": len(ok),
        "h_ref": H_REF,
        "points": [p.__dict__ | {"allowed_today": p.allowed_today, "bbn_ok": p.bbn_ok} for p in pts],
    }
