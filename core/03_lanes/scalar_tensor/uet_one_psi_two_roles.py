"""Wave QH1 (topic 0.3): can one psi of the parent action be both early modified gravity and late thawing dark energy?

Question
    The parent action contains Early Modified Gravity (EMG; Braglia et al. 2021, arXiv:2011.12934; Franco Abellan
    et al. 2023, arXiv:2308.12345), the field's nonminimal-coupling route that narrows the Hubble tension: psi sits
    still in the radiation era, the curvature term xi R psi pushes it once matter dominates, and a quartic term
    lambda psi^4 / 4 stops the push so that psi oscillates and fades (topics/0.3_Cosmology_Hubble_Tension/Doc/
    ANALYSIS_PARENT_ACTION_EMG_2026-11-17.md). Test Cards T040 and T041 used the same psi in another role: a massive
    field (m about 3 H0) still displaced today, thawing into dark energy with w0 about -0.9 to -0.97. Can one psi,
    with one set of parameters, do both?

Field answer (B1): the field treats the two as separate models (EMG; thawing or extended quintessence, Perrotta,
Baccigalupi and Matarrese 1999). No source asking for one field to do both was found in the field map
(topics/0.3_Cosmology_Hubble_Tension/Doc/LITERATURE_MAP_HUBBLE_TENSION_2026-12-03.md). The question only arises
because the parent action has a single psi. Not UET-distinct in its parts; the conflict is a statement about UET's
single-field choice.

Equations: the C2 background (core/03_lanes/scalar_tensor/uet_frw_cmb.py, Boisseau et al. 2000 with radiation;
kappa = 1, rho_m0 = 1, psi in units of the reduced Planck mass), W = Lambda_eff + m^2 psi^2/2 + lambda psi^4/4,
psi released at rest at z = 1e6. UET's Lambda F(psi) term only shifts m^2 by 2 xi Lambda (2026-11-17 note), so it is
absorbed in m.

[AI derivation] steps
    1. Matter era, small psi, no potential: R = 3 H^2, so psi'' + 3 H psi' = 3 xi H^2 psi, and in N = ln a
       psi_NN + (3/2) psi_N - 3 xi psi = 0. The growing mode is psi ~ a^s with
       s = (-3/2 + sqrt(9/4 + 12 xi))/2 (s = 0.33 at xi = 0.2). Without a potential that stops it, psi grows
       by (a0/a_eq)^s from matter-radiation equality to today and breaks the Cassini bound.
    2. Quartic stop: once lambda psi^2 exceeds H^2, psi oscillates in a quartic well; the averaged equation of
       state is 1/3 (virial theorem for V ~ psi^4), so the envelope falls as 1/a and rho_psi a^4 stays constant.
       From recombination to today the amplitude falls by about 10^3 and the energy by about 10^12 relative to
       what it would have been.
    3. Late thawing needs psi displaced today by of order 0.1 (T040/T041 best points); Cassini needs
       |gamma - 1| = F'^2/(F + 2 F'^2) < 2.3e-5, so psi0 < about 2.4e-3/xi. EMG needs xi psi_i^2 about 0.033
       (Franco Abellan et al. 2023), so a small xi needs psi_i of order 1.
    4. The numerical scan (report()) checks whether any point gives both: an EMG-sized change of F at
       recombination and an apparent dark energy with 1 + w0 >= 0.02 (AI threshold; T041's best point has 0.034),
       while passing Cassini and lunar laser ranging today.

Results (numbers in docs/standard/results/R_QH1_ONE_PSI_TWO_ROLES.json; 56 coarse + 54 fine runs, one failed
numerically at xi = 0.2, lambda = 0, m = 3H0 and is dropped):
    a. lambda = 0: psi grows and breaks Cassini at every xi. lambda >= 1e5 (code units, rho_m0 = 1): psi is
       drained, the EMG-sized change of F stays but w0 = -1.00 +- 0.01. This is the estimate made in words
       before the run.
    b. That estimate missed a window: for lambda of order 1e3 the quartic only takes over near z ~ 10, psi is
       in a slow swing today, and one psi gives both an EMG-sized change of F at recombination (3.6-4.1 percent)
       and w0 between -0.90 and -0.97 within Cassini. The window is narrow (a factor of about 2 in lambda) and
       w0 swings periodically with lambda between about -0.8 and -1.4, so it is a phase coincidence.
    c. In every point of that window wa >= -0.003: w falls or stays flat toward today, the opposite of the
       thawing shape (wa < 0) of T040 (-0.12), T041 (-0.05) and the free CPL fit of T041 (-0.49). Points with a
       clearly negative wa (xi = 0.05-0.1, lambda = 1e3) need psi0 large enough to break Cassini.
    So one psi can play both roles in the background, but only in a tuned band and with the late shape that the
    data used in T040/T041 did not prefer. A background run cannot say whether the window fits the CMB and
    structure growth (psi changes G through the whole matter era); that needs a Boltzmann code and a Test Card.

What the action does NOT fix: xi, psi_i, lambda, m. All scan values are AI choices around the published EMG fit;
the EMG strength xi psi_i^2 = 0.033 is the fitted value of Franco Abellan et al. 2023 (Planck + ACT + SPT), read in
the 2026-11-17 note, not a UET prediction.
"""

