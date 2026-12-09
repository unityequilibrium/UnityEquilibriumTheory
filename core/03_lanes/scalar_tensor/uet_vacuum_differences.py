"""Wave VD1 (topic 0.12): the parent action when only differences of vacuum energy push on curvature.

Question (author, chat 2026-12-09: chose "only the differences", then "คำนวณเลย"): write the parent action's
cosmology so that a constant vacuum energy does not curve space, and check (1) the constant drops out exactly,
(2) Lambda comes back as one constant fixed once, (3) the earlier background (wave C1) is unchanged, (4) a drop of
vacuum energy at a phase transition, being a difference, still curves space, and by how much.

Established models used:
- Unimodular gravity / trace-free Einstein equations (Weinberg 1989, Rev. Mod. Phys. 61, 1; Ellis, van Elst,
  Murugan & Uzan 2011, CQG 28, 225007 [recall]): only the trace-free part of the metric equation is imposed, so any
  term proportional to g_mn (a constant vacuum energy) drops out; the Bianchi identity plus energy conservation
  return the full equation with Lambda as an integration constant.
- Padilla & Saltas 2015 (EPJC 75, 561 [recall]): unimodular gravity removes the vacuum zero point but the
  integration constant still has to absorb later changes; the tuning is moved, not removed.
- Jaffe 2005 (PRD 72, 021301; read in full for the topic 0.12 field map): Casimir forces measure differences.
- Parent action in FRW: wave C1 (`uet_frw_background.py`; Boisseau et al. 2000 equations), F = 1 + xi psi^2,
  W(psi) = Lambda_eff + m2 psi^2 / 2 + lam psi^4 / 4, kappa = 8 pi G = 1, H in units of today's H0.

[AI derivation; checked in core/05_tests/physics/test_vacuum_differences.py]
Trace-free FRW: for T^m_n = diag(-rho, p, p, p) the trace-free part is proportional to rho + p, which is zero for a
vacuum term (p = -rho); on the gravity side it is proportional to dH/dt. The trace-free equations are therefore
C1's dH/dt equation and the psi equation, neither of which contains W itself (only W'). The quantity
    C = 3 F H^2 + 3 H F' pi - (rho_m + rho_r + rho_v + pi^2 / 2 + W(psi))
has dC/dt = 0 identically (sympy, with general F, W and a vacuum rho_v decaying into radiation), so the Friedmann
constraint returns as 3 F H^2 + ... = rho + W + C with C fixed once by the initial data: Lambda is an integration
constant. Choosing C = 0 with the same W is GR (wave C1) exactly.

Results:
1. A constant added to W, or a vacuum energy that never changes, leaves a(t) and psi(t) unchanged: the absolute
   zero point of vacuum energy does not curve space (the 10^120 of the zero-point sum is not a question).
2. In the parent action Lambda enters as F(psi) Lambda: only the psi-independent part drops; the piece
   2 xi Lambda stays as a psi mass in m2. The action's Lambda and the observed one are separate numbers.
3. A vacuum energy that drops (a phase transition, here rho_v decaying into radiation) is a difference: before the
   drop the expansion sees C + rho_v, after it C. The drop curves space. With AI-recalled inputs:
   electroweak drop m_H^2 v^2 / 8 = 1.18e8 GeV^4 = 4.7e54 times the observed rho_Lambda (2.52e-47 GeV^4);
   QCD drop (bag constant B^1/4 = 145-235 MeV) 4.4e-4 to 3.0e-3 GeV^4 = 1.8e43 to 1.2e44 times rho_Lambda;
   the Planck zero-point sum (now not a question) would be 1.4e120 (reduced Planck mass cut-off).
   So under "only differences" the value before the electroweak transition must equal today's value plus these
   drops to about 1 part in 1e54: the 10^120 is gone, a 10^54 tuning against real differences remains.
4. Consequence for wave SC1 (4 pi seed): if the seed fixes Lambda at the end of inflation, later drops change it;
   the seed relation can only fix the value after the last drop (after the QCD transition) [AI inference].

What this does NOT fix: the value of C; whether quantum corrections keep the trace-free form (Padilla & Saltas);
the sizes of the transition drops are AI-recalled standard numbers, not derived here. Not UET-distinct: unimodular
gravity applied to the parent action.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np

# AI-recalled inputs (standard values; PDG / Planck 2018 [recall])
M_H = 125.25          # GeV
V_HIGGS = 246.22      # GeV
M_PL_REDUCED = 2.435e18  # GeV
RHO_LAMBDA = 2.52e-47    # GeV^4  (Omega_L 0.685, h 0.674)
BAG_QUARTER = (0.145, 0.235)  # GeV, MIT bag constant range


@dataclass(frozen=True)
class Model:
    """Parameters in units of today's matter density (kappa = 1), as in wave C1."""
    lambda_eff: float
    m2: float
    lam: float
    xi: float
    gamma: float = 0.0  # decay rate of a vacuum component rho_v into radiation (units of H0)

    def F(self, psi):
        return 1.0 + self.xi * psi * psi

    def dF(self, psi):
        return 2.0 * self.xi * psi

    def W(self, psi):
        return self.lambda_eff + 0.5 * self.m2 * psi * psi + 0.25 * self.lam * psi ** 4

    def dW(self, psi):
        return self.m2 * psi + self.lam * psi ** 3


