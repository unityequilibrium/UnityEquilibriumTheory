"""Wave QH2 (topic 0.3): can the one-psi window of QH1 keep the CMB acoustic angle?

Question
    QH1 (uet_one_psi_two_roles.py) found a narrow band, lambda of order 1e3 in units of rho_m0, where one psi gives an
    EMG-sized change of F at recombination and 1 + w0 >= 0.02 today within Cassini and lunar laser ranging. QH1 looked
    only at w(a) for a >= 0.4 and at F(z = 1090). Between those, the quartic field still swings with a large amplitude
    (psi of order 1) and stores energy lambda psi^4 / 4. How large is that energy, and can the window keep the CMB
    angle theta* = r_s / D_M that Planck measures to about 0.03 percent?

Field answer (B1): the field's EMG (Braglia et al. 2021, arXiv:2011.12934) uses a quartic potential too, but with
lambda large enough that the field is drained soon after matter-radiation equality (the "large quartic" end of QH1,
w0 = -1). No source was found for the QH1 band, where the swing lasts until z of a few; the question only arises from
UET's single-field choice (LITERATURE_MAP_HUBBLE_TENSION_2026-12-03.md). Not UET-distinct in its parts.

[AI derivation] steps
    1. Same background as QH1 and C2 (uet_frw_cmb.py: Boisseau et al. 2000 with radiation, massless neutrinos,
       kappa = 1, rho_m0 = 1, psi released at rest at z = 1e6). Lambda_eff closes the budget today.
    2. Field energy share Omega_psi(z) = (pi^2/2 + m^2 psi^2/2 + lambda psi^4/4) / (3 F H^2), and E(z) = H/H0 against
       LambdaCDM with the same omega_b, omega_m and Omega_m.
    3. theta* from C2's cmb_angle (z* from the Hu and Sugiyama 1996 fit, GR sound speed) against theta_lcdm at the same
       omega_b = 0.02237, omega_m = 0.14237 (AI reference values as in C2) and Omega_m = 0.30.
    4. Keeping omega_b, omega_m and the physical lambda fixed (lambda in units of rho_m0, which is fixed with omega_m)
       and m/H0 fixed, raise Omega_m (lower h = sqrt(omega_m / Omega_m)) until theta* equals LambdaCDM's. Lowering h
       lengthens D_M; if no Omega_m up to OM_MAX matches, the window cannot keep the angle at any h >= H_MIN.
    5. BAO-like ratio D_M(z)/r_s(z*) at z = 0.51, 1.32, 2.33 at the matched point against LambdaCDM (r_s at z* stands
       in for r_drag: AI approximation, the ratio of the two is set by early physics that the window barely changes).

Results (numbers in docs/standard/results/R_QH2_ONE_PSI_CMB_ANGLE.json)
    a. QH1's fine scan has 7 window points. In each the field holds 30-39 percent of the energy at z = 5-7 and
       H(z = 5) is 23-31 percent above LambdaCDM. At fixed densities and Omega_m = 0.30, theta* is 7.0-9.7 percent
       larger than LambdaCDM's, 230-320 times Planck's error.
    b. Lowering h does not restore the angle within h >= 0.45 at 5 of the 7 points (at xi = 0.02, lambda = 1e3,
       m = H0 the shift is still +0.64 percent at h = 0.45). The other 2 (xi = 0.05) match only at h = 0.46-0.47,
       and there D_M/r_s at z = 0.51, 1.32, 2.33 is 27-29, 17 and 12 percent above LambdaCDM's, against BAO
       errors of about 1 percent.
    So the QH1 window, where one psi does both roles in the background, is ruled out by the CMB angle before
    perturbations are considered. Cross-check with hi_class (patched, hiclass_uet_psi.patch): H(z) agrees with this
    code to 1e-4, F(z = 1090) to 2e-5, and the angle search gives the same answer (in the result note).

What the action does NOT fix: xi, psi_i, lambda, m. Window points are QH1's (AI scan values); omega_b, omega_m are
AI reference values. Natural units, kappa = 1, rho_m0 = 1.
"""

