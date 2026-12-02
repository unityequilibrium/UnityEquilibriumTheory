"""Physics tests for wave NL1 (03_lanes/open_system/uet_shared_store.py)."""

from __future__ import annotations

import importlib.util
import sys
from math import log, sqrt
from pathlib import Path

import numpy as np
import pytest

pytestmark = pytest.mark.physics
LANES = Path(__file__).resolve().parents[2] / "03_lanes"


def load(rel):
    name = Path(rel).stem
    spec = importlib.util.spec_from_file_location(name, LANES / rel)
    mod = sys.modules.setdefault(name, importlib.util.module_from_spec(spec))
    spec.loader.exec_module(mod)
    return mod


ss = load("open_system/uet_shared_store.py")


def random_state(seed, rank=4):
    r = np.random.default_rng(seed)
    v = r.normal(size=(4, rank)) + 1j * r.normal(size=(4, rank))
    a = v @ v.conj().T
    return a / np.trace(a).real


def random_unitary(r):
    q, _ = np.linalg.qr(r.normal(size=(2, 2)) + 1j * r.normal(size=(2, 2)))
    return q


@pytest.mark.parametrize("seed", range(20))
def test_store_splits_into_two_parts_and_a_shared_part(seed):
    rho, t, g = random_state(seed), 0.5 + 0.1 * seed, 1.0 + 0.05 * seed
    tau = ss.thermal(g, t)
    whole = ss.store(rho, np.kron(tau, tau), t)
    parts = ss.store(ss.reduce(rho, 0), tau, t) + ss.store(ss.reduce(rho, 1), tau, t)
    assert whole == pytest.approx(parts + t * ss.mutual_information(rho), rel=1e-10)
    # local free energies from energy and entropy
    h = np.diag([g, 0.0])
    ra = ss.reduce(rho, 0)
    f = np.trace(ra @ h).real - t * ss.entropy(ra) + t * log(1 + np.exp(-g / t))
    assert ss.store(ra, tau, t) == pytest.approx(f, rel=1e-9)


@pytest.mark.parametrize("seed", range(20))
def test_shared_part_is_invisible_locally_and_unchanged_by_local_turns(seed):
    r = np.random.default_rng(seed)
    rho = random_state(seed + 100, 2)
    u = np.kron(random_unitary(r), random_unitary(r))
    assert ss.mutual_information(u @ rho @ u.conj().T) == pytest.approx(ss.mutual_information(rho), rel=1e-9)
    assert ss.chsh(u @ rho @ u.conj().T) == pytest.approx(ss.chsh(rho), rel=1e-9)
    product = np.kron(ss.reduce(rho, 0), ss.reduce(rho, 1))
    for side in (0, 1):
        assert np.allclose(ss.reduce(product, side), ss.reduce(rho, side), atol=1e-13)
    assert ss.mutual_information(product) == pytest.approx(0, abs=1e-10) and ss.mutual_information(rho) > 1e-3


@pytest.mark.parametrize("seed", range(20))
def test_a_bath_at_one_side_burns_the_shared_store_without_a_signal(seed):
    rho = random_state(seed + 7, 2)
    k = ss.kraus_thermal(0.3, 1.0, 0.8)
    assert np.allclose(sum(x.conj().T @ x for x in k), np.eye(2), atol=1e-12)
    tau = ss.thermal(1.0, 0.8)
    assert np.allclose(sum(x @ tau @ x.conj().T for x in k), tau, atol=1e-12)
    out = ss.apply(rho, k, 0)
    assert np.allclose(ss.reduce(out, 1), ss.reduce(rho, 1), atol=1e-12)
    assert ss.mutual_information(out) < ss.mutual_information(rho)
    assert ss.store(ss.reduce(out, 0), tau, 0.8) <= ss.store(ss.reduce(rho, 0), tau, 0.8) + 1e-12


def test_channel_is_the_master_equation():
    g, t, n = 1.0, 0.8, 1 / np.expm1(1.0 / 0.8)
    rho = random_state(1)[:2, :2]
    rho = rho / np.trace(rho).real
    low = np.array([[0, 0], [1, 0]], dtype=complex)
    d = lambda L, x: L @ x @ L.conj().T - 0.5 * (L.conj().T @ L @ x + x @ L.conj().T @ L)  # noqa: E731
    h = 1e-6
    num = (sum(k @ rho @ k.conj().T for k in ss.kraus_thermal(h, g, t)) - rho) / h
    assert np.allclose(num, (n + 1) * d(low, rho) + n * d(low.conj().T, rho), atol=1e-5)


