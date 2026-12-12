"""Wave PM1 (core, scalar sector): does the action fix the psi mass, and how small can it naturally be?

Question: the Theory Card lists m_psi2 = mu2/k as an independent parameter, so the action leaves m_psi free at tree level.
Route B (author 2026-12-11) makes every Standard Model mass carry psi, s(psi) = exp(beta_s psi / M), and the
non-minimal coupling makes masses carry psi^2 in the Einstein frame, m F^(-1/2) with F = 1 + xi_c psi^2 / M^2
(M the reduced Planck mass). Loops of massive particles then feed psi a mass. How large is it?

[AI derivation; core/05_tests/physics/test_uet_psi_loop_mass.py]
1. One loop (Coleman-Weinberg, MS-bar) for a Dirac fermion with N_c colours and field-dependent mass M(psi):
   V = -(N_c / 16 pi^2) M^4 [ln(M^2/mu^2) - 3/2].
2. Linear route-B coupling, M^2 = m^2 exp(2 b psi), b = beta_s / M:
   V''(0) = N_c b^2 m^4 [1/2 + 2 ln(mu/m)] / pi^2, so at mu = m: delta m^2 = N_c beta_s^2 m^4 / (2 pi^2 M^2).
3. Quadratic xi coupling, M^2 = m^2 / F = m^2 (1 - xi_c psi^2 / M^2 + ...):
   V''(0) = (dV/dM^2)(d^2 M^2/dpsi^2) with dV/dM^2 = -(N_c/16 pi^2) M^2 [2 ln(M^2/mu^2) - 2];
   at mu = m: delta m^2 = -N_c xi_c m^4 / (4 pi^2 M^2).
   Its sign follows the classical matter term m_eff^2 = m^2 - xi_c kappa (rho - 3p): xi_c > 0 lowers it.
4. The top quark dominates (m^4). W, Z and H loops (the vev carries psi) are the same order with the opposite sign;
   their cancellation against the top would itself be a tuning. Only the top is computed (AI choice).
Natural size (field criterion of technical naturalness, AI choice; not a law of the action): m_psi >= |delta m|.
Nearest known theory: naturalness of light dilaton and ultralight scalar dark matter (the field notes that current
d_me bounds sit about 1e6 above "natural" values, 2507.12514). Scheme: the mu dependence is the running of m_psi^2;
the finite piece at mu = m_f is the irreducible size. Not UET-distinct.
What the action does not fix: m_psi itself, and whether the author's "only differences of zero-point energy
gravitate" removes the xi loop (that is a research question).
"""

from __future__ import annotations

import math

M_REDUCED_PLANCK_EV = 2.435e27  # [recall]
M_TOP_EV = 1.727e11  # [recall] PDG-level pole mass
BETA_S_T051 = 8.8e-6  # T051 route-B bound (MICROSCOPE)


def cw_potential(mass2, mu, n_c=3):
    """One-loop Coleman-Weinberg potential of a Dirac fermion (4 real degrees of freedom), MS-bar."""
    return -(4.0 * n_c / (64.0 * math.pi ** 2)) * mass2 ** 2 * (math.log(mass2 / mu ** 2) - 1.5)


def dm2_linear(m, beta_s, mu=None, n_c=3, mbar=M_REDUCED_PLANCK_EV):
    """V''(0) for M^2 = m^2 exp(2 b psi), b = beta_s / mbar."""
    mu = m if mu is None else mu
    b = beta_s / mbar
    return n_c * b ** 2 * m ** 4 * (0.5 + 2.0 * math.log(mu / m)) / math.pi ** 2


def dm2_quadratic(m, xi_c, mu=None, n_c=3, mbar=M_REDUCED_PLANCK_EV):
    """V''(0) for M^2 = m^2 / (1 + xi_c psi^2 / mbar^2)."""
    mu = m if mu is None else mu
    dv_dm2 = -(n_c / (16.0 * math.pi ** 2)) * m ** 2 * (2.0 * math.log(m ** 2 / mu ** 2) - 2.0)
    return dv_dm2 * (-2.0 * xi_c * m ** 2 / mbar ** 2)


def natural_floor(beta_s=BETA_S_T051, xi_c=0.0, m=M_TOP_EV):
    """Smallest natural |m_psi| (eV) from the top loop: sqrt(|dm2_linear| + |dm2_quadratic|)."""
    return math.sqrt(abs(dm2_linear(m, beta_s)) + abs(dm2_quadratic(m, xi_c)))


def beta_s_natural_max(m_psi):
    """Largest beta_s for which the top loop alone stays below m_psi^2."""
    return m_psi / math.sqrt(dm2_linear(M_TOP_EV, 1.0))


def xi_c_natural_max(m_psi):
    """Largest |xi_c| for which the top loop alone stays below m_psi^2."""
    return m_psi ** 2 / abs(dm2_quadratic(M_TOP_EV, 1.0))


def summary() -> dict:
    return {
        "floor_linear_T051_eV": natural_floor(BETA_S_T051, 0.0),
        "floor_quadratic_xi1_eV": natural_floor(0.0, 1.0),
        "beta_s_max": {m: beta_s_natural_max(m) for m in (1e-22, 1e-20, 1e-18, 1e-16, 1e-10)},
        "xi_c_max": {m: xi_c_natural_max(m) for m in (1e-22, 1e-20, 1e-18, 1e-16, 1e-10)},
    }


if __name__ == "__main__":
    import json

    print(json.dumps(summary(), indent=2))
