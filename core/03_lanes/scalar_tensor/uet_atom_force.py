"""Wave MS3 (core, matter sector): the force between atoms in route B, and the viscosity it gives.

Question: in route B (Theory Card 1b) atoms are QED bound states of fermions. Their mutual force has a hard repulsive core
(Pauli: electron clouds cannot overlap) and a weak long-range pull (London dispersion, -C6/r^6 from QED fluctuating dipoles).
Does such a force give the right size of a gas's viscosity at room temperature, where the contact field chi failed (H3, MS2)?

Field answer: yes; the field computes helium viscosity from ab initio potentials to about 0.1% (Cencek et al. 2012
[recall]). This wave therefore shows that route B reproduces the field's route, using the simplest published effective form,
Lennard-Jones for helium with eps/k = 10.22 K, sigma = 2.556 Angstrom (de Boer and Michels 1938 [recall]; AI choice of form).
Its r^-12 wall stands for Pauli repulsion and its -4 eps sigma^6/r^6 tail for the QED dispersion force; the tail is compared
with the ab initio C6 = 1.46 atomic units [recall].

[AI derivation; core/05_tests/physics/test_atom_force.py]
1. Classical deflection chi(b, E) = pi - 2 b int_{r0}^inf dr / (r^2 sqrt(1 - b^2/r^2 - V/E)).
2. Viscosity cross-section Q2(E) = 2 pi int (1 - cos^2 chi) b db (same convention as H3), then H3's Chapman-Enskog code.
3. Checks: steep wall -> hard spheres; inverse-power repulsion V ~ r^-n gives eta ~ T^(1/2 + 2/n) (Chapman and Cowling:
   force ~ r^-(n+1)).
4. Helium at 300 K: about 1.9e-5 Pa s against a measured value near 2.0e-5 [recall, not confronted], versus 8.6e-4 from the
   contact term (H3): the finite core removes the factor of about 40. Quantum corrections (about 13 partial waves) are left out.

Not UET-distinct: the potential is the field's. Gain: the matter sector of the parent action now reaches ordinary gas
transport through one chain (fermions + QED -> atom force -> kinetic theory) instead of borrowing chi's contact term.
"""

from __future__ import annotations

import math

import numpy as np
from scipy.integrate import quad
from scipy.optimize import brentq

K_B = 1.380649e-23
M_HE4 = 6.6464731e-27
EPS_HE = 10.22 * K_B  # J [recall]
SIGMA_HE = 2.556e-10  # m [recall]
C6_HE_AU = 1.46  # atomic units [recall]
HARTREE = 4.3597447222071e-18
BOHR = 5.29177210903e-11


def lennard_jones(eps, sigma):
    return lambda r: 4.0 * eps * ((sigma / r) ** 12 - (sigma / r) ** 6)


def inverse_power(C, n):
    def V(r):
        x = math.log(C) - n * math.log(r)
        return math.exp(min(x, 690.0))
    return V


def turning_point(V, b, E, rmax):
    f = lambda r: 1.0 - (b / r) ** 2 - V(r) / E
    lo = rmax
    while f(lo) <= 0:
        lo *= 2.0
    hi = lo
    lo = lo / 2.0
    while f(lo) > 0 and lo > 1e-6 * rmax:
        lo /= 2.0
    # largest root: scan down from hi
    rs = np.geomspace(lo, hi, 400)
    fs = np.array([f(r) for r in rs])
    idx = np.where((fs[:-1] <= 0) & (fs[1:] > 0))[0]
    i = idx[-1]
    return brentq(f, rs[i], rs[i + 1], xtol=1e-14 * rs[i], rtol=1e-14)


def deflection(V, b, E, rscale):
    """chi(b, E); substitution r = r0 / (1 - t^2) removes the turning-point singularity."""
    r0 = turning_point(V, b, E, rscale)
    def g(t):
        u = 1.0 - t * t  # u = r0 / r
        if u <= 0.0:
            return 0.0
        r = r0 / u
        val = 1.0 - (b * u / r0) ** 2 - V(r) / E
        return 2.0 * t / math.sqrt(val) if val > 0 else 0.0
    I = quad(g, 0.0, 1.0, limit=400, epsabs=1e-13, epsrel=1e-11)[0]
    return math.pi - 2.0 * b / r0 * I


def q2(V, E, rscale, bmax_factor=8.0, n=400):
    """Q2(E) = 2 pi int (1 - cos^2 chi) b db, Gauss-Legendre in b on [0, bmax]."""
    bmax = bmax_factor * rscale
    x, w = np.polynomial.legendre.leggauss(n)
    bs = 0.5 * bmax * (x + 1.0)
    vals = np.array([(1.0 - math.cos(deflection(V, b, E, rscale)) ** 2) * b for b in bs])
    return 2.0 * math.pi * 0.5 * bmax * float(np.sum(w * vals))


def q2_table(V, rscale, Emin, Emax, npts=48, **kw):
    Es = np.geomspace(Emin, Emax, npts)
    Qs = np.array([q2(V, E, rscale, **kw) for E in Es])
    lE, lQ = np.log(Es), np.log(Qs)
    return lambda E: float(np.exp(np.interp(math.log(E), lE, lQ)))


def viscosity(V, m, T, rscale, kB=K_B, **kw):
    """Chapman-Enskog first approximation (same formula as H3), Q2 tabulated over the thermal energy range."""
    mu = m / 2.0
    kT = kB * T
    Q = q2_table(V, rscale, 1e-3 * kT, 60.0 * kT, **kw)
    vscale = math.sqrt(2.0 * kT / mu)
    integ = quad(lambda g: math.exp(-g * g) * g**7 * Q(0.5 * mu * (g * vscale) ** 2) if g > 0 else 0.0,
                 0.0, 8.0, epsrel=1e-10, limit=200)[0]
    omega22 = math.sqrt(kT / (2.0 * math.pi * mu)) * integ
    return 5.0 / 8.0 * kT / omega22


def lj_c6_atomic_units(eps=EPS_HE, sigma=SIGMA_HE):
    return 4.0 * eps * sigma**6 / (HARTREE * BOHR**6)


def helium_report() -> dict:
    V = lennard_jones(EPS_HE, SIGMA_HE)
    return {"eta_300K": viscosity(V, M_HE4, 300.0, SIGMA_HE), "eta_77K": viscosity(V, M_HE4, 77.0, SIGMA_HE),
            "lj_c6_au": lj_c6_atomic_units(), "c6_ab_initio_au": C6_HE_AU}


if __name__ == "__main__":  # pragma: no cover
    print(helium_report())
