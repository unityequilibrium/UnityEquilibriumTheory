"""Physics tests for wave TR1 (03_lanes/observation/uet_trace_store.py)."""

from __future__ import annotations

import importlib.util
import sys
from math import exp, log
from pathlib import Path

import numpy as np
import pytest
from scipy.integrate import solve_ivp

pytestmark = pytest.mark.physics
LANES = Path(__file__).resolve().parents[2] / "03_lanes"


def load(rel):
    name = Path(rel).stem
    spec = importlib.util.spec_from_file_location(name, LANES / rel)
    mod = sys.modules.setdefault(name, importlib.util.module_from_spec(spec))
    spec.loader.exec_module(mod)
    return mod


tr = load("observation/uet_trace_store.py")
RNG = np.random.default_rng(1102)


def spectrum(rng, n):
    return np.sort(rng.uniform(0, 4, n))


# 1 a trace is a store -----------------------------------------------------------------------------------------------
def test_store_is_temperature_times_relative_entropy_classical():
    for _ in range(40):
        n = RNG.integers(2, 9)
        E, T = spectrum(RNG, n), RNG.uniform(0.2, 3)
        p = RNG.dirichlet(np.ones(n))
        assert tr.store(p, E, T) == pytest.approx(T * tr.relative_entropy(p, tr.gibbs(E, T)), rel=1e-10)
        assert tr.held_information(p, E, T) == pytest.approx(tr.relative_entropy(p, tr.gibbs(E, T)), rel=1e-10)
        assert tr.store(p, E, T) >= -1e-14


def test_store_is_temperature_times_relative_entropy_quantum():
    for _ in range(25):
        d = RNG.integers(2, 6)
        A = RNG.normal(size=(d, d)) + 1j * RNG.normal(size=(d, d))
        H = (A + A.conj().T) / 2
        G = RNG.normal(size=(d, d)) + 1j * RNG.normal(size=(d, d))
        rho = G @ G.conj().T
        rho /= np.trace(rho).real
        T = RNG.uniform(0.3, 3)
        assert tr.store_q(rho, H, T) == pytest.approx(T * tr.relative_entropy_q(rho, tr._thermal(H, T)), rel=1e-9)


def test_equilibrium_holds_no_trace():
    for _ in range(10):
        E, T = spectrum(RNG, 5), RNG.uniform(0.2, 3)
        assert abs(tr.store(tr.gibbs(E, T), E, T)) < 1e-13


# 2 ceiling ----------------------------------------------------------------------------------------------------------
def test_heating_by_contact_stays_below_the_carnot_share():
    for _ in range(60):
        E = spectrum(RNG, RNG.integers(2, 8))
        Tm = RNG.uniform(0.2, 2)
        Te = Tm * RNG.uniform(1.05, 20)
        Tp = Tm + (Te - Tm) * RNG.uniform(0.01, 1.0)
        Q, F = tr.heated_by_contact(E, Tm, Tp)
        assert Q > 0 and 0 < F < tr.carnot_store(Q, Te, Tm)
        assert F / Tm < tr.trace_ceiling(Q, Te, Tm)


def test_clausius_gap_is_the_store_deficit():
    """Store left = Q - Tm dS (exact); the bound follows from dS >= Q/Te."""
    for _ in range(30):
        E = spectrum(RNG, 6)
        Tm, Tp = RNG.uniform(0.2, 1), RNG.uniform(1.1, 4)
        Q, F = tr.heated_by_contact(E, Tm, Tp)
        p0, p1 = tr.gibbs(E, Tm), tr.gibbs(E, Tp)
        dS = -(p1 * np.log(p1)).sum() + (p0 * np.log(p0)).sum()
        assert F == pytest.approx(Q - Tm * dS, rel=1e-10)
        assert dS >= Q / Tp - 1e-12


def test_reversible_engine_reaches_the_ceiling():
    for _ in range(30):
        n = RNG.integers(3, 8)
        E = spectrum(RNG, n)
        Tm, Te = RNG.uniform(0.2, 1), RNG.uniform(1.5, 10)
        perm = RNG.permutation(n)
        W, Qh, F = tr.written_by_engine(E, Tm, Te, perm)
        if W <= 1e-12:
            continue
        assert F == pytest.approx(W, rel=1e-10)
        assert F / Tm == pytest.approx(tr.trace_ceiling(Qh, Te, Tm), rel=1e-10)


