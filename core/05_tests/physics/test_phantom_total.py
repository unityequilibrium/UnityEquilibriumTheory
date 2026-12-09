"""Physics tests for wave PH1 (03_lanes/observation/uet_phantom_total.py)."""

from __future__ import annotations

import importlib
import math

import numpy as np
import pytest

pytestmark = pytest.mark.physics
ph = importlib.import_module("core.03_lanes.observation.uet_phantom_total")
frw = ph.frw
RNG = np.random.default_rng(88)
PTS = [(float(RNG.uniform(-1.2, -0.6)), float(RNG.uniform(-1.5, 0.5)), float(RNG.uniform(0.1, 1.0)))
       for _ in range(20)]


@pytest.mark.parametrize("w0,wa,a", PTS)
def test_cpl_density_closed_form_against_integral(w0, wa, a):
    assert ph.cpl_de_density(a, w0, wa) == pytest.approx(ph.cpl_de_density_quad(a, w0, wa), rel=1e-11)


@pytest.mark.parametrize("w0,wa,a", PTS[:10])
def test_total_w_from_expansion_rate(w0, wa, a):
    """Second route: w_tot = -1 - (2/3) dlnH/dN from a finite difference of H^2 = Om a^-3 + (1-Om) rho_DE."""
    h2 = lambda x: ph.OM * x ** -3 + (1 - ph.OM) * ph.cpl_de_density(x, w0, wa)
    d = 1e-5
    dlnh = (math.log(h2(a * math.exp(d))) - math.log(h2(a * math.exp(-d)))) / (4 * d)
    assert -1 - 2 / 3 * dlnh == pytest.approx(ph.cpl_w_total(a, ph.OM, w0, wa), abs=1e-8)


def test_crossing_redshift():
    z = ph.cpl_crossing()
    assert ph.cpl_w(1 / (1 + z)) == pytest.approx(-1.0, abs=1e-14)
    assert z == pytest.approx(0.4545, abs=1e-4)


def test_desi_like_past_is_phantom_in_dark_energy_but_not_in_total():
    zs = np.linspace(0.0, 10.0, 1001)
    wd = [ph.cpl_w(1 / (1 + z)) for z in zs]
    wt = [ph.cpl_w_total(1 / (1 + z)) for z in zs]
    assert min(wd) < -1.47  # -0.75 - 0.8 (1 - 1/11) at z = 10
    assert min(wt) > -0.54


def test_lambda_limit_total_w():
    """Known limit: w0 = -1, wa = 0 gives w_tot = -Omega_L(a)."""
    for a in (0.3, 1.0, 3.0):
        ol = (1 - ph.OM) / ((1 - ph.OM) + ph.OM * a ** -3)
        assert ph.cpl_w_total(a, ph.OM, -1.0, 0.0) == pytest.approx(-ol, rel=1e-13)


def test_minimal_coupling_psi_never_apparent_phantom():
    """C1 known result through the general path: xi_c = 0 keeps w_DE >= -1 and w_tot >= -1."""
    bg, _ = frw.calibrated(2.0, 0.0, 0.6, omega_m0=0.30, steps=600)
    N, wt, wd = ph.run_totals(bg, 0.6, steps_past=600, n_end=4.0)
    assert wd[N <= 0].min() >= -1.0 - 1e-9
    assert wt.min() >= -1.0 - 1e-9
