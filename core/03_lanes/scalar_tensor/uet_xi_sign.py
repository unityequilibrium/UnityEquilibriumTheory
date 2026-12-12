"""Sandbox (no claim): which sign of xi_c makes psi tachyonic in matter, and how much does psi grow while e+e- pairs annihilate?

Note: core/NOTE_WHAT_DARK_MATTER_CAN_BE_2026-12-12.md, addendum 3. Theory Card UET_PARENT v1: F = 1 + kappa xi_c psi^2,
signature (-,+,+,+), L contains +F(R - 2 Lambda)/(2 kappa) - (grad psi)^2/2 - m^2 psi^2/2; ordinary matter couples minimally to the
Jordan metric (as in C_UET_DEF_MAPPING).

[AI derivation] Two routes to the psi mass squared in a background of matter (rho, p) and Lambda, at psi = 0:
  Jordan frame: the psi equation is box psi - m^2 psi + xi_c (R - 2 Lambda) psi = 0 with R = kappa (rho - 3p) + 4 Lambda (GR
    background, F = 1 at psi = 0), so m_eff^2 = m^2 - xi_c [kappa (rho - 3p) + 2 Lambda].
  Einstein frame: g_E = F g, matter sees A(psi) = F^(-1/2), V_E = m^2 psi^2/(2 F^2) + Lambda/(kappa F), and matter adds
    (rho - 3p) A(psi) to the potential, so m_eff^2 = d^2/dpsi^2 [V_E + (rho - 3p) A] at psi = 0 (field normalisation is 1 + O(psi^2)).
  The two agree (physics test). xi_c > 0: Einstein-frame masses fall as psi^2 grows (A < 1), matter lowers m_eff^2, DEF beta0 =
  -2 xi_c < 0: the scalarization branch, and the "alpha < 0" tachyonic branch of quadratic dark-matter couplings
  (Sibiryakov, Sorensen, Yu, arXiv:2006.04820, Lambda = M_P sqrt(2/xi_c)). xi_c < 0 is the symmetron sign of C_SY1.

While H >> m the frozen psi obeys, with N = ln a and Sigma = (rho - 3p)_matter / rho_total,
    psi_NN + (3 - 1.5 (1 + w)) psi_N - 3 xi_c Sigma psi = 0.
In the radiation era Sigma is non-zero only at mass thresholds. The only one computed here is e+e- annihilation (AI choice: the
muon and QCD thresholds are not computed). Ideal Fermi-Dirac e+e-, photons, three neutrino species decoupled at T_start with
T_nu a = const, entropy of photons and e+e- conserved. Nearest known: tachyonic growth of a non-minimally coupled spectator and
threshold kicks in chameleon cosmology (Erickcek, Barnaby, Burrage, Huang, arXiv:1304.0009 [recall]). Not UET-distinct.
The action does not fix xi_c, m or the initial psi.
"""
import numpy as np
import sympy as sp
from scipy.integrate import quad, solve_ivp
from scipy.interpolate import CubicSpline

M_E = 0.51099895  # MeV, electron mass [recall]
G_NU = 3 * 2 * 7.0 / 8.0  # three neutrino species, nu and nubar


def mass2_jordan(m2, xi_c, rho, p, lam, kappa=1.0):
    """m_eff^2 = m^2 - xi_c (R - 2 Lambda), R = kappa (rho - 3p) + 4 Lambda."""
    return m2 - xi_c * (kappa * (rho - 3.0 * p) + 2.0 * lam)


_psi, _m2, _xi, _rho, _p, _lam, _k = sp.symbols("psi m2 xi rho p lam kappa", real=True)
_F = 1 + _k * _xi * _psi**2
_V_E = _m2 * _psi**2 / (2 * _F**2) + _lam / (_k * _F) + (_rho - 3 * _p) * _F ** sp.Rational(-1, 2)
_MASS2_E = sp.lambdify((_m2, _xi, _rho, _p, _lam, _k), sp.diff(_V_E, _psi, 2).subs(_psi, 0), "math")


