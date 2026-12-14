"""Physics tests for core/03_lanes/scalar_tensor/uet_me_recombination.py: route-B electron mass at recombination."""
import importlib
import math

import numpy as np
import pytest

pytestmark = pytest.mark.physics
me = importlib.import_module("core.03_lanes.scalar_tensor.uet_me_recombination")
N_REC = -math.log1p(me.Z_REC)


def test_kination_saturates_the_excursion_bound():
    """Known limit through the general path: a free field carrying all but 1e-10 of the energy (kination) moves
    psi_N = sqrt(6) M per e-fold, so the excursion approaches the bound from below."""
    om0 = 1.0 - 1e-10
    p0 = math.sqrt(6.0 * om0)  # V = 0: Omega_psi = psi_N^2 / 6
    rho_r0 = 3.0 * (1.0 - om0) * math.exp(4.0 * N_REC)  # radiation share 1e-10 at the start (H^2 = 1 there)
    n, psi, p, om = me.evolve(lambda x: 0.0, lambda x: 0.0, 0.0, p0, (N_REC, 0.0), rho_m0=0.0, rho_r0=rho_r0)
    dpsi = psi[-1] - psi[0]
    assert dpsi <= me.max_dpsi(1.0)
    assert dpsi == pytest.approx(me.max_dpsi(1.0), rel=1e-4)


@pytest.mark.parametrize("seed", [1, 2, 3, 4, 5])
def test_random_positive_potentials_stay_inside_the_bound(seed):
    """Energy positivity: for random V >= 0 and initial kicks, |psi_N| <= sqrt(6 Omega_psi) at every step."""
    rng = np.random.default_rng(seed)
    v0, m2, slope = rng.uniform(0, 2), rng.uniform(0, 5), rng.uniform(-1, 1)
    v = lambda x: v0 + m2 * x * x / 2 + slope * x + abs(slope) * 10 + 1e-3  # noqa: E731  (positive on the range reached)
    dv = lambda x: m2 * x + slope  # noqa: E731
    n, psi, p, om = me.evolve(v, dv, rng.uniform(-1, 1), rng.uniform(-1, 1), (N_REC, 0.0))
    assert np.all(np.abs(p) <= np.sqrt(6 * om) * (1 + 1e-9))
    assert abs(psi[-1] - psi[0]) <= me.max_dpsi(float(om.max())) * (1 + 1e-9)


def test_bound_numbers_and_mass_ratio_charge():
    """Closed forms: Delta ln m_e <= beta_s sqrt(6) ln(1+z); m_e/m_p moves with the NP3 charge 0.696."""
    assert me.max_dln_me() == pytest.approx(8.8e-6 * math.sqrt(6) * math.log(1091.0), rel=1e-12)
    assert me.max_dln_me_over_mp() / me.max_dln_me() == pytest.approx(0.6956465087317142, rel=1e-9)
