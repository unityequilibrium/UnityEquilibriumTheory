"""Wave HK1 (topic 0.26): why does each slot on the seed hold 1/2 k T?

Question (author, chat 2026-12-09: "ทำไมช่องละ ½kT", then "คำนวณเลย"): HE1 found that gravity fixes only the energy
per Planck area of a horizon, mu eta = 1/2, and that mu = 1 (the 4 pi seed, L2 after T048) means eta = 1/2: one
classical quadratic degree of freedom per Planck area. Is that 1/2 thermal equipartition, or something else?

Established models used:
- Schwarzschild-Tangherlini black hole in D dimensions (Tangherlini 1963; Myers & Perry 1986 [recall]):
  r_h^(D-3) = 16 pi G M / ((D-2) Omega_(D-2)), T = (D-3) / (4 pi r_h), S = Omega_(D-2) r_h^(D-2) / (4 G).
- Smarr relation M = (D-2)/(D-3) T S (Smarr 1973 for D = 4; Myers & Perry for D dimensions [recall]).
- Padmanabhan's mode count (1302.3226 [recall], used in SC1): modes of a Hubble sphere crossing the Hubble radius,
  one state per (2 pi)^3 of phase space, dN = (2 / 3 pi) d ln r.
- Planck spectrum of one quantum oscillator: mean thermal energy hbar w / (exp(hbar w / k T) - 1).

[AI derivation; checked in core/05_tests/physics/test_half_kt.py]
1. Geometry, not heat sharing: with one slot per Planck area (N = A / G = 4 S), the energy per slot of a D-dimensional
   black hole is eta_D = M / (N T) = (D-2) / (4 (D-3)). It is 1/2 only in D = 4 (3/8 in D = 5, -> 1/4 as D grows).
   Classical equipartition would give 1/2 in every D. So the 1/2 is the 4-dimensional Smarr factor 2 in M = 2 T S,
   read per Planck area; in 4D the slot looks like one quadratic degree of freedom, but the number comes from gravity.
2. The slots are not quantum modes of the horizon: one oscillator at the horizon frequency w = H (hbar w / k T = 2 pi)
   holds 0.0117 k T, which would need mu = 42.5, far outside SR1's window (0.33-1.28).
3. The slots are not phase-space states either: Padmanabhan's count of crossing modes gives 2/(3 pi) states per
   e-fold of the Hubble radius; the states inside a Planck-size sphere up to k = 1/L_P are 2/(9 pi) = 0.071 per
   polarisation, i.e. mu = 1/(18 pi^2) = 0.0056 (0.011 for two), far below the window.
4. What survives is the count that matches the 4D Smarr energy with 1/2 k T per Planck area. So "why 1/2 k T" becomes
   "why does the seed count the horizon's Smarr degrees of freedom (A / L_P^2), not its entropy (A / 4) or its
   phase-space states". That identification is Padmanabhan's, and the data (SR1, RH1, T048) select it.

What this does NOT fix: why the cosmic count is set by the horizon's degrees of freedom at all. Not UET-distinct.
"""

from __future__ import annotations

import math

import sympy as sp

D, G, M = sp.symbols("D G M", positive=True)
OMEGA = sp.symbols("Omega", positive=True)


def horizon_radius():
    return (16 * sp.pi * G * M / ((D - 2) * OMEGA)) ** (1 / (D - 3))


def temperature():
    return (D - 3) / (4 * sp.pi * horizon_radius())


def entropy():
    return OMEGA * horizon_radius() ** (D - 2) / (4 * G)


def smarr_ratio():
    """M / (T S)."""
    return sp.simplify(M / (temperature() * entropy()))


def eta_d(d: float) -> float:
    """Energy per slot in k T for one slot per Planck area (N = 4 S)."""
    return (d - 2.0) / (4.0 * (d - 3.0))


def oscillator_energy(x: float) -> float:
    """Mean thermal energy of one quantum oscillator in k T, x = hbar w / k T."""
    return x / math.expm1(x)


def crossing_modes(r1: float, r2: float, n: int = 20000) -> float:
    """Phase-space count of modes with k = 1/r crossing a Hubble sphere of radius r, r1 -> r2 (one polarisation):
    dN = (4 pi r^3 / 3) 4 pi k^2 |dk| / (2 pi)^3, integrated numerically in ln r (Simpson)."""
    a, b = math.log(r1), math.log(r2)
    h = (b - a) / n
    f = lambda u: (4 * math.pi * math.exp(3 * u) / 3) * 4 * math.pi * math.exp(-2 * u) / (2 * math.pi) ** 3 \
        * math.exp(-u)
    s = f(a) + f(b) + sum((4 if i % 2 else 2) * f(a + i * h) for i in range(1, n))
    return s * h / 3


def planck_sphere_states(polarisations: int = 1) -> float:
    """States inside a sphere of radius L_P with k <= 1/L_P: (4 pi / 3)^2 / (2 pi)^3 per polarisation."""
    return polarisations * (4 * math.pi / 3) ** 2 / (2 * math.pi) ** 3


def mu_from_eta(eta: float) -> float:
    return 0.5 / eta


def report() -> dict:
    x = 2 * math.pi
    return {"smarr": str(smarr_ratio()), "eta_4": eta_d(4), "eta_5": eta_d(5), "eta_10": eta_d(10),
            "oscillator_eta_at_H": oscillator_energy(x), "mu_oscillator": mu_from_eta(oscillator_energy(x)),
            "planck_sphere_states": planck_sphere_states(), "mu_phase_space_1": planck_sphere_states() / (4 * math.pi),
            "mu_phase_space_2": planck_sphere_states(2) / (4 * math.pi)}


if __name__ == "__main__":  # pragma: no cover
    print(report())
