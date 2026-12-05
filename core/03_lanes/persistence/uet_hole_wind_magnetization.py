"""Wave WM1 (topic 0.2): how magnetized is a black hole's wind when it hits the galaxy's gas, and what does that do?

Question (author 2026-12-05, "คำนวณเลย" after the wind magnetic-field map): WC2 (`C_HOLE_WIND_COUPLING`) found that
turbulence burns the shocked wind's heat only if beta_i < 1.2. The map
`topics/0.2_Black_Hole_Physics/Doc/LITERATURE_MAP_WIND_MAGNETIC_FIELD_2026-12-04.md` turned that into a condition on
the wind magnetization sigma_w = B^2 / (4 pi rho v^2) (rough: sigma_w ~ 0.08). This wave derives sigma_w far from the
hole for a magnetically launched radial wind and replaces the rough estimate by the full MHD shock jump.

Field:
- Michel 1969 / Weber & Davis 1967 radial magnetized wind [recall], with the theorem quoted in Beskin 2011
  (arXiv 1103.3375, passages read): "In the nonrelativistic limit, the smooth crossing of the fast magnetosonic
  surface is possible only if the particle energy flux on this surface is at least one-third of the total energy
  losses."
- Perpendicular MHD shock jump conditions (textbook; cold upstream, gamma = 5/3).
- Kawazura et al. 2019 eq. (2) through WC2.
Mapping (AI): "burned / kept" as in WC1/WC2. The radial (split-monopole) geometry is an AI choice; collimated winds
convert more of their field to motion and would have smaller sigma_w.

Derivation [AI derivation; checked in core/05_tests/physics/test_hole_wind_magnetization.py]
1. Far zone of a cold radial wind: flux freezing gives B_phi r v = const and mass conservation rho v r^2 = const, so
   sigma_w ~ v^-3 and the Poynting energy per unit mass is sigma_w v^2 = v_M^3 / v. Energy per unit mass is
       E(v) = v^2/2 + v_M^3 / v,
   with no explicit r: a coasting wind keeps both v and sigma_w. The flow that passes the fast point smoothly sits at
   the minimum of E (Michel): v = v_M, kinetic share exactly 1/3 (Beskin's bound, met with equality), and since the
   Poynting-to-kinetic flux ratio is 2 sigma_w, sigma_w = 1.
2. sigma_w = 1 means v = v_A, the cold fast speed: the wind arrives exactly fast-magnetosonic and cannot shock.
3. Cold-upstream perpendicular shock: with X = rho2/rho1 and p = P2 / (rho1 v1^2),
       p = (1 - 1/X) + (sigma/2)(1 - X^2),
       1/2 + sigma = 1/(2 X^2) + (5/2) p / X + sigma X,
   solved for X in (1, 4). Post-shock beta = 2 p / (sigma X^2); the shock-heated share of the incoming energy flux
   is (5/2)(p/X) / (1/2 + sigma). For sigma -> 0: X = 4, beta = 3/(32 sigma) (the map's rough form).
4. Numbers (report()):
       sigma_w = 0.01: X = 3.83, beta = 9.1, shock heats 86% of the incoming energy flux; turbulence burns 8%
       sigma_w = 0.065: beta = 1.2 (WC2's half-burn point; the rough sigma -> 0 form gave 0.078)
       sigma_w = 0.1:  X = 2.87, beta = 0.70, shock heats 42%
       sigma_w = 0.5:  X = 1.52, beta = 0.025, shock heats 2.3%; turbulence would burn 99.6% of what it dissipates
       sigma_w = 1 (Michel radial wind): no shock, no heat; the energy stays in the field.
   Reading (AI inference): a weakly magnetized wind (radiation- or line-driven) is heated at the shock and keeps that
   heat unless coupling is fast (WC1/WC2). A magnetically launched radial wind is hardly heated at all: its energy
   stays in the field, and it is burned only if that field is dissipated after the shock (reconnection or
   turbulence), in which case the low beta sends nearly all of it to electrons. Whether the field dissipates is not
   derived here.

Where it fails: radial geometry only; acceleration beyond the fast point by collimation, and field dissipation in the
wind (reconnection), lower sigma_w and are not modelled. A radiation- or line-driven wind has sigma_w set by the seed
field it carries, which nothing here fixes. The reverse shock is taken as perpendicular. Not UET-distinct; no data.
"""

