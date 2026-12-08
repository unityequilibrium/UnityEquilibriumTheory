"""Wave GF1 (topic group C: 0.4-0.8, 0.16, 0.17, 0.20, 0.21): does the trunk need gauge fields and fermions in the UET action?

Question (SYNTHESIS_AUDIT 7.5, group C: "no route, the action has no gauge field or fermion"). That holds for Card v1. The trunk of
wave TB1 does not use the card. Does the horizon ledger hold for electromagnetic and fermionic matter, and what can it then say about
the questions of group C?

Field (it has answered the detector part; abstracts read): a detector on an accelerated path reaches the Gibbs state for any
coupling, and only the rate depends on the field (Arrechea et al. 2021, arXiv 2101.11933; Feng, Zhang and Zhou 2021, 2112.05945, conformal
fields of any dimension); for the Dirac scalar density the response is Planckian (Louko and Toussaint 2016, 1608.01002); KMS is sufficient, not
necessary (Carballo-Rubio et al. 2019, 1804.00685). Entropy and Newton's constant of scalars, fermions and gauge fields renormalise
together (Larsen and Wilczek 1995, hep-th/9506066), with contact terms for the fields that mediate forces (Solodukhin 2015, 1502.03758). Gain if it only
matches: the group C statement in the audit is corrected, and the real block is named.

Units hbar = c = k = 1. Operator of scaling dimension D in the vacuum, seen at proper acceleration a:
    W(s) = C (a / 2)^(2 D) / (i sinh(a (s - i0) / 2))^(2 D).   Scalar D = 1, electric field D = 2, Dirac density D = 3, Dirac field D = 3/2.

Results [AI derivation; checked in core/05_tests/physics/test_ledger_any_matter.py]
1. G(w) = C a^(2D-1) exp(-pi w / a) |Gamma(D + i w / a)|^2 / Gamma(2 D), so G(w) / G(-w) = exp(-2 pi w / a) for every D: the
   bath of layer 2 exists for every kind of matter, at the same temperature a / 2 pi.
2. The friction is not the same: g = G(-w) - G(w) is proportional to w (D = 1, ohmic, independent of a), w (w^2 + a^2) (D = 2), w (w^2 + a^2)(w^2 + 4 a^2)
   (D = 3) and (w^2 + a^2/4) tanh(pi w / a) (D = 3/2). The ohmic bath that layer 2 assumed is special to the scalar.
3. P = T sigma >= 0 for a two-level system with any D, and Delta A / 4G = Q / T: heat through the horizon counts through T_kk alone
   (Maxwell: T_kk = |F_kA|^2 >= 0). So sigma = d/dt(S_sys + A / 4G) does not depend on what the matter is.
4. What it can say about group C: the cost, in entropy of space, of heat from any of these fields. What it cannot say: any mass, coupling,
   gap, mixing angle or transition temperature. These are properties of the matter, and the ledger is blind to them exactly because
   it holds for all matter. So adding gauge fields and fermions would not by itself answer group C; a principle that fixes
   parameters is missing (the same gap as Lambda and g_c, STRESS_12).

Where it fails: conformal (massless) fields and weak coupling in 1-3; gauge contact terms in the area entropy are left to
the references; D = 3/2 stands for a coupling linear in the field, which has no classical detector. Not UET-distinct.
"""

from __future__ import annotations

from math import gamma, pi

import numpy as np
from scipy.integrate import quad
from scipy.special import loggamma


def wightman(s, a: float, dim: float, norm: float = 1.0):
    """On the contour s = u - i pi / a the function is real: norm (a/2)^(2 dim) / cosh(a u / 2)^(2 dim)."""
    return norm * (a / 2) ** (2 * dim) / np.cosh(a * np.asarray(s) / 2) ** (2 * dim)


def response_numeric(w: float, a: float, dim: float) -> float:
    f = lambda u: np.cos(w * u) * wightman(u, a, dim)  # noqa: E731
    return 2 * np.exp(-pi * w / a) * quad(f, 0, 80 / (a * dim), epsabs=1e-15, epsrel=1e-11, limit=800)[0]


def response(w: float, a: float, dim: float) -> float:
    g2 = np.exp(2 * loggamma(dim + 1j * w / a).real)
    return float(a ** (2 * dim - 1) * np.exp(-pi * w / a) * g2 / gamma(2 * dim))


def friction(w: float, a: float, dim: float) -> float:
    return response(-w, a, dim) - response(w, a, dim)


def friction_closed(w: float, a: float, dim: float) -> float:
    if dim == 1:
        return 2 * pi * w
    if dim == 2:
        return 2 * pi * w * (w**2 + a**2) / 6
    if dim == 3:
        return 2 * pi * w * (w**2 + a**2) * (w**2 + 4 * a**2) / 120
    if dim == 1.5:
        return pi * (w**2 + a**2 / 4) * np.tanh(pi * w / a)
    raise ValueError(dim)


# a two-level system with gap w
def burn(p: float, w: float, a: float, dim: float) -> tuple[float, float]:
    """(T sigma, -dF_rel/dt) for excited-state probability p; up-rate G(w), down-rate G(-w)."""
    up, down, t = response(w, a, dim), response(-w, a, dim), a / (2 * pi)
    net = down * p - up * (1 - p)
    sigma = net * np.log(down * p / (up * (1 - p)))
    dp = -net
    dF = dp * (w - t * np.log((1 - p) / p))
    return float(t * sigma), float(-dF)


def maxwell_flux(f_tensor, k, metric_inv) -> float:
    """T_kk = F_ka F_kb g^ab for a null k (the trace part drops out)."""
    fk = np.asarray(k) @ np.asarray(f_tensor)
    return float(fk @ metric_inv @ fk)