def mass2_einstein(m2, xi_c, rho, p, lam, kappa=1.0):
    """Second derivative at psi = 0 of the Einstein-frame potential plus the matter term (rho - 3p) F^(-1/2)."""
    return _MASS2_E(m2, xi_c, rho, p, lam, kappa)


def beta0_def(xi_c, kappa=1.0, h=1e-4):
    """DEF beta0 = d^2 ln A / d phi^2 at 0 with A = F^(-1/2) and phi = psi sqrt(kappa/2) (finite difference)."""
    def ln_a(phi):
        psi = phi / np.sqrt(kappa / 2.0)
        return -0.5 * np.log1p(kappa * xi_c * psi**2)
    return (ln_a(h) - 2.0 * ln_a(0.0) + ln_a(-h)) / h**2


def electron_thermo(y):
    """rho/T^4, p/T^4 for e+e- (g = 4) at y = m_e/T, ideal Fermi-Dirac, zero chemical potential."""
    def occ(e):
        return 1.0 / (np.exp(e) + 1.0) if e < 700 else 0.0
    rho = quad(lambda u: u**2 * np.sqrt(u * u + y * y) * occ(np.sqrt(u * u + y * y)), 0, np.inf, epsabs=1e-14, limit=200)[0]
    p = quad(lambda u: u**4 / (3.0 * np.sqrt(u * u + y * y)) * occ(np.sqrt(u * u + y * y)), 0, np.inf, epsabs=1e-14, limit=200)[0]
    return 2.0 / np.pi**2 * rho, 2.0 / np.pi**2 * p


def plasma(t_start=10.0, t_end=0.005, n=600):
    """Grid in falling T (MeV): N = ln a, Sigma, w. Photon+e+e- entropy conserved; neutrinos redshift from T_nu = T_start."""
    temps = np.geomspace(t_start, t_end, n)
    rows = []
    for t in temps:
        re, pe = electron_thermo(M_E / t)
        rows.append((re, pe))
    re, pe = np.array(rows).T
    rg = np.pi**2 / 15.0
    s = (rg + rg / 3.0 + re + pe) * temps**3  # photon + e+e- entropy density / T^0 (units MeV^3)
    a = (s[0] / s) ** (1.0 / 3.0)  # a = 1 at T_start
    t_nu = t_start / a
    rnu = G_NU * np.pi**2 / 30.0 * t_nu**4
    rho_tot = (rg + re) * temps**4 + rnu
    p_tot = (rg / 3.0 + pe) * temps**4 + rnu / 3.0
    sigma = (re - 3.0 * pe) * temps**4 / rho_tot
    return np.log(a), sigma, p_tot / rho_tot, temps


def growth(xi_c, n_grid, sigma, w):
    """psi(N_end)/psi(N_start) for frozen psi (m << H), psi_N = 0 at the start; sigma, w sampled on n_grid."""
    s_fn, w_fn = CubicSpline(n_grid, sigma), CubicSpline(n_grid, w)

    def rhs(n, y):
        return [y[1], -(3.0 - 1.5 * (1.0 + w_fn(n))) * y[1] + 3.0 * xi_c * s_fn(n) * y[0]]

    sol = solve_ivp(rhs, [n_grid[0], n_grid[-1]], [1.0, 0.0], rtol=1e-11, atol=1e-14, method="DOP853")
    return sol.y[0, -1]


def summary():
    n_grid, sigma, w, temps = plasma()
    i = int(np.argmax(sigma))
    out = {"sigma_max": sigma[i], "T_at_sigma_max_MeV": temps[i]}
    for xi in (-12.0, 1.0, 2.2, 12.0, 100.0):
        out["G(xi_c=%g)" % xi] = growth(xi, n_grid, sigma, w)
    return out


if __name__ == "__main__":
    for k, v in summary().items():
        print(k, "%.4g" % v)