from __future__ import annotations

import importlib
import math
from dataclasses import dataclass

import numpy as np

c2 = importlib.import_module("docs.core.03_lanes.scalar_tensor.uet_frw_cmb")

OMEGA_M = 0.30           # AI reference value, as in C2
OMEGA_M_H2 = 0.14237     # AI reference value, as in C2
Z_REC = 1090.0
EMG_STRENGTH = 0.033     # xi psi_i^2, Franco Abellan et al. 2023 (Planck + ACT + SPT), 0.033 +- 0.014
CASSINI_GAMMA = 2.3e-5   # |gamma - 1| (Bertotti et al. 2003), as in C1
LLR_GDOT_H0 = 2.2e-3     # |dG/dt / G| / H0, as in C1
THAW_MIN = 0.02          # 1 + w0 counted as "thawing" (AI threshold)


def growth_exponent(xi: float) -> float:
    """Growing-mode exponent of psi ~ a^s in the matter era (small psi, no potential)."""
    return (-1.5 + math.sqrt(2.25 + 12.0 * xi)) / 2.0


def cassini_psi_ceiling(xi: float) -> float:
    """Largest |psi0| with |gamma - 1| = F'^2/(F + 2 F'^2) below the Cassini bound, F = 1 + xi psi^2."""
    lo, hi = 0.0, 10.0
    for _ in range(200):
        p = 0.5 * (lo + hi)
        F, dF = 1.0 + xi * p * p, 2.0 * xi * p
        if dF * dF / (F + 2.0 * dF * dF) < CASSINI_GAMMA:
            lo = p
        else:
            hi = p
    return lo


def pure_matter_run(xi: float, psi_i: float = 1e-6, steps: int = 4000, z_i: float = 1e6):
    """Matter-only universe (no radiation, no Lambda, no potential): returns N and psi."""
    md = c2.Model(0.0, 0.0, 0.0, xi, 0.0)
    N, y = c2.integrate(md, psi_i, steps, z_i)
    return N, y[:, 0]


def quartic_run(lam: float, psi_i: float, steps: int = 6000, z_i: float = 1e6):
    """Minimally coupled psi with only the quartic term, in matter plus radiation (no Lambda)."""
    md = c2.Model(0.0, 0.0, lam, 0.0, c2.r_ratio(OMEGA_M_H2))
    N, y = c2.integrate(md, psi_i, steps, z_i)
    return md, N, y


@dataclass(frozen=True)
class Point:
    xi: float
    psi_i: float
    lam: float
    m_over_H0: float
    dF_rec: float          # F(z = 1090)/F0 - 1
    w0: float
    wa: float
    psi0: float
    gamma_minus_1: float
    gdot_over_G_H0: float
    psi_energy_fraction: float   # rho_psi today over 3 F0 H0^2

    @property
    def allowed_today(self) -> bool:
        return abs(self.gamma_minus_1) < CASSINI_GAMMA and abs(self.gdot_over_G_H0) < LLR_GDOT_H0

    @property
    def emg_sized(self) -> bool:
        return 0.019 <= self.dF_rec <= 0.047

    @property
    def late_dark_energy(self) -> bool:
        """Apparent dark energy away from a cosmological constant today: 1 + w0 >= THAW_MIN."""
        return 1.0 + self.w0 >= THAW_MIN

    @property
    def thawing(self) -> bool:
        """Thawing shape (w rising toward today, wa < 0) as in T040/T041 and the DESI preference."""
        return self.late_dark_energy and self.wa < 0.0