def test_limits_through_the_general_path():
    dE = 2.3
    for Tm in (0.3, 1.0, 7.0):
        assert tr.trace_ceiling(dE, Tm, Tm) == 0.0
        assert tr.trace_ceiling(dE, 1e12, Tm) == pytest.approx(dE / Tm, rel=1e-10)
        assert tr.trace_ceiling(dE, 2 * Tm, Tm) == pytest.approx(dE / (2 * Tm), rel=1e-12)


def test_ceiling_is_the_entropy_the_flow_would_produce():
    for _ in range(30):
        dE, Tm = RNG.uniform(0.1, 5), RNG.uniform(0.1, 3)
        Te = Tm * RNG.uniform(1, 50)
        assert tr.trace_ceiling(dE, Te, Tm) == pytest.approx(tr.entropy_produced(dE, Te, Tm), rel=1e-12)


# 3 Rovelli's bound ------------------------------------------------------------------------------------------------
def test_rovelli_eq6_term_for_term():
    for _ in range(50):
        Cm, tm, tem = RNG.uniform(0.1, 10), RNG.uniform(0.1, 100), RNG.uniform(0.1, 100)
        Tm = RNG.uniform(0.1, 3)
        Te = Tm * RNG.uniform(1, 30)
        dE = tr.rovelli_energy(Cm, Te, Tm, tm, tem)
        assert tr.trace_ceiling(dE, Te, Tm) == pytest.approx(tr.rovelli_ceiling(Cm, Te, Tm, tm, tem), rel=1e-12)


def test_rovelli_energy_from_his_relaxation_law():
    """Eq. (2)-(4): Tm(t) = Te - (Te - Tm) e^{-t/tau_em}; the energy taken in tau_m is Cm [Tm(tau_m) - Tm]."""
    Cm, Te, Tm, tem = 2.0, 5.0, 1.0, 3.0
    for tm in (0.5, 3.0, 20.0):
        sol = solve_ivp(lambda t, y: [(Te - y[0]) / tem], (0, tm), [Tm], rtol=1e-11, atol=1e-13)
        assert Cm * (sol.y[0, -1] - Tm) == pytest.approx(tr.rovelli_energy(Cm, Te, Tm, tm, tem), rel=1e-8)


# 4 fading ---------------------------------------------------------------------------------------------------------
def test_fading_matches_the_master_equation_and_is_monotone():
    eps, Tm = 1.0, 0.5
    peq = 1 / (1 + exp(eps / Tm))
    up, down = None, None
    for g in (0.3, 1.0, 4.0):
        w_up, w_down = g * peq, g * (1 - peq)
        t = np.linspace(0, 6 / g, 80)
        sol = solve_ivp(lambda s, y: [w_up * (1 - y[0]) - w_down * y[0]], (0, t[-1]), [0.9], t_eval=t, rtol=1e-11, atol=1e-13)
        pu, D = tr.two_level_fading(0.9, eps, Tm, g, t)
        assert np.allclose(pu, sol.y[0], rtol=1e-8, atol=1e-11)
        assert np.all(np.diff(D) < 0)


def test_small_trace_fades_at_twice_the_rate():
    eps, Tm, g = 0.7, 1.3, 2.0
    peq = 1 / (1 + exp(eps / Tm))
    t1, t2 = 4.0, 5.0  # later times lose digits in D ~ 1e-11
    _, D = tr.two_level_fading(peq + 0.05, eps, Tm, g, [t1, t2])
    assert -log(D[1] / D[0]) / (t2 - t1) == pytest.approx(2 * g, rel=1e-5)


def test_fading_rate_converges_to_twice_with_the_size_of_the_trace():
    eps, Tm, g = 1.0, 1.0, 1.0
    peq = 1 / (1 + exp(eps / Tm))
    errs = []
    for dev in (0.02, 0.01, 0.005):
        _, D = tr.two_level_fading(peq + dev, eps, Tm, g, [0.0, 1e-5])
        errs.append(abs(-log(D[1] / D[0]) / 1e-5 - 2 * g))
    assert errs[0] > errs[1] > errs[2]
    assert errs[0] / errs[1] == pytest.approx(2.0, rel=0.05) and errs[1] / errs[2] == pytest.approx(2.0, rel=0.05)  # first order in the size


# 5 size -----------------------------------------------------------------------------------------------------------
def test_size_of_one_joule_of_sunlight():
    assert tr.carnot_store(1.0, 5800, 300) == pytest.approx(0.948, abs=1e-3)
    assert tr.trace_bits_per_joule(5800, 300) == pytest.approx(3.30e20, rel=2e-3)
    assert tr.trace_bits_per_joule(310, 300) == pytest.approx(1.12e19, rel=5e-3)
