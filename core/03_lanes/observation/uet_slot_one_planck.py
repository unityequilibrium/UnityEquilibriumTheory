"""Wave HE1 (topics 0.26 and 0.12): why one slot per Planck area (mu = 1, the 4 pi of the seed)?

Question (author, chat 2026-12-09: "Why 4π", plan LAMBDA_LINE_PLAN_2026-12-09.md, "คำนวณเลยทั้งหมด"): wave SR1
bounded the slots per Planck area mu on the one-Planck-sphere seed to 0.326-1.038. Is mu = 1 forced by a principle?

Established model used: Padmanabhan's holographic equipartition (1206.3539, 1206.4916 [recall]): the Hubble sphere
surface has N_sur = A / L_P^2 degrees of freedom, each with energy (1/2) k T at T = H / 2 pi; the bulk Komar energy
|rho + 3p| V equals the surface energy at de Sitter equilibrium, and dV/dt = L_P^2 (N_sur - N_bulk) with
N_bulk = 2 |E_Komar| / (k T) gives the Friedmann dynamics. De Sitter Smarr relation E = 2 T S (Padmanabhan [recall]).

[AI derivation; checked in core/05_tests/physics/test_slot_one_planck.py]
Let each Planck area carry mu slots, each with energy eta k T (eta = 1/2 is one classical quadratic degree of
freedom), and let the law be dV/dt = kappa_V G (N_sur - N_bulk) with N_bulk = |E_Komar| / (eta k T).
1. De Sitter equilibrium (surface energy = bulk energy) gives H^2 = 4 pi G rho / (3 mu eta): Friedmann needs
   mu eta = 1/2.
2. The rate law gives dH/dt = -kappa_V mu H^2 - kappa_V (2 pi G / 3 eta)(rho + 3p): Raychaudhuri needs
   kappa_V mu = 1 and kappa_V = 2 eta, again mu eta = 1/2.
3. So gravity (the value of G) fixes only the energy per Planck area: mu eta = 1/2, i.e. half of k T per Planck area,
   which is the Smarr relation E = 2 T S with S = A / 4 L_P^2. The count mu alone is not fixed by gravity.
4. mu = 1 is exactly the statement "one classical quadratic degree of freedom per Planck area" (eta = 1/2). With it,
   the Planck seed sphere (H = 1 / L_P) has N_sur = 4 pi, the I_c of SC1.
5. SR1's window mu = 0.326-1.038 becomes eta = 0.48-1.53 k T per slot.

What this does NOT fix: why each slot holds one classical quadratic degree of freedom; whether CosMIn's count of
modes crossing the Hubble radius counts the same degrees of freedom as N_sur (Padmanabhan's identification, kept).
Not UET-distinct: Padmanabhan's holographic equipartition, read for its normalisation.
"""

from __future__ import annotations

import importlib
import math

import sympy as sp

sr1 = importlib.import_module("core.03_lanes.observation.uet_seed_rule_bounds")

G, H, rho, p, mu, eta, kv = sp.symbols("G H rho p mu eta kappa_V", positive=True)
T_HOR = H / (2 * sp.pi)
AREA = 4 * sp.pi / H ** 2
VOL = 4 * sp.pi / (3 * H ** 3)


def n_sur(mu_=mu):
    return mu_ * AREA / G


def surface_energy(mu_=mu, eta_=eta):
    return n_sur(mu_) * eta_ * T_HOR


def friedmann_h2():
    """H^2 from de Sitter equilibrium: surface energy = |rho + 3p| V with p = -rho."""
    sol = sp.solve(sp.Eq(surface_energy(), 2 * rho * VOL), H)
    return sp.simplify(sol[0] ** 2)


def raychaudhuri_hdot():
    """dH/dt from dV/dt = kappa_V G (N_sur - N_bulk), N_bulk = -(rho + 3p) V / (eta T) (positive for rho + 3p < 0)."""
    hdot = sp.symbols("Hdot")
    dvdt = sp.diff(VOL, H) * hdot
    n_bulk = -(rho + 3 * p) * VOL / (eta * T_HOR)
    return sp.solve(sp.Eq(dvdt, kv * G * (n_sur() - n_bulk)), hdot)[0]


def smarr_ratio():
    """E_sur / (2 T S) with S = A / (4 G)."""
    s = AREA / (4 * G)
    return sp.simplify(surface_energy() / (2 * T_HOR * s))


def mu_of_eta(eta_: float) -> float:
    return 0.5 / eta_


def eta_window(stiff: bool = False) -> tuple[float, float]:
    lo, hi = sr1.mu_range(stiff=stiff)
    return mu_of_eta(hi), mu_of_eta(lo)


def report() -> dict:
    return {"H2": str(friedmann_h2()), "Hdot": str(raychaudhuri_hdot()), "smarr": str(smarr_ratio()),
            "eta_window": eta_window(), "seed_count_mu1": float(n_sur(1).subs({H: 1, G: 1}))}


if __name__ == "__main__":  # pragma: no cover
    print(report())
