"""Wave QH3: psi with a negative curvature coupling.

(a) Derivation check: in a matter-only universe with small psi and -3/16 < xi < 0, d ln psi / d ln a equals
    q = (-3/2 + sqrt(9/4 + 12 xi))/2 at 20 random xi.
(b) Derivation check: for xi < -3/16 the peaks of |psi| fall as a^(-3/4) (slope within 1e-3 at xi = -1, -3, -10).
(c) Known limit through the general path: as xi psi_i^2 -> 0 the CMB angle shift and G_BBN/G0 - 1 go to zero,
    linearly in xi psi_i^2.
(d) Identity: the Friedmann constraint holds along a negative-xi run.
(e) Physics: at xi = -1, xi psi_i^2 = -0.05 gravity at BBN is 1/(1 - 0.05) times today's (F0 -> 1), psi has faded by
    recombination, Cassini and LLR pass, G_BBN/G0 = 1.053 lies just above the BBN 2-sigma edge 1.05, theta* falls at
    fixed densities and the h that restores it is higher than the reference; the angle shift converges when the step
    count is halved.
"""

from __future__ import annotations

import importlib
import math

import numpy as np
import pytest

pytestmark = pytest.mark.physics

m = importlib.import_module("docs.core.03_lanes.scalar_tensor.uet_negative_xi_early_gravity")
qh1 = importlib.import_module("docs.core.03_lanes.scalar_tensor.uet_one_psi_two_roles")


@pytest.mark.parametrize("seed", range(20))
def test_slow_decay_exponent(seed: int) -> None:
    xi = float(np.random.default_rng(26000 + seed).uniform(-0.15, -0.01))
    N, psi = qh1.pure_matter_run(xi, psi_i=1e-9, steps=2000)
    k = len(N) // 10
    q_num = (math.log(psi[-1]) - math.log(psi[-k])) / (N[-1] - N[-k])
    assert abs(q_num / m.matter_era_exponent(xi).real - 1.0) < 1e-4


@pytest.mark.parametrize("xi", [-1.0, -3.0, -10.0])
def test_oscillating_envelope(xi: float) -> None:
    assert m.matter_era_exponent(xi).real == -0.75
    N, psi = qh1.pure_matter_run(xi, psi_i=1e-9, steps=8000)
    a = np.abs(psi)
    pk = np.array([i for i in range(1, len(a) - 1) if a[i] >= a[i - 1] and a[i] >= a[i + 1]])
    sel = pk[N[pk] > N[0] + 3.0]
    assert len(sel) >= 4
    slope = float(np.polyfit(N[sel], np.log(a[sel]), 1)[0])
    assert abs(slope + 0.75) < 1e-3


def test_weak_coupling_limit() -> None:
    shifts, gs = [], []
    for s in (-1e-2, -1e-3, -1e-4):
        md, rn = m.model(-1.0 / 6.0, s, steps=2000)
        shifts.append(abs(m.theta_shift(-1.0 / 6.0, s, m.OM_REF, steps=2000)))
        gs.append(abs(m.g_ratio(md, rn, 1e6) - 1.0))
    # linear in s: each decade 10 times smaller
    assert all(8.0 < x / y < 12.0 for x, y in zip(shifts, shifts[1:])) and shifts[2] < 3e-5
    assert gs[0] / gs[1] > 9 and gs[1] / gs[2] > 9


def test_friedmann_constraint_negative_xi() -> None:
    md, rn = m.model(-1.0, -0.05, steps=2000)
    a = np.exp(rn.N)
    rho_psi = 0.5 * rn.pi ** 2
    lhs = 3.0 * md.F(rn.psi) * rn.H ** 2
    rhs = a ** -3 + md.r * a ** -4 + rho_psi + md.lambda_eff - 3.0 * rn.H * md.dF(rn.psi) * rn.pi
    assert np.max(np.abs(lhs / rhs - 1.0)) < 1e-10


def test_strong_early_gravity_point() -> None:
    p = m.point(-1.0, -0.05, steps=2000, n_scan=4)
    assert abs(p.G_bbn - 1.0 / 0.95) < 1e-3
    assert abs(p.G_rec - 1.0) < 1e-3
    assert p.allowed_today
    assert 1.05 < p.G_bbn < 1.06 and not p.bbn_ok  # 5 percent sits just above the BBN 2-sigma edge
    assert p.theta_shift_fixed < 0.0 and p.h_match > m.H_REF
    t4 = m.theta_shift(-1.0, -0.05, m.OM_REF, steps=4000)
    assert abs(p.theta_shift_fixed - t4) < 2e-5
