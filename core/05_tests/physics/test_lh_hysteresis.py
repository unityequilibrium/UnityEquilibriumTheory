"""Wave SW6: L-H hysteresis from the drain alone (SW4 without the zonal flow).

(a) Derivation checks at 20 random draws: turbulent states zero the right-hand side; closed-form Jacobian equals
    finite differences; det = -(E/tau) H'(E); quadratic coefficients reproduce H(E).
(b) Identity: the discriminant is linear in P0 and vanishes exactly at P_up; P_up >= P_plus always, and a
    turbulent state exists above P_plus iff the subcritical condition u |G'(P_plus)| > inv_k holds (both
    cases present).
(c) Known limit: no drain (c -> 0) gives no turbulent state above P_plus (SW4's quiet exit, no hysteresis).
(d) Second route with the full nonlinear ODE: in the hysteresis band the end state depends on the start
    (turbulent start stays turbulent on the stable root, quiet start stays quiet); above P_up both go quiet.
"""

from __future__ import annotations

import importlib

import numpy as np
import pytest

pytestmark = pytest.mark.physics

m = importlib.import_module("docs.core.03_lanes.persistence.uet_lh_hysteresis")
SEEDS = range(20)


def draw(seed):
    rng = np.random.default_rng(2000 + seed)
    return dict(tau=rng.uniform(1.0, 5.0), c=rng.uniform(0.5, 2.0), g=rng.uniform(1.0, 2.0),
                Pc=rng.uniform(0.5, 1.0), h=rng.uniform(0.02, 0.1), inv_k=rng.uniform(0.05, 3.0))


def args(p):
    return (p["tau"], p["c"], p["g"], p["Pc"], p["h"], p["inv_k"])


def rhs_plain(y, P0, p):
    P, E = y
    return np.array([(P0 - P) / p["tau"] - p["c"] * E, E * (m.growth(P, p["g"], p["Pc"], p["h"]) - p["inv_k"] * E)])


@pytest.mark.parametrize("seed", SEEDS)
def test_states_jacobian_det(seed):
    p = draw(seed)
    Pp = m.exit_root(p["g"], p["Pc"], p["h"])
    P0 = 0.8 * Pp
    roots = m.turbulent_states(P0, *args(p))
    assert len(roots) >= 1
    for E in roots:
        y = np.array([P0 - p["c"] * p["tau"] * E, E])
        assert np.max(np.abs(rhs_plain(y, P0, p))) < 1e-9 * max(1.0, P0)
        J = m.jacobian(y[0], E, p["tau"], p["c"], p["g"], p["h"], p["inv_k"])
        Jf = np.zeros((2, 2))
        for j in range(2):
            e = np.zeros(2); e[j] = 1e-7
            Jf[:, j] = (rhs_plain(y + e, P0, p) - rhs_plain(y - e, P0, p)) / 2e-7
        assert np.allclose(J, Jf, rtol=1e-6, atol=1e-8)
        d = m.det_closed(E, P0, p["tau"], p["c"], p["g"], p["h"], p["inv_k"])
        assert abs(d - np.linalg.det(J)) <= 1e-10 * max(1.0, abs(d))
    A, B, C = m.quad_coeffs(P0, *args(p))
    for E in np.linspace(0.0, 3.0, 7):
        assert abs(A + B * E - C * E * E - m.net_growth(E, P0, *args(p))) < 1e-10


def test_both_cases_present():
    flags = [m.subcritical(*args(draw(s))) for s in SEEDS]
    assert any(flags) and not all(flags)


@pytest.mark.parametrize("seed", SEEDS)
def test_upper_supply_identity_and_condition(seed):
    p = draw(seed)
    Pu = m.upper_supply(*args(p))
    A, B, C = m.quad_coeffs(Pu, *args(p))
    assert abs(B * B + 4 * C * A) < 1e-9 * max(1.0, B * B)
    Pp = m.exit_root(p["g"], p["Pc"], p["h"])
    assert Pu >= Pp - 1e-12 * Pp
    mid = 0.5 * (Pp + Pu)
    assert m.growth(mid, p["g"], p["Pc"], p["h"]) < 0.0
    n = len(m.turbulent_states(mid, *args(p)))
    assert n == (2 if m.subcritical(*args(p)) else 0)
    assert (m.hysteresis_width(*args(p)) > 0.0) == m.subcritical(*args(p))
    assert m.turbulent_states(max(Pu, Pp) * 1.05 + 0.01, *args(p)) == []


@pytest.mark.parametrize("seed", SEEDS)
def test_no_drain_limit(seed):
    p = draw(seed)
    p["c"] = 1e-9
    Pp = m.exit_root(p["g"], p["Pc"], p["h"])
    assert not m.subcritical(*args(p))
    assert m.turbulent_states(Pp * 1.01, *args(p)) == []


@pytest.mark.parametrize("seed", [s for s in SEEDS if m.subcritical(*args(draw(s)))][:5])
def test_ode_hysteresis(seed):
    p = draw(seed)
    Pp = m.exit_root(p["g"], p["Pc"], p["h"])
    Pu = m.upper_supply(*args(p))
    mid = 0.5 * (Pp + Pu)
    Ehi = max(m.turbulent_states(mid, *args(p)))
    P_t, E_t = m.end_state(mid, (mid - p["c"] * p["tau"] * Ehi, 1.2 * Ehi), *args(p))
    P_q, E_q = m.end_state(mid, (mid, 1e-6), *args(p))
    assert abs(E_t - Ehi) < 1e-6 * Ehi
    assert E_q < 1e-8
    above = Pu + 0.05 * (Pu - Pp) + 0.01
    assert m.end_state(above, (above - p["c"] * p["tau"] * Ehi, Ehi), *args(p))[1] < 1e-8
