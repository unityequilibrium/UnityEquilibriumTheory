"""Physics tests for core/03_lanes/scalar_tensor/uet_psi_as_curvature.py: the k = 0 card is f(R)."""
import importlib
import math

import numpy as np
import pytest

pytestmark = pytest.mark.physics
fr = importlib.import_module("core.03_lanes.scalar_tensor.uet_psi_as_curvature")
H = 1e-30  # complex-step size


def rand_params(rng, k=0.0, mu2=None):
    return fr.Params(eps=rng.uniform(0.2, 2.0), xi=-rng.uniform(0.05, 3.0), k=k,
                     mu2=rng.uniform(-2.0, 2.0) if mu2 is None else mu2, lam=rng.uniform(0.1, 2.0),
                     kappa=rng.uniform(0.5, 2.0), Lambda=rng.uniform(0.0, 0.1), rho_star=rng.uniform(0.0, 0.5))


def cstep(fun, x):
    return fun(x + 1j * H).imag / H


def test_card_kinetic_term_is_brans_dicke_with_derived_omega():
    """Derivation check (step 1) at 20 random points: grad Phi from a complex-step derivative of F, not the formula."""
    rng = np.random.default_rng(1)
    for _ in range(20):
        p = rand_params(rng, k=rng.uniform(0.1, 3.0))
        d, gd = rng.uniform(0.05, 1.0), rng.uniform(-2.0, 2.0)
        grad_phi = cstep(lambda x: fr.F(x, p), d) * gd
        assert fr.kinetic_bd(d, grad_phi, p) == pytest.approx(fr.kinetic_card(d, gd, p), rel=1e-10)


def test_omega_vanishes_only_with_k_and_epsilon_removes_psi():
    """omega is proportional to k (f(R) is k = 0); epsilon -> 0 sends F -> 1 and the psi Lagrangian -> 0."""
    rng = np.random.default_rng(2)
    p = rand_params(rng, k=1.3)
    assert fr.bd_omega(0.4, fr.Params(**{**p.__dict__, "k": 0.0})) == 0.0
    R = 0.7
    for eps in (1e-2, 1e-4, 1e-6):
        q = fr.Params(**{**p.__dict__, "eps": eps})
        gr = (R - 2 * q.Lambda) / (2 * q.kappa)
        assert abs(fr.lagrangian_k0(0.5, R, q) - gr) < 10 * eps


def test_f_of_R_is_the_lagrangian_at_the_algebraic_solution():
    """Steps 2-3 at 20 random points on both sides of R_c: f(R) = L(delta*(R), R) and dL/d delta = 0 there."""
    rng = np.random.default_rng(3)
    n_branch = 0
    for _ in range(20):
        p = rand_params(rng)
        R = fr.R_threshold(p) + rng.uniform(-3.0, 3.0)
        d = math.sqrt(fr.delta_sq_of_R(R, p))
        n_branch += d > 0
        assert fr.f_of_R(R, p) == pytest.approx(fr.lagrangian_k0(d, R, p), rel=1e-10, abs=1e-14)
        if d > 0:
            assert abs(cstep(lambda x: fr.lagrangian_k0(x, R, p), d)) < 1e-10
    assert 3 <= n_branch <= 17


def test_f_R_equals_F_over_2kappa_and_f_RR_is_positive():
    """f(R) <-> omega = 0 identity (step 4) and the Dolgov-Kawasaki sign, at 20 random points on the branch."""
    rng = np.random.default_rng(4)
    for _ in range(20):
        p = rand_params(rng)
        R = fr.R_threshold(p) - rng.uniform(0.05, 3.0)  # xi < 0: the branch is below R_c
        d = math.sqrt(fr.delta_sq_of_R(R, p))
        assert d > 0
        assert cstep(lambda x: fr.f_of_R(x, p), R) == pytest.approx(fr.F(d, p) / (2 * p.kappa), rel=1e-10)
        f_rr = (cstep(lambda x: fr.f_of_R(x, p), R + 1e-4) - cstep(lambda x: fr.f_of_R(x, p), R - 1e-4)) / 2e-4
        assert f_rr == pytest.approx(fr.f_RR_branch(p), rel=1e-8)
        assert fr.f_RR_branch(p) > 0


def test_scalaron_formula_gives_starobinsky_mass():
    """Known limit: for f = (R + R^2/(6 M^2))/(2 kappa) the general scalaron formula returns M^2 at any R."""
    for M2, R in [(1.0, 0.3), (4.0, 2.0), (0.25, 7.0)]:
        f_R = (1 + R / (3 * M2)) / 2
        f_RR = 1 / (6 * M2)
        assert fr.scalaron_mass_sq(f_R, f_RR, R) == pytest.approx(M2, rel=1e-12)


def test_branch_scalaron_mass_is_constant_and_matches_closed_form():
    """Step 5 at 20 random points: the general formula on the derived f(R) equals (lam kappa/(eps xi^2) - R_c)/3."""
    rng = np.random.default_rng(5)
    for _ in range(20):
        p = rand_params(rng)
        R = fr.R_threshold(p) - rng.uniform(0.05, 3.0)
        f_R = cstep(lambda x: fr.f_of_R(x, p), R)
        assert fr.scalaron_mass_sq(f_R, fr.f_RR_branch(p), R) == pytest.approx(fr.scalaron_mass_sq_closed(p), rel=1e-10)


def test_negative_xi_with_nonnegative_mu2_is_exactly_gr_everywhere():
    """Step 6: xi < 0, mu2 >= 0 gives R_c <= 2 Lambda, so at every R >= 4 Lambda psi = 0 and f = GR + Lambda."""
    rng = np.random.default_rng(6)
    for _ in range(20):
        p = rand_params(rng, mu2=rng.uniform(0.0, 2.0))
        assert fr.R_threshold(p) <= 2 * p.Lambda + 1e-15
        R = 4 * p.Lambda + rng.uniform(0.0, 10.0)
        assert fr.delta_sq_of_R(R, p) == 0.0
        assert fr.f_of_R(R, p) == (R - 2 * p.Lambda) / (2 * p.kappa) - p.eps * p.rho_star
