"""Wave MS1 (core, matter sector): ordinary matter as Dirac fermions whose mass carries psi (author route B, 2026-12-10).

Question: if the matter of the parent action is Standard Model fermions with QED (route B, core/MATTER_SECTOR_PLAN_2026-12-10.md)
instead of the boson chi, do the results already built on chi survive, and where do atoms get their size?

Physics (plain): the scalar term (1/2) g_c psi |chi|^2 lowers chi's mass, m_eff^2 = m^2 - g_c psi. For a fermion the same
statement is m_eff = m - y psi, i.e. L contains - psibar (m - y psi) psi. Matching at first order gives y = g_c / (2 m).
A size for the atom is then not put in by hand: it is the Bohr radius of QED, 1/(alpha m_e).

[AI derivation; core/05_tests/physics/test_fermion_matter.py]
1. Source per particle. A free scalar quantum of energy E contributes |chi|^2 = 1/E, so it sources psi with g_c/(2E);
   a free fermion contributes psibar psi = m/E, so it sources y m/E = g_c/(2E). Identical at every momentum, hence the
   fifth-force and portal results that only use 'how much matter' (T005, T016, T019, C_PORTAL_FIFTH_FORCE) carry over with
   y = g_c/(2m). Thermal gases agree when the statistics do not matter (Boltzmann limit): source per particle
   (g_c/2) <1/E> = (g_c/2m) K1(m/T)/K2(m/T).
2. Fluid force (H1 analogue). For an ideal Fermi gas dP/dm = -<psibar psi>, so a psi gradient pushes the fluid with
   f = -<psibar psi> grad m_eff = y <psibar psi> grad psi (same form as H1's (1/2) g_c <|chi|^2> grad psi).
3. Size. Dirac + QED in the non-relativistic limit gives the hydrogen problem; its ground state has E = -alpha^2 m/2 and
   <r> = 3/(2 alpha m) (solved here numerically, second-order convergence). A psi shift changes every size by
   delta a / a = -delta m / m; with every Standard Model mass scaled by the same factor (C_MASS_RATIOS_PORTAL_ONLY) all
   atoms change together, so locally only comparisons with gravity can see it.

What the action does NOT fix: which fermions couple and with what y (equal for all masses is the C_MASS_RATIOS choice);
the inner structure of nucleons (QCD) and the atom-atom forces beyond this (MS3). T015 stays FAILED and is not rescued.
Nearest known theory: Yukawa/dilaton couplings to matter (Damour and Polyakov 1994); QED of atoms. Not UET-distinct.
"""

from __future__ import annotations

import math

import numpy as np
from scipy.integrate import quad
from scipy.linalg import eigh_tridiagonal
from scipy.special import kv


def yukawa_from_gc(g_c, m):
    return g_c / (2.0 * m)


def source_scalar(g_c, E):
    """psi source of one free scalar quantum of energy E: (1/2) g_c |chi|^2 with |chi|^2 = 1/E."""
    return 0.5 * g_c / E


def source_fermion(y, m, E):
    """psi source of one free fermion of energy E: y psibar psi with psibar psi = m/E."""
    return y * m / E


def _occ(x, stat):
    if x > 700.0:
        return 0.0
    if stat == "fermi":
        return 1.0 / (math.exp(x) + 1.0)
    if stat == "bose":
        return 1.0 / math.expm1(x)
    return math.exp(-x)


def _int(fn, T, m):
    kmax = math.sqrt((m + 60.0 * T) ** 2 - m * m)
    return quad(fn, 0.0, kmax, limit=400, epsabs=0.0, epsrel=1e-11)[0] / (2.0 * math.pi**2)


def number_density(T, m, mu=0.0, stat="fermi", g=2):
    """Particles plus antiparticles."""
    return g * _int(lambda k: k * k * (_occ((math.hypot(k, m) - mu) / T, stat) + _occ((math.hypot(k, m) + mu) / T, stat)), T, m)


def scalar_density(T, m, mu=0.0, stat="fermi", g=2):
    """<psibar psi> = g int (m/E) (n+ + n-)."""
    def f(k):
        E = math.hypot(k, m)
        return k * k * m / E * (_occ((E - mu) / T, stat) + _occ((E + mu) / T, stat))
    return g * _int(f, T, m)


def pressure_fermi(T, m, mu=0.0, g=2):
    def f(k):
        E = math.hypot(k, m)
        a, b = (E - mu) / T, (E + mu) / T
        return k * k * (math.log1p(math.exp(-a)) if a < 700 else 0.0) + k * k * (math.log1p(math.exp(-b)) if b < 700 else 0.0)
    return g * T * _int(f, T, m)


def chi2_boltzmann(T, m):
    """Boltzmann-limit <|chi|^2> of the scalar (particles plus antiparticles): int (1/E)(n+ + n-)."""
    return _int(lambda k: k * k * 2.0 * math.exp(-math.hypot(k, m) / T) / math.hypot(k, m), T, m)


def mean_inverse_energy_boltzmann(T, m):
    """<1/E> of a Boltzmann gas = K1(m/T)/(m K2(m/T))."""
    x = m / T
    return kv(1, x) / (m * kv(2, x))


def force_fermion(T, m, y, grad_psi, mu=0.0, g=2):
    return y * scalar_density(T, m, mu, "fermi", g) * np.asarray(grad_psi, dtype=float)


def hydrogen(m, alpha, N, rmax_bohr=40.0):
    """Ground state of -u''/(2m) - alpha u/r = E u on a uniform grid (u(0) = u(R) = 0); returns (E, <r>)."""
    a0 = 1.0 / (alpha * m)
    R = rmax_bohr * a0
    h = R / (N + 1)
    r = h * np.arange(1, N + 1)
    diag = 1.0 / (m * h * h) - alpha / r
    off = np.full(N - 1, -0.5 / (m * h * h))
    w, v = eigh_tridiagonal(diag, off, select="i", select_range=(0, 0))
    u = v[:, 0]
    return float(w[0]), float(np.sum(r * u * u) / np.sum(u * u))


def report() -> dict:
    gc_t016 = 1.16e-15  # eV, T016 bound with the nucleon lane
    return {"y_nucleon_at_T016": yukawa_from_gc(gc_t016, 938.9e6),
            "bohr_check": hydrogen(1.0, 0.1, 4000)}


if __name__ == "__main__":  # pragma: no cover
    print(report())