from __future__ import annotations

import importlib
import math
from dataclasses import dataclass

import numpy as np

c2 = importlib.import_module("docs.core.03_lanes.scalar_tensor.uet_frw_cmb")
qh1 = importlib.import_module("docs.core.03_lanes.scalar_tensor.uet_one_psi_two_roles")

OMEGA_B, OMEGA_M_H2 = c2.OMEGA_B_REF, c2.OMEGA_M_REF
OM_REF = 0.30
OM_MAX = 0.70           # h = 0.451 at omega_m = 0.14237 (AI search bound)
BAO_Z = (0.51, 1.32, 2.33)
PLANCK_THETA_REL = 3e-4  # Planck measures 100 theta* to about 0.03 percent (Planck 2018 VI)


def _model(xi, lam, m_over_H0, Om, strength=qh1.EMG_STRENGTH, steps=6000):
    psi_i = math.sqrt(strength / xi)
    return c2.calibrated(m_over_H0, xi, psi_i, Om, c2.r_ratio(OMEGA_M_H2), lam=lam, steps=steps)


def field_share(md, rn) -> np.ndarray:
    """rho_psi / (3 F H^2) along the run."""
    rho = 0.5 * rn.pi ** 2 + 0.5 * md.m2 * rn.psi ** 2 + 0.25 * md.lam * rn.psi ** 4
    return rho / (3.0 * md.F(rn.psi) * rn.H ** 2)


def e_lcdm(z, Om: float = OM_REF):
    r = c2.r_ratio(OMEGA_M_H2)
    H0sq = 1.0 / (3.0 * Om)
    a = 1.0 / (1.0 + np.asarray(z))
    return np.sqrt((a ** -3 + r * a ** -4 + 3.0 * H0sq - 1.0 - r) / 3.0) / math.sqrt(H0sq)


def d_m(rn, z: float) -> float:
    """Comoving distance to z on the run's grid (trapezoid in N), code units."""
    a = np.exp(rn.N)
    Nz = -math.log1p(z)
    sel = rn.N >= Nz
    f = 1.0 / (a * rn.H)
    Ns = np.concatenate([[Nz], rn.N[sel]])
    fs = np.concatenate([[np.interp(Nz, rn.N, f)], f[sel]])
    return float(np.trapezoid(fs, Ns))


def d_m_lcdm(z: float, Om: float, n: int = 4000) -> float:
    r = c2.r_ratio(OMEGA_M_H2)
    lam = 1.0 / Om - 1.0 - r

    def H(a):
        return np.sqrt((a ** -3 + r * a ** -4 + lam) / 3.0)
    x, w = np.polynomial.legendre.leggauss(n)
    u = 0.5 * math.log(1.0 / (1.0 + z)) * (1.0 - x)
    au = np.exp(u)
    return float(0.5 * math.log1p(z) * np.sum(w / (au * H(au))))


def rs_lcdm(Om: float) -> float:
    """r_s(z*) of LambdaCDM (code units) from theta_lcdm and D_M."""
    zs = c2.z_star(OMEGA_B, OMEGA_M_H2)
    return c2.theta_lcdm(OMEGA_B, OMEGA_M_H2, Om) * d_m_lcdm(zs, Om)


@dataclass(frozen=True)
class Forecast:
    xi: float
    lam: float
    m_over_H0: float
    peak_field_share: float
    z_peak: float
    E_ratio_z5: float
    theta_shift_fixed: float          # theta*_UET / theta*_LCDM - 1 at Omega_m = 0.30
    Om_match: float                   # nan if no match up to OM_MAX
    h_match: float
    bao_shift: tuple                  # (D_M/r_s)_UET / (D_M/r_s)_LCDM,Om=0.3 - 1 at BAO_Z, matched point


