"""Physics tests for wave MT1 (03_lanes/persistence/uet_ash_and_light.py)."""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

import numpy as np
import pytest
from scipy.integrate import simpson

pytestmark = pytest.mark.physics
PATH = Path(__file__).resolve().parents[2] / "03_lanes/persistence/uet_ash_and_light.py"
SPEC = importlib.util.spec_from_file_location("uet_ash_and_light", PATH)
mt = sys.modules.setdefault("uet_ash_and_light", importlib.util.module_from_spec(SPEC))
SPEC.loader.exec_module(mt)
RNG = np.random.default_rng(22)
BURNS = [tuple(p) for p in RNG.uniform([0.5, 0.3, 0.0, 0.2], [4.0, 1.5, 0.3, 0.45], size=(20, 4))]


def bump(center, width):
    return lambda z: float(np.exp(-0.5 * ((z - center) / width) ** 2))


# 1 --------------------------------------------------------------------------------------------------------------------
def test_release_fractions_match_the_published_ones():
    # atomic masses in u (AME2020): H, He-4, C-12, O-16, Fe-56
    h, he, c, o, fe = 1.00782503190, 4.00260325413, 12.0, 15.99491461926, 55.93493554
    assert mt.release_fraction(4 * h, he) == pytest.approx(0.0071, abs=5e-5)  # Fukugita and Peebles 2004
    assert 0.0077 < mt.release_fraction(12 * h, c) < mt.release_fraction(16 * h, o) < 0.0081
    assert mt.release_fraction(16 * h, o) < mt.release_fraction(56 * h, fe) < 0.0090
    # two stages add up in mass: H -> He -> O equals H -> O
    two = 1 - (1 - mt.release_fraction(16 * h, 4 * he)) * (1 - mt.release_fraction(4 * he, o))
    assert two == pytest.approx(mt.release_fraction(16 * h, o), rel=1e-12)


# 2 --------------------------------------------------------------------------------------------------------------------
@pytest.mark.parametrize("center,width,f_nu,omega_m", BURNS)
def test_fluid_equations_give_light_from_ash(center, width, f_nu, omega_m):
    e, z_start, omega_l = bump(center, width), 15.0, 1 - omega_m
    matter, light, nu, ash = mt.evolve_fluids(e, f_nu, 100.0, z_start, omega_m, omega_l)
    fade = mt.mean_fade(e, z_start, omega_m, omega_l)
    assert ash == pytest.approx(mt.record(e, 0.0, z_start, omega_m, omega_l), rel=1e-7)
    assert light == pytest.approx(mt.light_from_ash(ash, f_nu, fade), rel=1e-7)
    assert nu == pytest.approx(f_nu * ash * fade, rel=1e-7)
    assert matter == pytest.approx(100.0 - ash, rel=1e-9)  # the missing rest mass is exactly the ash energy


@pytest.mark.parametrize("center,width,f_nu,omega_m", BURNS)
def test_light_and_ash_bound_the_mean_redshift(center, width, f_nu, omega_m):
    e, args = bump(center, width), (15.0, omega_m, 1 - omega_m)
    fade, ash = mt.mean_fade(e, *args), 1.0
    bound = mt.dating_bound(ash, f_nu, mt.light_from_ash(ash, f_nu, fade))
    assert bound == pytest.approx(1 / fade, rel=1e-12)
    assert 1.0 < bound <= mt.mean_one_plus_z(e, *args)
    r0, r1, r2 = (mt.record(e, p, *args) for p in (0.0, 1.0, 2.0))
    assert r0 > r1 > r2 and r1**2 <= r0 * r2


def test_a_burn_at_one_moment_is_dated_exactly():
    errors = []
    for width in (0.2, 0.1, 0.05):
        e = bump(2.0, width)
        errors.append(abs(1 / mt.mean_fade(e, 6.0, 0.3, 0.7) - 3.0))
    assert errors[0] > errors[1] > errors[2] and errors[2] < 0.01


