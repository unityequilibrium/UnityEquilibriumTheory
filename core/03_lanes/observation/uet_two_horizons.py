"""Wave TH1 (topic 0.26): which horizon is the edge of behaviour, the Hubble radius (now) or the event horizon (ever)?

Question (author, chat 2026-12-09): behaviour (energy flowing through, author 2026-12-02) takes up space, and the
horizon is the edge of the system's behaviour. The author's capacity horizon is "what can be seen" (future event
horizon, author 2026-12-02); the 4 pi seed (T048, L2) counts at the Hubble radius. The author said the two are not
the same and asked for research. Here "edge of behaviour" is read (AI) as: the boundary where the energy that flows
through it equals the heat the horizon records, -dE = T dS, and where the bulk's active energy matches the surface
slots (holographic equipartition, Padmanabhan 1206.4916).

Field map (read for this wave): Cai & Kim 2005 / Cai & Cao gr-qc/0611071 [abstract]: Friedmann equations = first
law at the apparent horizon; Cai, Cao & Hu 0809.1554 [abstract]: the apparent horizon radiates at T = 1/(2 pi r_A);
Wang, Gong & Abdalla gr-qc/0511051 [abstract]: at the event horizon first and second laws fail and "no parameter
redefinition can rescue" them; Bhattacharya & Debnath 1012.5531, Zhang et al. 0709.2745 [abstract]: same.

[AI derivation; core/05_tests/physics/test_two_horizons.py] Flat FRW, G = c = 1, T = 1/(2 pi R), S = pi R^2,
energy crossing a sphere of radius R in dt: -dE = 4 pi R^3 (rho + p) H dt.
- Apparent horizon R_A = 1/H: T dS / (-dE) = 1 exactly, for any content (Friedmann + continuity).
- Event horizon R_E = a int_a^inf da'/(a'^2 H): dR_E/dt = H R_E - 1, so
  T dS / (-dE) = (H R_E - 1) / ((3/2) R_E^3 H H0^2 (Om a^-3 + 4/3 Or a^-4)), not 1 while matter is present.
- Equipartition ratio N_bulk / N_sur = -(R H0)^2 Y / 2, Y = Om a^-3 + 2 Or a^-4 - 2 OL (signed: positive when
  accelerating); 1 only in de Sitter, at the apparent horizon.
- Late times: with eps = Om a^-3 / OL, R_E = (1 - eps/8)/sqrt(OL), so H R_E - 1 = 3 eps/8 while the flux term is
  3 eps/2: the event-horizon ratio tends to 1/4, not 1, although R_E / R_A -> 1. The event horizon records at most a
  quarter of the heat that crosses it, for ever; the apparent horizon records all of it at every epoch.
- Planck 2018 today: R_A = 14.5 Gly, R_E = 16.7 Gly; event ratio 0.21 today (0.0012 at a = 0.01);
  equipartition N_bulk/N_sur = 0.53 at R_A, 0.70 at R_E.
Planck 2018 inputs (AI choice, [recall]): H0 = 67.4, Om = 0.315, Or = 9.1e-5, OL = 1 - Om - Or.

What this does NOT fix: why the author's capacity (a global, future-dependent edge) and the local energy balance
(the apparent horizon) should be the same edge. Not UET-distinct.
"""

from __future__ import annotations

import math

from scipy.integrate import quad

OM, OR = 0.315, 9.1e-5
OL = 1.0 - OM - OR
GLY_PER_HUBBLE = 299792.458 / 67.4 * 3.26156e-3  # c/H0 in Gly


def e_of_a(a: float, om: float = OM, orad: float = OR, ol: float | None = None) -> float:
    ol = 1.0 - om - orad if ol is None else ol
    return math.sqrt(orad * a ** -4 + om * a ** -3 + ol)


def r_apparent(a: float, **k) -> float:
    return 1.0 / e_of_a(a, **k)


def r_event(a: float, **k) -> float:
    """In units c/H0: a int_a^inf da' / (a'^2 E(a')), split at 1e3 for accuracy."""
    f = lambda x: 1.0 / (x * x * e_of_a(x, **k))
    i1, _ = quad(f, a, max(a, 1e3) * 1.0, limit=400, epsabs=0, epsrel=1e-12) if a < 1e3 else (0.0, 0.0)
    i2, _ = quad(f, max(a, 1e3), math.inf, limit=400, epsabs=0, epsrel=1e-12)
    return a * (i1 + i2)


def first_law_ratio(a: float, r: float, drdt: float, om: float = OM, orad: float = OR, ol: float | None = None) -> float:
    """T dS / (-dE) for a sphere of radius r (units c/H0) changing at drdt (units c)."""
    h = e_of_a(a, om=om, orad=orad, ol=ol)
    flux = 1.5 * r ** 3 * h * (om * a ** -3 + 4.0 / 3.0 * orad * a ** -4)
    return drdt / flux


def first_law_apparent(a: float, **k) -> float:
    om, orad = k.get("om", OM), k.get("orad", OR)
    h = e_of_a(a, **k)
    hdot = -1.5 * (om * a ** -3 + 4.0 / 3.0 * orad * a ** -4)       # in H0^2, w.r.t. H0 t
    return first_law_ratio(a, 1.0 / h, -hdot / h ** 2, **k)


def first_law_event(a: float, **k) -> float:
    r = r_event(a, **k)
    return first_law_ratio(a, r, e_of_a(a, **k) * r - 1.0, **k)


def equipartition(a: float, r: float, om: float = OM, orad: float = OR, ol: float | None = None) -> float:
    ol = 1.0 - om - orad if ol is None else ol
    y = om * a ** -3 + 2 * orad * a ** -4 - 2 * ol
    return -(r ** 2) * y / 2.0


def report() -> dict:
    a0 = 1.0
    return {"R_A_today_Gly": r_apparent(a0) * GLY_PER_HUBBLE, "R_E_today_Gly": r_event(a0) * GLY_PER_HUBBLE,
            "first_law_apparent_today": first_law_apparent(a0), "first_law_event_today": first_law_event(a0),
            "equip_apparent_today": equipartition(a0, r_apparent(a0)),
            "equip_event_today": equipartition(a0, r_event(a0)),
            "first_law_event_a": {a: first_law_event(a) for a in (0.01, 0.1, 0.5, 2.0, 10.0)},
            "RE_over_RA_a": {a: r_event(a) / r_apparent(a) for a in (0.01, 0.1, 0.5, 1.0, 2.0, 10.0)}}


if __name__ == "__main__":  # pragma: no cover
    print(report())