def diagnose(md, rn, xi, psi_i, lam, m_over_H0) -> Point:
    a = np.exp(rn.N)
    psi, pi, H = rn.psi, rn.pi, rn.H
    Hd, _ = c2.accelerations(md, psi, pi, a, H)
    F0 = float(md.F(psi[-1]))
    rm, rr = a**-3, md.r * a**-4
    rde = 3.0 * F0 * H * H - rm - rr
    pde = -2.0 * F0 * Hd - rm - 4.0 / 3.0 * rr - rde
    sel = a >= 0.4
    A = np.column_stack([np.ones(sel.sum()), 1.0 - a[sel]])
    (w0, wa), *_ = np.linalg.lstsq(A, (pde / rde)[sel], rcond=None)
    k = int(np.argmin(np.abs(a - 1.0 / (1.0 + Z_REC))))
    dF0 = float(md.dF(psi[-1]))
    rho_psi = 0.5 * pi[-1] ** 2 + 0.5 * md.m2 * psi[-1] ** 2 + 0.25 * md.lam * psi[-1] ** 4
    return Point(xi, psi_i, lam, m_over_H0, float(md.F(psi[k])) / F0 - 1.0, float(w0), float(wa), float(psi[-1]),
                 -dF0 * dF0 / (F0 + 2.0 * dF0 * dF0), -dF0 * float(pi[-1]) / F0 / rn.H0,
                 float(rho_psi / (3.0 * F0 * rn.H0 ** 2)))


def point(xi: float, lam: float, m_over_H0: float, strength: float = EMG_STRENGTH, steps: int = 6000) -> Point:
    psi_i = math.sqrt(strength / xi)
    md, rn = c2.calibrated(m_over_H0, xi, psi_i, OMEGA_M, c2.r_ratio(OMEGA_M_H2), lam=lam, steps=steps)
    return diagnose(md, rn, xi, psi_i, lam, m_over_H0)


SCAN_XI = (0.02, 0.05, 0.1, 0.2)
SCAN_LAM = (0.0, 1e2, 1e3, 1e4, 1e5, 1e6, 1e8)
SCAN_M = (1.0, 3.0)


REFINE_XI = (0.02, 0.05, 0.1)
REFINE_LAM = (200.0, 300.0, 500.0, 700.0, 1000.0, 1500.0, 2000.0, 3000.0, 5000.0)


def scan(steps: int = 6000) -> list[Point]:
    coarse = [point(xi, lam, m, steps=steps) for xi in SCAN_XI for lam in SCAN_LAM for m in SCAN_M]
    fine = [point(xi, lam, m, steps=steps) for xi in REFINE_XI for m in SCAN_M for lam in REFINE_LAM]
    return coarse + fine


def report(steps: int = 6000) -> dict:
    pts = [p for p in scan(steps) if np.isfinite(p.w0)]
    both = [p for p in pts if p.emg_sized and p.thawing and p.allowed_today]
    late = [p for p in pts if p.emg_sized and p.late_dark_energy and p.allowed_today]
    emg_ok = [p for p in pts if p.emg_sized and p.allowed_today]
    return {
        "runs": len(pts),
        "emg_sized_and_allowed": len(emg_ok),
        "max_1_plus_w0_among_emg_allowed": max((1.0 + p.w0 for p in emg_ok), default=float("nan")),
        "emg_and_late_dark_energy": len(late),
        "max_wa_among_those": max((p.wa for p in late), default=float("nan")),
        "min_wa_among_those": min((p.wa for p in late), default=float("nan")),
        "both_roles": len(both),
        "thawing_and_allowed": sum(1 for p in pts if p.thawing and p.allowed_today),
        "points": [p.__dict__ for p in pts],
    }
