"""Wave HK2 (topic 0.26): correction to HK1. Which energy is shared out at 1/2 k T per Planck-area slot?

HK1 (uet_half_kt.py) found that the ADM mass of a D-dimensional black hole gives (D-2)/(4(D-3)) k T per slot of
area L_P^(D-2), so 1/2 only in D = 4, and read this as "geometry, not equipartition". The field map read afterwards
(Padmanabhan 0912.3165 and 1003.5665 [full text]; Banerjee, Majhi, Modak & Samanta 1007.5204 [abstract];
Basari, Krishna & Mathew 2209.00304 [full text]) uses the Komar energy, not the ADM mass: for static horizons the
bulk Komar energy equals 1/2 n T with n = A / L_P^(D-2), and Komar = 2 T S in any dimension.

[AI derivation; checked in core/05_tests/physics/test_half_kt_komar.py]
- Komar energy with the same (4D) normalisation, K = Omega r^(D-2) f'(r) / (8 pi G) for f = 1 - mu / r^(D-3), is
  K = 2 (D-3) / (D-2) M, so K / (T S) = 2 for every D (with the Smarr relation M = (D-2)/(D-3) T S).
- Hence K / (N T) = 1/2 per slot of area L_P^(D-2) (N = 4 S) in every D. HK1's D-dependence comes from using the ADM
  mass; with the Komar energy the 1/2 is the same in every dimension, as classical equipartition would give.
- So HK1's reading "the 1/2 is a 4D accident of geometry, not equipartition" is withdrawn. What stands: the energy
  that is shared out is the Komar (active gravitational) energy, the relation K = 2 T S is the Noether-charge identity
  "Komar energy = twice the heat content T S", and the slot count A / L_P^(D-2) = 4 S follows from it. Whether this is
  "equipartition" of real microscopic degrees of freedom is Padmanabhan's interpretation, not something the
  calculation decides. HK1's exclusions (horizon-frequency oscillators, phase-space states) are unaffected.

What this does NOT fix: why the cosmic count uses this slot number. Not UET-distinct.
"""

from __future__ import annotations

import importlib

import sympy as sp

hk = importlib.import_module("core.03_lanes.observation.uet_half_kt")
D, G, M, OMEGA = hk.D, hk.G, hk.M, hk.OMEGA
R = sp.symbols("r", positive=True)


def mu_param():
    """f = 1 - mu / r^(D-3) with mu = 16 pi G M / ((D-2) Omega)."""
    return 16 * sp.pi * G * M / ((D - 2) * OMEGA)


def komar_energy():
    """K = Omega r^(D-2) f'(r) / (8 pi G), independent of r (normalised so that K = M in D = 4)."""
    f = 1 - mu_param() / R ** (D - 3)
    return sp.simplify(OMEGA * R ** (D - 2) * sp.diff(f, R) / (8 * sp.pi * G))


def komar_over_ts():
    return sp.simplify(komar_energy() / (hk.temperature() * hk.entropy()))


def eta_komar(d: float) -> float:
    """Energy per slot of area L_P^(D-2) in k T when the shared energy is the Komar energy."""
    return float(sp.simplify(komar_over_ts().subs(D, d))) / 4.0


def report() -> dict:
    return {"K_over_M": str(sp.simplify(komar_energy() / M)), "K_over_TS": str(komar_over_ts()),
            "eta_komar_4": eta_komar(4), "eta_komar_5": eta_komar(5), "eta_komar_10": eta_komar(10),
            "eta_adm_5": hk.eta_d(5)}


if __name__ == "__main__":  # pragma: no cover
    print(report())
