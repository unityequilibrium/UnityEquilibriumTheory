"""Physics tests for core/03_lanes/open_system/uet_burn_law_any_bath.py: layer-2 burn law for any matter in any thermal bath."""
import importlib

import numpy as np
import pytest

pytestmark = pytest.mark.physics
br = importlib.import_module("core.03_lanes.open_system.uet_burn_law_any_bath")


def random_system(rng):
    n = int(rng.integers(2, 7))
    E = np.sort(rng.uniform(-2.0, 3.0, n))
    T = float(rng.uniform(0.2, 3.0))
    base = rng.uniform(0.0, 1.0, (n, n))
    g = br.detailed_balance_rates(E, T, base + base.T)
    return n, E, T, g


def test_free_energy_above_equilibrium_is_T_times_relative_entropy():
    """Step 3, identity at 20 random states and spectra: F - F_eq = T S(rho || rho_eq)."""
    rng = np.random.default_rng(11)
    for _ in range(20):
        n, E, T, _ = random_system(rng)
        rho = br.random_state(rng, n)
        lhs = br.free_energy(rho, E, T) - br.free_energy_eq(E, T)
        assert lhs == pytest.approx(T * br.relative_entropy(rho, br.gibbs(E, T)), rel=1e-10, abs=1e-12)
        assert lhs >= -1e-12


def test_gibbs_state_is_stationary_for_any_detailed_balance_rates():
    """Step 2 at 20 random generators: L(rho_eq) = 0."""
    rng = np.random.default_rng(12)
    for _ in range(20):
        n, E, T, g = random_system(rng)
        assert np.abs(br.lindblad(br.gibbs(E, T), E, g)).max() < 1e-12


def test_entropy_production_is_nonnegative_spohn():
    """Step 4 at 200 random states and generators: sigma >= 0 (Spohn), zero at Gibbs."""
    rng = np.random.default_rng(13)
    for _ in range(200):
        n, E, T, g = random_system(rng)
        assert br.entropy_production(br.random_state(rng, n), E, T, g) >= -1e-12
    n, E, T, g = random_system(rng)
    assert abs(br.entropy_production(br.gibbs(E, T), E, T, g)) < 1e-10


def test_burn_rate_equals_minus_dF_dt_along_the_evolution():
    """Second route, with convergence order: -dF/dt from central differences of the propagated state tends to
    T sigma at second order in the step (three steps, each 10x smaller), and agrees to 1e-6 at the smallest."""
    rng = np.random.default_rng(14)
    for _ in range(10):
        n, E, T, g = random_system(rng)
        rho = br.random_state(rng, n)
        target = T * br.entropy_production(rho, E, T, g)
        scale = max(1.0, g.sum(axis=0).max(), np.abs(E).max())
        errs = []
        for h in (1e-3 / scale, 1e-4 / scale, 1e-5 / scale):
            fp = br.free_energy(br.evolve(rho, E, g, h, steps=20), E, T)
            fm = br.free_energy(br.evolve(rho, E, g, -h, steps=20), E, T)
            errs.append(abs(-(fp - fm) / (2 * h) - target))
        assert errs[2] <= 1e-6 * max(1.0, abs(target))
        if errs[2] > 1e-10 * max(1.0, abs(target)):
            assert 30 < errs[1] / errs[2] < 300


def test_free_energy_falls_monotonically_to_equilibrium():
    """Convergence: F - F_eq decreases at every step and reaches ~0 after many relaxation times."""
    rng = np.random.default_rng(15)
    n, E, T, g = random_system(rng)
    rho = br.random_state(rng, n)
    gap = []
    for _ in range(8):
        gap.append(br.free_energy(rho, E, T) - br.free_energy_eq(E, T))
        rho = br.evolve(rho, E, g, 2.0 / g[g > 0].min(), steps=400)
    assert all(b <= a + 1e-12 for a, b in zip(gap, gap[1:]))
    assert gap[-1] < 1e-3 * gap[0]


def test_matter_mode_reproduces_the_damped_oscillator_rate_law():
    """Known limit through the general generator: d<n>/dt = -gamma (<n> - N) (TB1's rate law)."""
    rng = np.random.default_rng(16)
    E, g, N = br.oscillator(nmax=60, omega=1.0, T=0.8, gamma=0.3)
    for _ in range(20):
        p = rng.dirichlet(np.ones(6))
        rho = np.zeros((60, 60), dtype=complex)
        rho[:6, :6] = np.diag(p)
        n_op = np.diag(np.arange(60.0))
        dn = np.real(np.trace(n_op @ br.lindblad(rho, E, g)))
        assert dn == pytest.approx(-0.3 * (np.real(np.trace(n_op @ rho)) - N), rel=1e-10)