def test_chsh_formula_by_direct_search():
    rng = np.random.default_rng(2)
    for seed in range(4):
        rho = random_state(seed + 50, 1)
        tm, best = ss.correlation_matrix(rho), 0.0
        b = rng.normal(size=(200000, 2, 3))
        b /= np.linalg.norm(b, axis=2, keepdims=True)
        best = np.max(np.linalg.norm((b[:, 0] + b[:, 1]) @ tm.T, axis=1) + np.linalg.norm((b[:, 0] - b[:, 1]) @ tm.T, axis=1))
        assert best <= ss.chsh(rho) + 1e-9 and best == pytest.approx(ss.chsh(rho), rel=1e-2)


def test_price_of_nonlocality_holds_for_every_state_tried():
    worst = np.inf
    for seed in range(3000):
        rho = random_state(seed, 1 + seed % 3)
        b, i = ss.chsh(rho), ss.mutual_information(rho)
        assert b <= 2 + 4 * sqrt(i) + 1e-9
        assert i >= ss.bell_price(b) - 1e-12
        if b > 2.05:
            worst = min(worst, i / (b - 2) ** 2)
    assert worst > 2.0
    assert ss.bell_price(2 * sqrt(2)) == pytest.approx(0.0429, abs=1e-4)


@pytest.mark.parametrize("theta", [0.05, 0.2, 0.5, np.pi / 4])
def test_pure_states_violate_at_any_shared_store(theta):
    v = np.array([np.cos(theta), 0, 0, np.sin(theta)], dtype=complex)
    rho = np.outer(v, v.conj())
    c = np.sin(2 * theta)
    assert ss.concurrence(rho) == pytest.approx(c, abs=1e-6)
    assert ss.chsh(rho) == pytest.approx(2 * sqrt(1 + c * c), rel=1e-9) and ss.chsh(rho) > 2
    p = np.array([np.cos(theta) ** 2, np.sin(theta) ** 2])
    assert ss.mutual_information(rho) == pytest.approx(-2 * np.sum(p * np.log(p)), rel=1e-7)


def test_singlet_and_the_least_bell_diagonal_store():
    s = ss.singlet()
    assert ss.mutual_information(s) == pytest.approx(2 * log(2)) and ss.chsh(s) == pytest.approx(2 * sqrt(2))
    assert ss.bell_diagonal_information(1, 0, 0) == pytest.approx(log(2))
    assert ss.least_bell_diagonal_information(150) == pytest.approx(0.553, abs=2e-3)
    rho = sum(t * np.kron(a, a) for t, a in zip((0.6, -0.5, 0.3), (ss.SX, ss.SY, ss.SZ)))
    rho = (np.eye(4) + rho) / 4
    assert ss.mutual_information(rho) == pytest.approx(ss.bell_diagonal_information(0.6, -0.5, 0.3), rel=1e-9)


@pytest.mark.parametrize("gap", [0.2, 1.0, 3.0])
def test_order_of_death(gap):
    s = ss.singlet()
    t_bell = ss.death_time(lambda r: ss.chsh(r) - 2, s, gap, 1.0)
    t_ent = ss.death_time(lambda r: ss.concurrence(r) - 1e-12, s, gap, 1.0)
    assert 0 < t_bell < t_ent < 5
    if gap == 1.0:
        assert (t_bell, t_ent) == pytest.approx((0.160, 0.456), abs=1e-3)
    rate = 2 * (2 / np.expm1(gap) + 1)  # T I decays at the longitudinal rate of two baths, squared correlations
    i = [ss.mutual_information(ss.decayed(s, t_ent + x, gap, 1.0)) for x in (0.0, 0.5, 1.0)]
    assert i[0] > i[1] > i[2] > 0  # no finite death of the shared store
    assert 0.5 * rate < np.log(i[1] / i[2]) / 0.5 < 2.5 * rate
