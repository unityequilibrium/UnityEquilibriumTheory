"""Physics checks for wave FC1 (flat sheets against thermal conduction)."""

import sys
from math import cos, pi, sqrt
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "03_lanes" / "persistence"))
import uet_sheet_conduction as fc  # noqa: E402
import uet_shell_modes as sh  # noqa: E402

pytestmark = pytest.mark.physics


def _rng(seed):
    return np.random.default_rng(600 + seed)


@pytest.mark.parametrize("seed", range(20))
def test_gravity_is_hydrostatic(seed):
    # -dP/dr / rho by central differences of P = n k T, n ~ r^-p, against Result 1
    rng = _rng(seed)
    kt, r, p = float(rng.uniform(1, 8)), float(rng.uniform(1, 100)) * fc.KPC, float(rng.uniform(0.5, 2.5))
    pres = lambda x: x ** (-p) * kt * fc.KEV  # noqa: E731  (per unit n at r = 1 cm; cancels)
    h = 1e-5 * r
    dpdr = (pres(r + h) - pres(r - h)) / (2 * h)
    rho = r ** (-p) * fc.MU * fc.M_P
    assert -dpdr / rho == pytest.approx(fc.gravity(r, kt, p), rel=1e-8)


@pytest.mark.parametrize("seed", range(20))
def test_density_gives_the_requested_ratio(seed):
    rng = _rng(seed)
    kt, r, R0 = float(rng.uniform(1, 8)), float(rng.uniform(1, 100)) * fc.KPC, float(10 ** rng.uniform(0, 2))
    n = fc.density_for_ratio(R0, r, kt)
    assert fc.cooling_time(n, kt) / fc.free_fall_time(r, kt) == pytest.approx(R0, rel=1e-12)


@pytest.mark.parametrize("seed", range(20))
def test_conduction_rate_from_heat_equation(seed):
    # second route: (3/2) n k dT/dt = kappa d2T/dx2 for an isobaric cosine wave, second differences on a grid;
    # isobaric: c_p = (5/2) n k, so rate = kappa k^2 / ((5/2) n k_B)
    rng = _rng(seed)
    kap, n, k = float(10 ** rng.uniform(10, 14)), float(10 ** rng.uniform(-3, 0)), float(10 ** rng.uniform(-23, -21))
    dx = 1e-4 / k
    lap = (cos(k * dx) - 2.0 + cos(-k * dx)) / dx**2  # at x = 0, T' = cos(kx)
    rate = -kap * lap / (2.5 * n * fc.K_B)
    assert rate == pytest.approx(fc.conduction_rate(kap, k, n), rel=1e-6)


@pytest.mark.parametrize("seed", range(20))
def test_field_length_is_marginal(seed):
    rng = _rng(seed)
    tc, kap, n = float(10 ** rng.uniform(14, 17)), float(10 ** rng.uniform(8, 14)), float(10 ** rng.uniform(-3, 0))
    k_f = 2 * pi / fc.field_length(tc, kap, n)
    assert fc.growth_rate(tc, fc.conduction_rate(kap, k_f, n)) == pytest.approx(0.0, abs=1e-12 / tc)
    # thicker than lambda_F grows; thinner: conduction beats cooling (with buoyancy, both roots then decay)
    assert fc.growth_rate(tc, fc.conduction_rate(kap, 0.9 * k_f, n)) > 0
    assert fc.growth_rate(tc, fc.conduction_rate(kap, 1.1 * k_f, n), 1.0, (0.1 / tc) ** 2) < 0


@pytest.mark.parametrize("seed", range(20))
def test_no_conduction_recovers_sh1(seed):
    rng = _rng(seed)
    f, n2, tc = float(rng.uniform(0, 1)), float(10 ** rng.uniform(-2, 2)), float(10 ** rng.uniform(-2, 2))
    assert fc.growth_rate(tc, 0.0, f, n2) == pytest.approx(sh.local_rate(f, n2, tc / 0.9), rel=1e-9)


@pytest.mark.parametrize("seed", range(20))
def test_conduction_share_is_scale_free_and_linear_in_kappa(seed):
    # t_cool, t_ff ~ r and n ~ 1/r at fixed t_cool/t_ff, so x depends on Delta/r0, not r0; x ~ kappa
    rng = _rng(seed)
    kt, R0, d, l = float(rng.uniform(1, 8)), float(10 ** rng.uniform(0, 1.5)), float(rng.uniform(0.01, 0.1)), int(rng.integers(1, 12))
    a = fc.sheet_survival(kt, 10.0, R0, 1.0, d, l)
    r0b = float(rng.uniform(5, 80))
    b = fc.sheet_survival(kt, r0b, R0, 1.0, d, l)
    c = fc.sheet_survival(kt, 10.0, R0, 0.01, d, l)
    assert a["x_isotropic"] == pytest.approx(b["x_isotropic"], rel=1e-10)
    assert a["lambda_F_kpc"] / 10.0 == pytest.approx(b["lambda_F_kpc"] / r0b, rel=1e-10)
    assert c["x_isotropic"] == pytest.approx(0.01 * a["x_isotropic"], rel=1e-12)
    assert c["lambda_F_kpc"] == pytest.approx(sqrt(0.01) * a["lambda_F_kpc"], rel=1e-12)
