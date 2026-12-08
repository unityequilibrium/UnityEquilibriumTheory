"""Wave EH1 (topic 0.2): where does a rising jet bubble release its energy, compared with where the gas cools?

Question (author 2026-12-07: "Heating channel", then "คำนวณเลย"; the question is an AI choice from
topics/0.2_Black_Hole_Physics/Doc/LITERATURE_MAP_BH_JETS_2026-12-07.md). Wave JL1 gave how long the hole's spin store
can pay the jet. The jet fills bubbles of relativistic gas; this wave follows one channel, the bubble's enthalpy given
back as it rises (buoyant or "effervescent" heating), and asks how much lands inside the cooling core.

Field: effervescent heating, Begelman 2001 and Ruszkowski & Begelman 2002 [recall, not reread]; cavity enthalpy 4pV
(Birzan et al. 2004, astro-ph/0402348 [abstract]); PdV work and mixing dominate in jet simulations (Bourne, Sijacki,
Puchwein 2019, 1901.11030 [abstract]); cosmic-ray streaming gives a heating rate of the same form, -v_A . grad P_cr
(Ruszkowski, Yang, Reynolds 2017, 1701.07441 [abstract]). The field has this model; the wave reproduces it in the
store / burn words of BH2 and JL1. Mapping (bubble enthalpy = store, released enthalpy = burn into gas heat):
AI_FROM_FIELD. Not UET-distinct.

Set-up (AI choices): isothermal beta-model gas, pressure p = (1 + x^2)^(-3 beta / 2), x = r / r_c; free-free cooling
per shell C ~ n^2 x^2 (temperature fixed); bubbles start at x0 = 0.1 and rise adiabatically, many bubbles averaged
into a steady spherical flux. beta = 2/3 is the textbook round value; 0.5 and 0.8 bracket it.

Results [AI derivation; checked in core/05_tests/physics/test_bubble_heating.py]
1. A bubble rising adiabatically (p V^gamma fixed) keeps enthalpy gamma/(gamma-1) pV ~ p^a, a = (gamma-1)/gamma
   (a = 1/4 for relativistic gas). The steady enthalpy flux is L (p/p0)^a, so the gas inside x receives
   L [1 - (p(x)/p0)^a] and the heating per shell is -a L (p/p0)^a d ln p / dx.
2. beta = 2/3, x0 = 0.1: the bubbles release 16% of their enthalpy inside one core radius, 44% inside 3, 68% inside 10;
   32% leaves beyond 10 r_c.
3. With the jet power set so heating equals cooling inside 10 r_c (the field's global balance), the local heating /
   cooling ratio runs 2.6 at 0.2 r_c, lowest 0.81 at 1.41 r_c and 1.6 at 10 r_c: within a factor ~3 over 50 in
   radius, overheating the centre and the outskirts. beta = 0.5: 6.6 falling to 0.55 at 10 r_c; beta = 0.8: 1.6,
   lowest 0.64 at 0.91 r_c, 4.8 at 10 r_c.
4. Limits: outside the core the ratio goes as x^(6 beta - 3 a beta - 3) (x^0.5 at beta = 2/3); inside it as 1/x.
   So no single beta gives local balance everywhere; the shape of the gas sets where heat is short.

Where it fails: isothermal gas (real cool cores cool inward), free-free cooling only, steady spherical average of
discrete bubbles, no mixing, sound waves, shocks or conduction; the start radius x0 and beta are AI choices; no data.
"""

from __future__ import annotations

from scipy.integrate import quad
from scipy.optimize import minimize_scalar

A_REL = 0.25  # (gamma - 1) / gamma for gamma = 4/3


def pressure(x: float, beta: float) -> float:
    return (1.0 + x * x) ** (-1.5 * beta)


def dlnp_dx(x: float, beta: float) -> float:
    return -3.0 * beta * x / (1.0 + x * x)


def bubble_enthalpy(p: float, p0: float, gamma: float) -> float:
    """Enthalpy of a bubble at pressure p from p V^gamma fixed (V = 1 at p0), in units of its value at p0."""
    v = (p0 / p) ** (1.0 / gamma)
    return (p * v) / p0


def released_inside(x: float, x0: float, beta: float, a: float = A_REL) -> float:
    """Result 1: fraction of the bubble enthalpy given to the gas between x0 and x."""
    return 1.0 - (pressure(x, beta) / pressure(x0, beta)) ** a


def heating_shell(x: float, x0: float, beta: float, a: float = A_REL) -> float:
    """Heat per unit x per unit jet power."""
    return -a * (pressure(x, beta) / pressure(x0, beta)) ** a * dlnp_dx(x, beta)


def cooling_shell(x: float, beta: float) -> float:
    """Free-free cooling per unit x, isothermal: n^2 x^2 with n ~ p."""
    return pressure(x, beta) ** 2 * x * x


def balance_ratio(x: float, x0: float, x_out: float, beta: float, a: float = A_REL) -> float:
    """Local heating / cooling with the jet power set so the two are equal between x0 and x_out."""
    total_c = quad(cooling_shell, x0, x_out, args=(beta,), epsabs=0, epsrel=1e-12, limit=200)[0]
    norm = released_inside(x_out, x0, beta, a) / total_c
    return heating_shell(x, x0, beta, a) / (cooling_shell(x, beta) * norm)


def outer_slope(beta: float, a: float = A_REL) -> float:
    """Result 4: d ln(ratio) / d ln x outside the core."""
    return 6.0 * beta - 3.0 * a * beta - 3.0


def ratio_minimum(x0: float, x_out: float, beta: float, a: float = A_REL) -> tuple[float, float]:
    """(x, ratio) where heating falls furthest below cooling between x0 and x_out."""
    r = minimize_scalar(lambda x: balance_ratio(x, x0, x_out, beta, a), bounds=(2 * x0, x_out), method="bounded",
                        options={"xatol": 1e-8})
    return float(r.x), float(r.fun)


if __name__ == "__main__":
    for beta in (0.5, 2.0 / 3.0, 0.8):
        print(beta, [round(released_inside(x, 0.1, beta), 4) for x in (1, 3, 10)],
              [round(balance_ratio(x, 0.1, 10.0, beta), 3) for x in (0.2, 1, 10)], ratio_minimum(0.1, 10.0, beta))
