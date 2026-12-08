"""Physics checks for wave V2-L2 (core/03_lanes/scalar_tensor/uet_card_v2_dilaton_bath.py), Card v2 layer 2."""

from __future__ import annotations

import importlib
import math
import random

import numpy as np
import pytest
from scipy.integrate import quad

v2 = importlib.import_module("core.03_lanes.scalar_tensor.uet_card_v2")
ef = importlib.import_module("core.03_lanes.scalar_tensor.uet_card_v2_einstein")
db = importlib.import_module("core.03_lanes.scalar_tensor.uet_card_v2_dilaton_bath")

pytestmark = pytest.mark.physics


def _card(rng: random.Random) -> v2.CardV2:
    lam = rng.uniform(0.5, 1.5)
    return v2.CardV2(xi_phi=rng.uniform(0.05, 1.0), xi_chi=rng.uniform(0.0, 0.5), lam_chi=lam,
                     alpha=rng.uniform(0.1, 0.4) * lam, beta=0.0)


def _setup(rng: random.Random):
    """A card, a start near the vacuum with a rolling dilaton and a kicked matter field, and a random bath history."""
    card = _card(rng)
    q0 = ef.vacuum(card, rng.uniform(0.5, 2.0))
    qd0 = rng.uniform(0.02, 0.1) * q0 + np.array([0.0, rng.uniform(-0.05, 0.05), rng.uniform(-0.05, 0.05)])
    amps = [rng.uniform(0.005, 0.03) for _ in range(3)]
    freqs = [rng.uniform(0.3, 3.0) for _ in range(3)]
    phases = [rng.uniform(0, 2 * math.pi) for _ in range(3)]
    return card, q0, qd0, (lambda t: db.drive(t, amps, freqs, phases))


@pytest.mark.parametrize("seed", range(20))
def test_analytic_gradients_match_finite_differences(seed: int) -> None:
    rng = random.Random(9600 + seed)
    card = _card(rng)
    q = np.array([rng.uniform(0.3, 2.0), rng.uniform(-1.5, 1.5), rng.uniform(-1.5, 1.5)])
    h = 1e-5
    for c in range(3):
        e = np.zeros(3); e[c] = h  # noqa: E702
        dK = (db.metric(card, q + e) - db.metric(card, q - e)) / (2 * h)
        dU = (db.potential(card, q + e) - db.potential(card, q - e)) / (2 * h)
        assert np.allclose(db.metric_gradient(card, q)[c], dK, rtol=1e-7, atol=1e-9)
        assert abs(db.potential_gradient(card, q)[c] - dU) < 1e-7 * max(1.0, abs(dU))
    assert np.allclose(db.metric(card, q), ef.field_metric(card, q), rtol=1e-14)


@pytest.mark.parametrize("seed", range(20))
def test_shift_charge_survives_any_ratio_bath(seed: int) -> None:
    """Result 1: a bath acting through a degree-0 coupling leaves Q = q^T K qdot unchanged, whatever its history;
    result 2: the dilaton energy along the way is Q0^2 F / (2 J), set by the ratio fields alone."""
    card, q0, qd0, xi = _setup(random.Random(9700 + seed))
    Q0 = db.shift_charge(card, q0, qd0)
    q, qd, trace = db.evolve(card, q0, qd0, 20.0, 0.02, xi, db.ratio_coupling_gradient, record_every=100)
    assert abs(db.shift_charge(card, q, qd) / Q0 - 1.0) < 1e-6
    moved = 0.0
    for _, qt, qdt in trace:
        X = qt[1] ** 2 + qt[2] ** 2
        predicted = Q0 * Q0 * card.F(qt[0], X) / (2.0 * card.J(qt[0], X))
        assert abs(db.dilaton_energy(card, qt, qdt) / predicted - 1.0) < 1e-6
        moved = max(moved, abs(predicted / db.dilaton_energy(card, q0, qd0) - 1.0))
    assert moved > 1e-4          # the bath did move energy in and out of the dilaton


