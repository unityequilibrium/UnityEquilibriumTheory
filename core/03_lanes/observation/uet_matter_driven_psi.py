"""Sandbox (no claim): how far does a massless psi move if matter alone drives it, with the coupling at the T051 MICROSCOPE bound?

Note: core/NOTE_MATTER_DRIVEN_PSI_2026-12-12.md. [AI sketch] Field class: matter-driven dilaton motion (Damour-Nordtvedt 1993,
Damour-Polyakov 1994 [recall]). Klein-Gordon in N = ln a, phi in reduced Planck units, no potential:
    phi'' + (3 + dlnH/dN) phi' = -3 Omega_m(N) beta_eff
beta_N = sqrt(alpha/2) with alpha the T051 bound at lambda >= 1e8 m; route B: beta_s = beta_N / 0.30 (nucleon mass moves 0.30 as
fast as s, wave NP3); dln s = beta_s dphi. Cosmology values are [recall] (Planck 2018-like). Not UET-distinct.
Two AI cases for what drives psi: baryons only, or dark matter with the full s charge plus baryons.
"""
import numpy as np
from scipy.integrate import solve_ivp

OM, OB, OR, H0 = 0.315, 0.049, 9.1e-5, 67.4  # [recall] Planck 2018-like
ALPHA_T051 = (1.911e-15 / 5.1198e-10) ** 2  # T051 strength at lambda >= 1e8 m
Q_NUCLEON = 0.30  # route B: nucleon mass moves 0.30 as fast as s (NP3)
Z_BBN, Z_OKLO = 4e8, 0.14  # z of BBN; z ~ 0.14 for 1.8 Gyr ago [recall]


def couplings(alpha=ALPHA_T051, q_n=Q_NUCLEON):
    """beta_N = sqrt(alpha/2) for nucleons; beta_s = beta_N / q_n for ln s."""
    b_n = (alpha / 2.0) ** 0.5
    return b_n, b_n / q_n


def solve(beta_eff, om=OM, orad=OR, z_start=Z_BBN):
    """Potential-free Klein-Gordon phi'' + (3 + dlnH/dN) phi' = -3 Omega_m(N) beta_eff, phi = phi' = 0 at z_start."""
    ol = 1.0 - om - orad

    def e2(n):
        a = np.exp(n)
        return om / a**3 + orad / a**4 + ol

    def rhs(n, y):
        a = np.exp(n)
        dlnh = 0.5 * (-3.0 * om / a**3 - 4.0 * orad / a**4) / e2(n)
        return [y[1], -(3.0 + dlnh) * y[1] - 3.0 * (om / a**3 / e2(n)) * beta_eff]

    n0 = -np.log1p(z_start)
    return solve_ivp(rhs, [n0, 0.0], [0.0, 0.0], rtol=1e-10, atol=1e-16, dense_output=True).sol, n0


def drift(beta_eff, beta_s, h0=H0):
    """Delta ln s since BBN, over the last 1.8 Gyr, and d ln s/dt today (per yr)."""
    sol, n0 = solve(beta_eff)
    h0_per_yr = h0 / 3.0857e19 * 3.156e7
    return (beta_s * (sol(0.0)[0] - sol(n0)[0]), beta_s * (sol(0.0)[0] - sol(-np.log1p(Z_OKLO))[0]),
            beta_s * sol(0.0)[1] * h0_per_yr)


def cases():
    b_n, b_s = couplings()
    oc = OM - OB
    return {"baryons_only": drift(b_n * OB / OM, b_s), "dm_full_plus_baryons": drift((oc * b_s + OB * b_n) / OM, b_s)}


if __name__ == "__main__":
    b_n, b_s = couplings()
    print("alpha", ALPHA_T051, "beta_N", b_n, "beta_s", b_s)
    for k, v in cases().items():
        print(k, ["%.2e" % x for x in v])
