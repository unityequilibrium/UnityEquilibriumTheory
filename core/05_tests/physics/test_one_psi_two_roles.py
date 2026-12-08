"""Wave QH1: one psi for early modified gravity and late dark energy.

(a) Derivation check: in a matter-only universe with small psi and no potential, the code's growth rate
    d ln psi / d ln a equals s = (-3/2 + sqrt(9/4 + 12 xi))/2 at 20 random xi (rel < 1e-7; the floor is the
    xi psi^2 nonlinearity and the decaying mode).
(b) Known limit with convergence: a minimally coupled psi in a pure quartic well has envelope ~ 1/a (virial
    w = 1/3); the slope of the peak envelope approaches -1 as the oscillation gets faster than H (lambda = 1e6,
    1e8, 1e10), each deviation smaller than the last.
(c) Identity: the Cassini ceiling solves F'^2/(F + 2 F'^2) = 2.3e-5 and tends to sqrt(2.3e-5)/(2 xi).
(d) Physics of the two roles through the full background: without a quartic term the EMG-sized psi grows
    past the Cassini bound today; with a large quartic term it is drained and w0 stays at -1; at lambda = 1e3
    (xi = 0.02, m = H0) one psi gives an EMG-sized change of F at recombination, 1 + w0 >= 0.02 and passes
    Cassini and lunar laser ranging, but with wa > 0 (w falling toward today, not thawing); the numbers hold
    when the step count is halved.
"""

from __future__ import annotations

import importlib
import math

import numpy as np
import pytest

pytestmark = pytest.mark.physics

m = importlib.import_module("docs.core.03_lanes.scalar_tensor.uet_one_psi_two_roles")


@pytest.mark.parametrize("seed", range(20))
def test_matter_era_growth_exponent(seed: int) -> None:
    xi = float(np.random.default_rng(25000 + seed).uniform(0.01, 0.3))
    N, psi = m.pure_matter_run(xi, psi_i=1e-9, steps=2000)
    k = len(N) // 10
    s_num = (math.log(psi[-1]) - math.log(psi[-k])) / (N[-1] - N[-k])
    assert abs(s_num / m.growth_exponent(xi) - 1.0) < 1e-7


def _envelope_slope(lam: float, steps: int) -> float:
    _, N, y = m.quartic_run(lam, 0.5, steps=steps)
    psi = np.abs(y[:, 0])
    pk = np.array([i for i in range(1, len(psi) - 1) if psi[i] >= psi[i - 1] and psi[i] >= psi[i + 1]])
    sel = pk[N[pk] > -4.0]
    assert len(sel) >= 5
    return float(np.polyfit(N[sel], np.log(psi[sel]), 1)[0])


def test_quartic_envelope_falls_as_one_over_a() -> None:
    devs = [abs(_envelope_slope(lam, st) + 1.0) for lam, st in ((1e6, 6000), (1e8, 6000), (1e10, 12000))]
    assert devs[0] > devs[1] > devs[2]
    assert devs[2] < 2e-3


@pytest.mark.parametrize("xi", [0.005, 0.02, 0.05, 0.1, 0.2])
def test_cassini_ceiling(xi: float) -> None:
    p = m.cassini_psi_ceiling(xi)
    F, dF = 1.0 + xi * p * p, 2.0 * xi * p
    assert abs(dF * dF / (F + 2.0 * dF * dF) / m.CASSINI_GAMMA - 1.0) < 1e-10
    assert abs(p / (math.sqrt(m.CASSINI_GAMMA) / (2.0 * xi)) - 1.0) < 2e-3


def test_no_quartic_breaks_cassini() -> None:
    for xi in (0.02, 0.1):
        p = m.point(xi, 0.0, 1.0, steps=3000)
        assert not p.allowed_today


def test_large_quartic_drains_psi() -> None:
    p = m.point(0.02, 1e8, 1.0, steps=3000)
    assert p.emg_sized and p.allowed_today
    assert abs(1.0 + p.w0) < 0.005
    assert abs(p.psi0) < 2e-3


def test_window_gives_both_roles_and_converges() -> None:
    p6 = m.point(0.02, 1e3, 1.0, steps=6000)
    p3 = m.point(0.02, 1e3, 1.0, steps=3000)
    assert p6.emg_sized and p6.late_dark_energy and p6.allowed_today
    assert p6.wa > 0.0  # w falls toward today: not the thawing shape of T040/T041
    assert abs(p6.w0 - p3.w0) < 1e-3
    assert abs(p6.dF_rec - p3.dF_rec) < 1e-4