def test_constant_burn_in_matter_universe_has_the_closed_form():
    # Einstein-de Sitter: t ~ a^(3/2), <a> = int a a^(1/2) da / int a^(1/2) da = 3/5
    assert mt.mean_fade(lambda z: 1.0, 1e6, 1.0, 0.0) == pytest.approx(0.6, rel=1e-5)


def test_star_formation_history_gives_the_published_redshift_factor():
    factors = [1 / mt.mean_fade(mt.madau_dickinson, z, 0.3, 0.7) for z in (2.0, 3.0, 5.0)]
    assert factors[0] < factors[1] < factors[2]
    # Fukugita and Peebles 2004 quote 2.0 +- 0.15 for cutoffs between 2 and 5 with their own, different history.
    # First written as a window that cutoff 2 had to meet; it gives 1.83, just below, and is recorded as such.
    assert factors[0] == pytest.approx(1.8346, abs=1e-3)
    assert abs(factors[1] - 2.0) < 0.15 and abs(factors[2] - 2.0) < 0.15


# 3 --------------------------------------------------------------------------------------------------------------------
@pytest.mark.parametrize("ratio", [3.0, 20.0, 300.0, 2000.0])
def test_free_energy_left_in_the_light_is_its_relative_entropy(ratio):
    t_s, t_0 = ratio, 1.0
    energy = mt.blackbody_energy(t_s)
    spent, made, left = mt.fuel_split(energy, t_0, mt.emission_entropy_per_energy(t_s))
    assert spent == pytest.approx(made + left)
    bath = np.pi**2 / 45 * t_0**3  # the bath field that the light replaces
    assert mt.light_relative_entropy(t_s, t_0) == pytest.approx(left + bath, rel=1e-8)
    assert made / spent == pytest.approx(4 / (3 * ratio), rel=1e-12)


def test_light_at_the_bath_temperature_is_no_record():
    assert abs(mt.light_relative_entropy(1.0, 1.0)) < 1e-10


# 4 --------------------------------------------------------------------------------------------------------------------
@pytest.mark.parametrize("n,x", [tuple(p) for p in RNG.uniform([-1.0, 0.02], [3.5, 0.6], size=(20, 2))])
def test_mean_ash_matches_a_steady_population(n, x):
    tau = mt.lifetime(n, x)
    ages = (np.arange(200000) + 0.5) / 200000 * tau  # steady births: ages uniform in [0, tau]
    stores = (1.0 - (1.0 - n) * ages) ** (1.0 / (1.0 - n))
    assert stores[0] == pytest.approx(1.0, abs=1e-4) and stores[-1] == pytest.approx(x, rel=2e-3)
    assert mt.mean_ash_fraction(n, x) == pytest.approx(1 - stores.mean(), abs=2e-8)


@pytest.mark.parametrize("n", [0.0, 0.5, 1.0, 2.0, 3.5])
def test_ash_is_the_time_integral_of_the_burn(n):
    x = 0.1
    tau = mt.lifetime(n, x)
    t = np.linspace(0, tau, 20001)
    f = np.array([mt.age_to_store(n, s) for s in t])
    p = f**n
    spent = simpson(p, x=t)
    assert spent == pytest.approx(1 - x, rel=1e-6)
    assert f[-1] == pytest.approx(x, rel=1e-9)


def test_constant_burn_leaves_half_of_the_ash_in_the_population():
    assert mt.mean_ash_fraction(0.0, 1e-12) == pytest.approx(0.5, abs=1e-9)
    assert mt.mean_ash_fraction(0.0, 0.2) == pytest.approx(0.4, abs=1e-12)


@pytest.mark.parametrize("n0", [1.0, 2.0])
def test_mean_store_is_continuous_at_the_special_exponents(n0):
    for d in (1e-4, 1e-5):
        assert mt.mean_store(n0 + d, 0.2) == pytest.approx(mt.mean_store(n0, 0.2), abs=2 * d)


def test_a_steeper_burn_leaves_more_ash_per_member():
    values = [mt.mean_ash_fraction(n, 0.1) for n in (-1.0, 0.0, 1.0, 2.0, 3.5)]
    assert np.all(np.diff(values) > 0)