def rates(m: Model, y, rho_m: float):
    """Trace-free equations: dH/dt, dpsi/dt, dpi/dt, drho_r/dt, drho_v/dt. W enters only through W'."""
    H, psi, pi, rho_r, rho_v = y
    F, dF = m.F(psi), m.dF(psi)
    A0 = -3.0 * H * pi + 6.0 * dF * H * H - m.dW(psi)
    B0 = -rho_m - 4.0 / 3.0 * rho_r - pi * pi - 2.0 * m.xi * pi * pi + H * dF * pi
    hdot = (B0 - dF * A0) / (2.0 * F + 3.0 * dF * dF)
    return np.array([hdot, pi, A0 + 3.0 * dF * hdot, -4.0 * H * rho_r + m.gamma * rho_v, -m.gamma * rho_v])


def constant_c(m: Model, y, rho_m: float) -> float:
    """C = 3 F H^2 + 3 H F' pi - (rho_m + rho_r + rho_v + pi^2/2 + W): the integration constant (effective Lambda
    is C + W(psi) + rho_v)."""
    H, psi, pi, rho_r, rho_v = y
    return (3.0 * m.F(psi) * H * H + 3.0 * H * m.dF(psi) * pi
            - (rho_m + rho_r + rho_v + 0.5 * pi * pi + m.W(psi)))


def h_from_constraint(m: Model, psi, pi, rho_m, rho_r, rho_v, c):
    """Positive H solving the returned constraint with integration constant c."""
    F, dF = m.F(psi), m.dF(psi)
    s = rho_m + rho_r + rho_v + 0.5 * pi * pi + m.W(psi) + c
    return (-3.0 * dF * pi + math.sqrt(9.0 * dF * dF * pi * pi + 12.0 * F * s)) / (6.0 * F)


def integrate(m: Model, y0, n_i: float, n_f: float, steps: int = 4000, rho_m_today: float = 1.0):
    """RK4 in N = ln a (dN = H dt); matter rho_m = rho_m_today e^{-3N}. Returns N grid and states."""
    N = np.linspace(n_i, n_f, steps + 1)
    h = N[1] - N[0]
    ys = np.empty((steps + 1, 5))
    y = np.array(y0, dtype=float)
    ys[0] = y

    def f(n, yy):
        return rates(m, yy, rho_m_today * math.exp(-3.0 * n)) / yy[0]

    for k in range(steps):
        n = N[k]
        k1 = f(n, y)
        k2 = f(n + h / 2, y + h / 2 * k1)
        k3 = f(n + h / 2, y + h / 2 * k2)
        k4 = f(n + h, y + h * k3)
        y = y + h / 6 * (k1 + 2 * k2 + 2 * k3 + k4)
        ys[k + 1] = y
    return N, ys


def transition_ratios() -> dict:
    """Vacuum-energy drops at the transitions over today's rho_Lambda (AI-recalled inputs)."""
    ew = M_H ** 2 * V_HIGGS ** 2 / 8.0
    qcd = [b ** 4 for b in BAG_QUARTER]
    return {"electroweak_GeV4": ew, "electroweak_ratio": ew / RHO_LAMBDA,
            "qcd_GeV4": qcd, "qcd_ratio": [q / RHO_LAMBDA for q in qcd],
            "planck_zero_point_ratio": M_PL_REDUCED ** 4 / RHO_LAMBDA}


if __name__ == "__main__":  # pragma: no cover
    print(transition_ratios())