def theta_shift(xi, lam, m_over_H0, Om, steps=6000) -> float:
    md, rn = _model(xi, lam, m_over_H0, Om, steps=steps)
    th = c2.cmb_angle(md, rn, OMEGA_B, OMEGA_M_H2).theta_star
    return th / c2.theta_lcdm(OMEGA_B, OMEGA_M_H2, OM_REF) - 1.0


def forecast(xi, lam, m_over_H0, steps=6000, n_scan=9) -> Forecast:
    md, rn = _model(xi, lam, m_over_H0, OM_REF, steps=steps)
    z = np.exp(-rn.N) - 1.0
    share = field_share(md, rn)
    late = z < 50.0
    k = int(np.argmax(np.where(late, share, -np.inf)))
    E5 = float(np.interp(-math.log(6.0), rn.N, rn.H / rn.H0)) / float(e_lcdm(5.0))
    t0 = c2.cmb_angle(md, rn, OMEGA_B, OMEGA_M_H2).theta_star / c2.theta_lcdm(OMEGA_B, OMEGA_M_H2, OM_REF) - 1.0
    # scan Omega_m upward (h downward) for a sign change of the angle shift
    grid = np.linspace(OM_REF, OM_MAX, n_scan)
    vals = [t0] + [theta_shift(xi, lam, m_over_H0, Om, steps) for Om in grid[1:]]
    Om_m, bao = float("nan"), (float("nan"),) * len(BAO_Z)
    for i in range(1, len(grid)):
        if np.sign(vals[i]) != np.sign(vals[i - 1]):
            lo, hi, flo = grid[i - 1], grid[i], vals[i - 1]
            for _ in range(30):
                mid = 0.5 * (lo + hi)
                fm = theta_shift(xi, lam, m_over_H0, mid, steps)
                if np.sign(fm) == np.sign(flo):
                    lo, flo = mid, fm
                else:
                    hi = mid
            Om_m = 0.5 * (lo + hi)
            mdm, rnm = _model(xi, lam, m_over_H0, Om_m, steps=steps)
            rs = c2.cmb_angle(mdm, rnm, OMEGA_B, OMEGA_M_H2).r_s
            bao = tuple(d_m(rnm, zz) / rs / (d_m_lcdm(zz, OM_REF) / rs_lcdm(OM_REF)) - 1.0 for zz in BAO_Z)
            break
    h = math.sqrt(OMEGA_M_H2 / Om_m) if np.isfinite(Om_m) else float("nan")
    return Forecast(xi, lam, m_over_H0, float(share[k]), float(z[k]), E5 - 1.0, float(t0), Om_m, h, bao)


# QH1 window points (emg_sized, 1 + w0 >= 0.02, allowed today at Omega_m = 0.30), from QH1's fine scan
def window_points(steps=6000) -> list:
    pts = [qh1.point(xi, lam, m, steps=steps) for xi in qh1.REFINE_XI for m in qh1.SCAN_M for lam in qh1.REFINE_LAM]
    return [p for p in pts if np.isfinite(p.w0) and p.emg_sized and p.late_dark_energy and p.allowed_today]


def report(steps=6000) -> dict:
    win = window_points(steps)
    fc = [forecast(p.xi, p.lam, p.m_over_H0, steps) for p in win]
    matched = [f for f in fc if np.isfinite(f.Om_match)]
    return {
        "window_points": len(win),
        "min_peak_field_share": min(f.peak_field_share for f in fc),
        "max_peak_field_share": max(f.peak_field_share for f in fc),
        "min_theta_shift_fixed": min(f.theta_shift_fixed for f in fc),
        "max_theta_shift_fixed": max(f.theta_shift_fixed for f in fc),
        "matched_within_h_0.45": len(matched),
        "max_h_match": max((f.h_match for f in matched), default=float("nan")),
        "points": [f.__dict__ for f in fc],
    }