def test_shift_charge_error_is_integrator_error_of_fourth_order() -> None:
    card, q0, qd0, xi = _setup(random.Random(9800))
    Q0 = db.shift_charge(card, q0, qd0)
    errs = []
    for dt in (0.08, 0.04, 0.02):
        q, qd, _ = db.evolve(card, q0, qd0, 20.0, dt, xi, db.ratio_coupling_gradient)
        errs.append(abs(db.shift_charge(card, q, qd) - Q0))
    for e1, e2 in zip(errs, errs[1:]):
        assert 12.0 < e1 / e2 < 20.0


@pytest.mark.parametrize("seed", range(5))
def test_fixed_mass_bath_changes_the_charge_at_the_predicted_rate(seed: int) -> None:
    """Result 3 (negative control and second route): W = ln F gives Q(t) - Q(0) = 2 int xi dt, independently integrated."""
    card, q0, qd0, xi = _setup(random.Random(9900 + seed))
    q, qd, _ = db.evolve(card, q0, qd0, 20.0, 0.01, xi, lambda x: db.fixed_mass_coupling_gradient(card, x))
    dQ = db.shift_charge(card, q, qd) - db.shift_charge(card, q0, qd0)
    expected = 2.0 * quad(xi, 0.0, 20.0, limit=400, epsabs=1e-13, epsrel=1e-13)[0]
    assert abs(expected) > 1e-3
    assert abs(dQ / expected - 1.0) < 1e-7


def test_dilaton_rate_returns_when_the_ratio_returns() -> None:
    """Result 2: drive with a bath, then compare ds/dt at the start and at a later time the ratio X / phi^2 is back at
    its starting value (found by bisection on the recorded path); they agree although the matter mode was kicked."""
    card, q0, qd0, xi = _setup(random.Random(9950))
    r0 = db.ratio_coupling(q0)
    rate0 = db.dilaton_rate(card, q0, qd0)
    _, _, trace = db.evolve(card, q0, qd0, 30.0, 0.005, xi, db.ratio_coupling_gradient, record_every=1)
    gaps = []
    for (t1, qa, qda), (t2, qb, qdb) in zip(trace, trace[1:]):
        if (db.ratio_coupling(qa) - r0) * (db.ratio_coupling(qb) - r0) < 0 and t1 > 5.0:
            w = (r0 - db.ratio_coupling(qa)) / (db.ratio_coupling(qb) - db.ratio_coupling(qa))
            rate = (1 - w) * db.dilaton_rate(card, qa, qda) + w * db.dilaton_rate(card, qb, qdb)
            gaps.append(abs(rate / rate0 - 1.0))
    assert len(gaps) >= 3
    assert max(gaps) < 1e-4       # linear interpolation over one 0.005 step


def test_parametric_resonance_rate_and_its_convergence() -> None:
    """Result 4: at Omega = 2 k the mode grows at mu = eps k / 2; the error falls as eps^2 on three grids; k cancels."""
    for k in (1.0, 2.0):
        errs = [abs(db.resonance_growth_rate(k, eps, 40.0 / (eps * k), 0.02 / k) / (eps * k / 2) - 1.0)
                for eps in (0.08, 0.04, 0.02)]
        assert errs[2] < 2e-4
        assert 3.5 < errs[0] / errs[1] < 4.5 and 3.5 < errs[1] / errs[2] < 4.5


def test_slow_modulation_returns_the_energy() -> None:
    """Result 4: far below resonance (Omega = 0.1 k) the energy after whole cycles is back to 1e-8; it stays O(eps)."""
    eps, Om = 0.05, 0.1
    ts, Es = db.mode_evolve(1.0, eps, Om, 2 * math.pi / Om * 5, 0.01)
    assert abs(Es[-1] / Es[0] - 1.0) < 1e-8
    assert Es.max() / Es[0] - 1.0 < eps
