"""Wave SC2 (layer 3, supply S): where does a level's supply come from? The chain and its top.

Question (author, 2026-12-11, in chat, accepting the frame Claude proposed: "ได้ ทำต่อแบบนี้"): layer 3 needs a supply S
that wave L3-2 (uet_layer3_supply.py) showed the action does not fix inside one region. The frame: S is a chain. The supply
of an inner level is the share of the outer level's burn that reaches it and can still do work; the top of the chain is
the free energy the expanding universe left frozen in matter; the share each level takes depends on position and history,
not on a law. This wave writes the chain and computes its top.

Field (all parts known).
- Chain: trophic and energy-cascade bookkeeping, each step passes a fraction and loses the rest as heat (Lindeman 1942;
  endoreversible engines, Curzon and Ahlborn 1975, already used in D13/D14). Each step's work share is at most Carnot.
- Top: big-bang nucleosynthesis. The n <-> p weak rates fall as T^5 while the expansion rate falls as T^2, so the neutron
  share freezes out near 0.7-0.8 MeV, then decays until deuterium survives, and nearly every surviving neutron ends in
  helium-4; the protons left over are the hydrogen that stars burn later (Kolb and Turner, The Early Universe, ch. 4;
  Bernstein, Brown and Feinberg 1989, Rev. Mod. Phys. 61, 25, for the rate fit used here [recall]). Wave MB1
  (uet_motion_store.py) showed the freeze-out mechanism with a toy rate law and said it did not compute the hydrogen left;
  this wave does, with the weak-rate fit.
- Layer 1 link: with psi at rest the parent action is GR, so H^2 = (8 pi G / 3) rho_rad; a displaced psi changes the
  gravity matter feels, G_eff = G / F(psi), i.e. H -> h H with h = F^(-1/2). The rates come from the matter sector
  (route B, weak interaction as given).

Results [AI derivation; checked in core/05_tests/physics/test_supply_chain.py]
1. Chain. With outer burn P_0 and at each step k a captured share f_k and a work share eta_k <= 1 - T_c,k / T_h,k,
       S_k = f_k eta_k S_{k-1},  S_n = P_0 prod_k f_k eta_k,
   and the energy books close exactly: P_0 = S_n + sum_k [(1 - f_k) S_{k-1} + f_k (1 - eta_k) S_{k-1}] (passed on,
   not captured, captured but lost as heat). S_n > 0 needs every step open (f_k > 0) and hot side above cold (eta_k > 0).
2. Top. Weak freeze-out with neutron decay, stopped where deuterium survives (Saha, ratio of deuterium to free
   nucleons = 1), gives a helium mass share Y and a hydrogen share 1 - Y. The free energy left for stars per unit
   rest mass is at least (1 - Y) * q_HHe, q_HHe = 1 - m(4He) / (4 m(1H)) (burning to helium only; going on to iron adds
   a little more, not computed).
3. Dependence on the expansion: faster expansion (h > 1) freezes the neutrons out hotter, leaves more neutrons, more
   helium and less hydrogen fuel. The top of the chain is fixed by H against the weak rates; both come from the action
   (GR limit of layer 1, route B weak sector), so the top is a number the action gives once eta_B (baryons per photon) is
   given.

Size: printed by report(); approximations below make Y good to a few hundredths, not to the 1e-3 of full BBN codes.

What this does NOT fix: the shares f_k (where the Earth sits from the Sun, how much leaf covers the ground) and the
baryon-to-photon ratio eta_B, which comes from the early universe and is taken from Planck [recall]. Those are the
"position and history" part the author accepted.

Approximations [AI choices]: g_star = 10.75 and T_nu = T throughout (electron-positron heating of photons after
annihilation ignored), weak rates from the Bernstein-Brown-Feinberg high-temperature fit plus free neutron decay,
sudden deuterium formation at the Saha point, all surviving neutrons into helium-4. Nearest known theory: standard BBN
plus trophic energy bookkeeping. Not UET-distinct.
"""

from __future__ import annotations

from math import exp, log, pi, sqrt

import numpy as np
from scipy.optimize import brentq

# Constants (MeV, s) [recall; standard tables]
Q_NP = 1.29333          # neutron-proton mass difference, MeV
TAU_N = 879.4           # neutron lifetime, s
M_PL = 1.22089e22       # Planck mass, MeV
HBAR = 6.582119569e-22  # MeV s
M_N = 939.0             # nucleon mass, MeV
B_D = 2.22457           # deuteron binding energy, MeV
ZETA3 = 1.2020569
ETA_B = 6.1e-10         # baryons per photon (Planck) [recall]
G_STAR = 10.75
M_H1 = 1.00782503       # atomic mass of 1H, u [recall]
M_HE4 = 4.00260325      # atomic mass of 4He, u [recall]


# ---------- 1. the chain ----------

def chain(P0: float, f: list[float], eta: list[float]) -> dict:
    """Supply at each level and the heat lost at each step."""
    S = [P0]
    lost_uncaptured, lost_heat = [], []
    for fk, ek in zip(f, eta):
        prev = S[-1]
        lost_uncaptured.append((1.0 - fk) * prev)
        lost_heat.append(fk * (1.0 - ek) * prev)
        S.append(fk * ek * prev)
    return {"S": S, "uncaptured": lost_uncaptured, "heat": lost_heat}