from __future__ import annotations

import importlib
from dataclasses import dataclass

from scipy.optimize import brentq, minimize_scalar

cp = importlib.import_module("core.03_lanes.persistence.uet_hole_wind_coupling")

GAMMA = 5.0 / 3.0
H = GAMMA / (GAMMA - 1.0)  # 5/2


def michel_energy(v: float, v_m: float = 1.0) -> float:
    """Energy per unit mass of a cold radial magnetized wind far out: kinetic + Poynting."""
    return 0.5 * v**2 + v_m**3 / v


def sigma_far_zone(v: float, v_m: float = 1.0) -> float:
    """sigma_w = (Poynting per mass) / v^2 from flux freezing and mass conservation."""
    return (v_m**3 / v) / v**2


def michel_point(v_m: float = 1.0):
    """Minimum of E(v): the smooth (fast-point) solution. Returns v, kinetic share, sigma_w."""
    res = minimize_scalar(lambda v: michel_energy(v, v_m), bounds=(1e-3 * v_m, 1e3 * v_m), method="bounded",
                          options={"xatol": 1e-12 * v_m})
    v = res.x
    e = michel_energy(v, v_m)
    return v, 0.5 * v**2 / e, sigma_far_zone(v, v_m)


def sigma_from_kinetic_share(q: float) -> float:
    """Poynting / kinetic = (1 - q)/q = 2 sigma_w."""
    return (1.0 - q) / (2.0 * q)


def _p(x: float, sigma: float) -> float:
    return (1.0 - 1.0 / x) + 0.5 * sigma * (1.0 - x**2)


def _energy_residual(x: float, sigma: float) -> float:
    return 1.0 / (2.0 * x**2) + H * _p(x, sigma) / x + sigma * x - 0.5 - sigma


def compression(sigma: float) -> float:
    """Shock compression X in (1, 4) for a cold upstream with magnetization sigma < 1 (perpendicular field)."""
    if not 0.0 < sigma < 1.0:
        raise ValueError("a cold wind with sigma >= 1 is not super-fast: no shock")
    lo = 1.0 + 1e-9
    # the trivial root X = 1 is factored out by searching above it, where the residual changes sign once
    xs = [lo + i * (4.0 - lo) / 4000 for i in range(4001)]
    f = [_energy_residual(x, sigma) for x in xs]
    for i in range(len(xs) - 1, 0, -1):
        if f[i] * f[i - 1] < 0:
            return brentq(_energy_residual, xs[i - 1], xs[i], args=(sigma,), xtol=1e-15)
    raise RuntimeError("no shock root")


def post_shock(sigma: float):
    """Returns X, p, beta, heated share of the incoming energy flux."""
    x = compression(sigma)
    p = _p(x, sigma)
    return x, p, 2.0 * p / (sigma * x**2), H * (p / x) / (0.5 + sigma)


def sigma_for_beta(beta: float) -> float:
    return brentq(lambda s: post_shock(s)[2] - beta, 1e-6, 0.999, xtol=1e-15)


def burned_share_turbulence(sigma: float) -> float:
    return cp.burned_share(post_shock(sigma)[2])


@dataclass
class Numbers:
    michel_kinetic_share: float
    michel_sigma: float
    sigma_for_beta_half: float
    rough_sigma_for_beta_half: float
    beta_at_sigma_0p01: float
    beta_at_sigma_0p1: float
    beta_at_sigma_0p5: float
    heated_share_sigma_0p01: float
    heated_share_sigma_0p1: float
    heated_share_sigma_0p5: float
    heated_share_sigma_0p9: float
    turb_burned_sigma_0p01: float
    turb_burned_sigma_0p5: float


def report() -> Numbers:
    _, q, sm = michel_point()
    bh = cp.beta_half()
    return Numbers(q, sm, sigma_for_beta(bh), 3.0 / (32.0 * bh),
                   post_shock(0.01)[2], post_shock(0.1)[2], post_shock(0.5)[2],
                   post_shock(0.01)[3], post_shock(0.1)[3], post_shock(0.5)[3], post_shock(0.9)[3],
                   burned_share_turbulence(0.01), burned_share_turbulence(0.5))


if __name__ == "__main__":
    print(report())
    for s in (1e-3, 0.01, 0.05, 0.1, 0.2, 0.5, 0.8, 0.95, 0.99):
        print(s, post_shock(s))
