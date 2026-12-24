"""Wave SW7: L-H hysteresis with the zonal flow (SW4 three-store model).

(a) Identity at 20 random draws: the existence boundary P_up_V zeroes V* of SW4's fixed point (V* > 0 just
    below, < 0 just above).
(b) Concavity inequality at 20 draws: whenever the band exists above the exit, SW6's subcritical condition
    holds (the flow makes the condition stricter, never looser).
(c) Known limit with order: as E* -> 0 the band width tends to E* (u - inv_k/|G'(P_plus)|), error O(E*^2).
(d) Second route with the full nonlinear ODE: with a stable turbulent state in the band (Hurwitz margin > 0)
    the end state depends on the start (hysteresis); in SW4's own example (margin < 0, dithering) both starts
    end quiet.
"""

from __future__ import annotations

import importlib

import numpy as np
import pytest

pytestmark = pytest.mark.physics

m = importlib.import_module("docs.core.03_lanes.persistence.uet_zonal_hysteresis")
sw4 = importlib.import_module("docs.core.03_lanes.persistence.uet_exit_term")
sw6 = importlib.import_module("docs.core.03_lanes.persistence.uet_lh_hysteresis")
SEEDS = range(20)


def draw(seed):
    rng = np.random.default_rng(3000 + seed)
    return dict(tau=rng.uniform(2.0, 10.0), c=rng.uniform(0.01, 0.2), g=1.0, Pc=1.0, h=rng.uniform(0.08, 0.16),
                inv_k=rng.uniform(0.02, 0.3), a=1.0, b=1.0, gamma=rng.uniform(0.2, 0.6), K=rng.uniform(1.5, 10.0))


def bargs(p):
    return (p["tau"], p["c"], p["g"], p["Pc"], p["h"], p["inv_k"], p["b"], p["gamma"], p["K"])


def full(p, P0):
    return (P0, p["tau"], p["c"], p["g"], p["Pc"], p["h"], p["inv_k"], p["a"], p["b"], p["gamma"], p["K"])


@pytest.mark.parametrize("seed", SEEDS)
def test_boundary_zeroes_flow(seed):
    p = draw(seed)
    Pp, Pu, E = m.band(*bargs(p))
    if Pu is None:
        pytest.skip("G never reaches inv_k E*")
    for P0, sign in ((Pu * (1 - 1e-6), 1.0), (Pu * (1 + 1e-6), -1.0)):
        _, _, V = sw4.fixed_point(*full(p, P0))
        assert np.sign(V) == sign
        assert m.exists(P0, *bargs(p)) == (sign > 0)
    _, _, V0 = sw4.fixed_point(*full(p, Pu))
    assert abs(V0) < 1e-9


def test_concavity_condition_is_stricter():
    hits = 0
    for seed in range(200):
        p = draw(seed)
        Pp, Pu, E = m.band(*bargs(p))
        if Pu is not None and Pu > Pp:
            hits += 1
            assert sw6.subcritical(p["tau"], p["c"], p["g"], p["Pc"], p["h"], p["inv_k"])
    assert hits >= 20


@pytest.mark.parametrize("seed", SEEDS)
def test_small_cap_limit(seed):
    p = draw(seed)
    errs = []
    for E in (0.02, 0.01, 0.005):
        # choose gamma so that the capped level is E (b = 1): T = E/(1 + E/K)
        q = dict(p, gamma=E / (1 + E / p["K"]))
        Pp, Pu, Ec = m.band(*bargs(q))
        assert abs(Ec - E) < 1e-12
        exact = Pu - Pp
        errs.append(abs(exact - m.small_cap_width(p["tau"], p["c"], p["g"], p["Pc"], p["h"], p["inv_k"], E)))
    assert 3.5 < errs[0] / errs[1] < 4.5 and 3.5 < errs[1] / errs[2] < 4.5


STABLE = dict(tau=10.0, c=0.1, g=1.0, Pc=1.0, h=0.12, inv_k=0.2, a=1.0, b=1.0, gamma=0.5, K=10.0)
SW4_EXAMPLE = dict(tau=10.0, c=0.02, g=1.0, Pc=1.0, h=0.12, inv_k=0.05, a=1.0, b=1.0, gamma=0.5, K=1.0)


def test_ode_hysteresis_with_steady_turbulence():
    p = STABLE
    Pp, Pu, _ = m.band(*bargs(p))
    assert Pu > Pp
    P0 = 0.5 * (Pp + Pu)
    q = full(p, P0)
    assert sw4.hurwitz_margin(q) > 0.0
    Ps, Es, Vs = sw4.fixed_point(*q)
    assert sw4.classify(q, (Ps, 1.02 * Es, 1.02 * Vs)) == "L"
    assert sw4.classify(q, (P0, 1e-6, 1e-3)) == "H"


def test_dithering_erases_hysteresis_in_sw4_example():
    p = SW4_EXAMPLE
    Pp, Pu, _ = m.band(*bargs(p))
    assert Pu > Pp
    P0 = 0.5 * (Pp + Pu)
    q = full(p, P0)
    assert sw4.hurwitz_margin(q) < 0.0
    Ps, Es, Vs = sw4.fixed_point(*q)
    assert sw4.classify(q, (Ps, 1.05 * Es, 1.05 * Vs)) == "H"
    assert sw4.classify(q, (P0, 1e-6, 1e-3)) == "H"