def chain_closed_form(P0: float, f: list[float], eta: list[float]) -> float:
    return P0 * float(np.prod(np.asarray(f) * np.asarray(eta)))


def carnot(T_h: float, T_c: float) -> float:
    return 1.0 - T_c / T_h


# ---------- 2. the top: weak freeze-out ----------

def hubble(T: float, h: float = 1.0) -> float:
    """Radiation-era expansion rate in 1/s; h scales it (h = F(psi)^(-1/2) in the parent action)."""
    H_mev = h * sqrt(8.0 * pi ** 3 * G_STAR / 90.0) * T * T / M_PL
    return H_mev / HBAR


def rate_np(T: float, scale: float = 1.0, decay: bool = True) -> float:
    """n -> p rate in 1/s: Bernstein-Brown-Feinberg fit (255/tau)(12 + 6x + x^2)/x^5, plus free decay."""
    x = Q_NP / T
    r = scale * 255.0 / TAU_N * (12.0 + 6.0 * x + x * x) / x ** 5
    return r + (1.0 / TAU_N if decay else 0.0)


def rate_pn(T: float, scale: float = 1.0) -> float:
    """p -> n rate in 1/s, detailed balance on the scattering part."""
    x = Q_NP / T
    return scale * 255.0 / TAU_N * (12.0 + 6.0 * x + x * x) / x ** 5 * exp(-x)


def x_eq(T: float) -> float:
    return 1.0 / (1.0 + exp(Q_NP / T))


def t_nuc(eta_b: float = ETA_B) -> float:
    """Temperature where deuterium survives: (24 zeta3 / sqrt(pi)) eta (T/m_N)^1.5 exp(B_D/T) = 1 (Saha)."""
    g = lambda T: log(24.0 * ZETA3 / sqrt(pi) * eta_b) + 1.5 * log(T / M_N) + B_D / T
    return brentq(g, 0.01, 1.0)


def _coeffs(lnT: float, h: float, scale: float, decay: bool) -> tuple[float, float]:
    """dx/dlnT = a x + b (dt = -dlnT / H), linear in x."""
    T = exp(lnT)
    H = hubble(T, h)
    lnp, lpn = rate_np(T, scale, decay), rate_pn(T, scale)
    return (lnp + lpn) / H, -lpn / H


def neutron_share(T_end: float, h: float = 1.0, scale: float = 1.0, decay: bool = True,
                  T_start: float = 10.0, steps: int = 20000) -> float:
    """n/(n+p) at T_end from equilibrium at T_start: trapezoid rule in ln T (implicit, A-stable, second order).

    The weak rates exceed H by about 10^3 at 10 MeV, so explicit steps are unstable; the equation is linear in x,
    so the implicit step is solved in closed form."""
    a0, b0 = log(T_start), log(T_end)
    dl = (b0 - a0) / steps
    x = x_eq(T_start)
    l = a0
    A, B = _coeffs(l, h, scale, decay)
    for _ in range(steps):
        A1, B1 = _coeffs(l + dl, h, scale, decay)
        x = (x * (1.0 + 0.5 * dl * A) + 0.5 * dl * (B + B1)) / (1.0 - 0.5 * dl * A1)
        A, B = A1, B1
        l += dl
    return x


def helium_share(h: float = 1.0, eta_b: float = ETA_B, steps: int = 20000) -> float:
    """Y = 2 x_n at the deuterium point."""
    return 2.0 * neutron_share(t_nuc(eta_b), h=h, steps=steps)


def q_h_to_he() -> float:
    """Share of rest mass freed by burning hydrogen to helium-4."""
    return 1.0 - M_HE4 / (4.0 * M_H1)


def top_store(h: float = 1.0, eta_b: float = ETA_B) -> float:
    """Free energy left for stars per unit baryon rest mass (lower bound: burning to helium only)."""
    return (1.0 - helium_share(h, eta_b)) * q_h_to_he()


def freeze_temperature(h: float = 1.0) -> float:
    """Sudden estimate: total weak rate equals H."""
    return brentq(lambda T: rate_np(T, decay=False) + rate_pn(T) - hubble(T, h), 0.2, 5.0)


def report() -> dict:
    Tn = t_nuc()
    Y = helium_share()
    Yp, Ym = helium_share(h=1.01), helium_share(h=0.99)
    return {
        "T_freeze_sudden_MeV": freeze_temperature(),
        "T_nuc_MeV": Tn,
        "Y_helium": Y,
        "X_hydrogen": 1.0 - Y,
        "q_H_to_He": q_h_to_he(),
        "top_store_per_rest_mass": top_store(),
        "dY_dlnh": (Yp - Ym) / (log(1.01) - log(0.99)),
        "dlnTop_dlnh": (log(top_store(1.01)) - log(top_store(0.99))) / (log(1.01) - log(0.99)),
    }


if __name__ == "__main__":
    for k, v in report().items():
        print(f"{k}: {v:.6g}")
