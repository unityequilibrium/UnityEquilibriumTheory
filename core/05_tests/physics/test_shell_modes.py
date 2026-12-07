"""Physics checks for wave SH1 (shell and sheet perturbations of a cooling atmosphere)."""

import sys
from math import sqrt
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "03_lanes" / "persistence"))
import uet_shell_modes as sh  # noqa: E402

pytestmark = pytest.mark.physics


def _lowest_lambdas(L, n2, tti, r_in, r_out, n):
    w = sh.global_modes(L, r_in, r_out, n, lambda r: n2 + 0 * r, lambda r: tti + 0 * r)
    lam = w * (w - 1.0 / tti)
    lam = lam[np.abs(lam.imag) < 1e-6 * (1 + np.abs(lam.real))].real
    out = []  # each lambda appears once per root s; keep one copy, most negative = lowest radial order
    for x in np.sort(lam):
        if not out or abs(x - out[-1]) > 1e-6 * abs(x):
            out.append(x)
    return np.array(out[:3])


@pytest.mark.parametrize("seed", range(20))
def test_global_solver_matches_exact_euler_modes(seed):
    # constant N^2 and t_TI: y = r^(1/2) sin(k pi ln(r/r_in)/ln(r_out/r_in)) is exact
    rng = np.random.default_rng(300 + seed)
    l = int(rng.integers(1, 12))
    L, n2, tti = l * (l + 1), float(10 ** rng.uniform(-1, 1)), float(10 ** rng.uniform(-1, 2))
    r_in, r_out = float(rng.uniform(0.2, 0.6)), float(rng.uniform(1.5, 3.0))
    got = _lowest_lambdas(L, n2, tti, r_in, r_out, 200)
    exact = [sh.euler_lambda(L, n2, k, r_in, r_out) for k in (1, 2, 3)]
    assert got == pytest.approx(exact, rel=8e-3)  # second-order grid error at 200 points


def test_global_solver_converges_at_second_order():
    exact = sh.euler_lambda(6, 1.0, 1, 0.5, 2.0)
    err = [abs(_lowest_lambdas(6, 1.0, 5.0, 0.5, 2.0, n)[0] - exact) for n in (50, 100, 200)]
    assert err[0] / err[1] == pytest.approx(4.0, rel=0.1) and err[1] / err[2] == pytest.approx(4.0, rel=0.1)


@pytest.mark.parametrize("seed", range(20))
def test_every_degree_grows_at_least_half_the_cooling_rate(seed):
    # local limit: Re s >= 1/(2 t_TI) whatever the buoyancy factor
    rng = np.random.default_rng(400 + seed)
    f, n2, tti = float(rng.uniform(0, 1)), float(10 ** rng.uniform(-2, 2)), float(10 ** rng.uniform(-2, 2))
    s = sh.local_rate(f, n2, tti)
    disc = 1.0 / tti**2 - 4.0 * f * n2
    closed = 0.5 / tti + (0.5 * sqrt(disc) if disc > 0 else 0.0)
    assert s == pytest.approx(closed, rel=1e-9)
    assert s >= 0.5 / tti * (1 - 1e-12)


@pytest.mark.parametrize("seed", range(20))
def test_sheet_threshold_scales_as_inverse_root_of_buoyancy(seed):
    # time rescaling t' = sqrt(f) t: a sheet with (R0, f) follows the f = 1 path of R0 sqrt(f)
    rng = np.random.default_rng(500 + seed)
    f, R0 = float(10 ** rng.uniform(-3, 0)), float(10 ** rng.uniform(-1, 1))
    o1, s1 = sh.sheet_evolve(R0, f, t_end=3.0)
    o2, s2 = sh.sheet_evolve(R0 * sqrt(f), 1.0, t_end=3.0)
    assert o1 == o2
    assert s1.t[-1] * sqrt(f) == pytest.approx(s2.t[-1], rel=1e-5)
    assert s1.y[0][-1] == pytest.approx(s2.y[0][-1], rel=1e-5)
    assert s1.y[2][-1] == pytest.approx(s2.y[2][-1], rel=1e-5, abs=1e-9)
