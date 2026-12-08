"""Physics tests for wave PS1 (03_lanes/open_system/uet_pair_store.py)."""

from __future__ import annotations

import importlib.util
import sys
from math import exp, log, sqrt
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


nl1 = load("open_system/uet_shared_store.py")
ps = load("open_system/uet_pair_store.py")
RNG = np.random.default_rng(67)


def state(n, rank=None, rng=RNG):
    d, k = 2**n, rank or 2**n
    G = rng.normal(size=(d, k)) + 1j * rng.normal(size=(d, k))
    rho = G @ G.conj().T
    return rho / np.trace(rho).real


def channel(rng=RNG, k=3):
    """Random qubit channel."""
    G = rng.normal(size=(2 * k, 2)) + 1j * rng.normal(size=(2 * k, 2))
    Q, _ = np.linalg.qr(G)
    return [Q[2 * i : 2 * i + 2] for i in range(k)]


# 1 every boundary holds one store -----------------------------------------------------------------------------------
TREES = [((0, 1), (2, 3)), (((0, 1), 2), 3), (0, (1, (2, 3))), ((0, 2), (1, 3)), ((3, 0), (2, 1))]


@pytest.mark.parametrize("seed", range(5))
def test_merging_in_any_order_adds_the_same(seed):
    rng = np.random.default_rng(seed)
    rho = state(4, rank=[1, 2, 5, 16, 16][seed], rng=rng)
    T = 0.7
    whole = T * ps.total_correlation(rho, [0, 1, 2, 3])
    for t in TREES:
        members, added = ps.merged(rho, T, t)
        assert sorted(members) == [0, 1, 2, 3] and added == pytest.approx(whole, rel=1e-10)
    assert len({round(ps.mutual(rho, [0, 1], [2, 3]), 6), round(ps.mutual(rho, [0, 2], [1, 3]), 6)}) == 2


def test_store_of_the_whole_is_stores_of_the_parts_plus_boundaries():
    T, gaps = 0.8, (1.0, 0.4, 1.7)
    rho = state(3)
    ref = [nl1.thermal(g, T) for g in gaps]
    whole = T * nl1.relative_entropy(rho, np.kron(np.kron(ref[0], ref[1]), ref[2]))
    parts = sum(T * nl1.relative_entropy(ps.reduce(rho, [i]), ref[i]) for i in range(3))
    assert whole == pytest.approx(parts + ps.merged(rho, T, ((0, 1), 2))[1], rel=1e-10)


def test_reduce_and_mutual_agree_with_wave_nl1_and_keep_order():
    rho = state(2)
    for k in (0, 1):
        assert np.allclose(ps.reduce(rho, [k]), nl1.reduce(rho, k), atol=1e-14)
    assert ps.mutual(rho, [0], [1]) == pytest.approx(nl1.mutual_information(rho), rel=1e-12)
    a, b, c = (state(1) for _ in range(3))
    assert np.allclose(ps.reduce(np.kron(np.kron(a, b), c), [2, 0]), np.kron(c, a), atol=1e-13)


# 2 fill and burn ----------------------------------------------------------------------------------------------------
@pytest.mark.parametrize("seed", range(20))
def test_local_channels_only_lower_it(seed):
    rng = np.random.default_rng(seed)
    rho = state(3, rank=1 + seed % 4, rng=rng)
    out = ps.apply(ps.apply(rho, channel(rng), 0), channel(rng), 2)
    assert np.trace(out).real == pytest.approx(1, abs=1e-12)
    for X, Y in (([0], [2]), ([0, 1], [2]), ([0], [1, 2])):
        assert ps.mutual(out, X, Y) <= ps.mutual(rho, X, Y) + 1e-12
    # what is done to 0 and 2 is not seen at 1
    assert np.allclose(ps.reduce(out, [1]), ps.reduce(rho, [1]), atol=1e-13)


def test_contact_can_fill_what_local_action_cannot():
    rho = np.kron(state(1), state(1))
    U = np.array([[1, 0, 0, 0], [0, sqrt(0.5), sqrt(0.5), 0], [0, -sqrt(0.5), sqrt(0.5), 0], [0, 0, 0, 1]])
    assert ps.mutual(rho, [0], [1]) == pytest.approx(0, abs=1e-12) and ps.mutual(U @ rho @ U.T, [0], [1]) > 1e-3


# 3 where a burnt one goes -------------------------------------------------------------------------------------------
@pytest.mark.parametrize("seed", range(6))
def test_loss_with_b_is_gain_with_the_environment(seed):
    rng = np.random.default_rng(100 + seed)
    rho = state(2, rank=1, rng=rng)
    k = channel(rng, k=3)
    big = ps.dilate(rho, k, 1)  # qubits: A, B, environment (2)
    assert np.allclose(ps.reduce(big, [0, 1]), ps.apply(rho, k, 1), atol=1e-12)
    S = ps.entropy(ps.reduce(rho, [0]))
    ab, ae = ps.mutual(big, [0], [1]), ps.mutual(big, [0], [2, 3])
    assert ab + ae == pytest.approx(2 * S, rel=1e-10)
    assert ae == pytest.approx(ps.mutual(rho, [0], [1]) - ab, rel=1e-9) and ae > 0


@pytest.mark.parametrize("seed", range(4))
def test_with_a_mixed_start_the_gain_seen_is_at_most_the_loss(seed):
    rng = np.random.default_rng(200 + seed)
    rho, k = state(2, rank=3, rng=rng), channel(rng, k=3)
    big = ps.dilate(rho, k, 1)
    loss = ps.mutual(rho, [0], [1]) - ps.mutual(big, [0], [1])
    assert 0 <= ps.mutual(big, [0], [2, 3]) <= loss + 1e-10
    assert ps.mutual(big, [0], [1, 2, 3]) == pytest.approx(ps.mutual(rho, [0], [1]), rel=1e-9)  # nothing lost with all kept


# 4 use --------------------------------------------------------------------------------------------------------------
@pytest.mark.parametrize("seed", range(5))
def test_usable_part_lies_between_zero_and_the_store(seed):
    rho = state(2, rank=1 + seed, rng=np.random.default_rng(seed + 9)) if seed < 4 else np.kron(state(1), state(1))
    J, I = ps.usable(rho), ps.mutual(rho, [0], [1])
    assert -1e-10 <= J <= I + 1e-9
    if seed == 0:  # pure: J = S(B), half of I
        assert J == pytest.approx(I / 2, rel=1e-7)
    if seed == 4:
        assert J == pytest.approx(0, abs=1e-9)
    grid = max(ps.gain_given(rho, t, p) for t in np.linspace(0, np.pi, 31) for p in np.linspace(0, np.pi, 31))
    assert J >= grid - 1e-9


def test_classical_correlation_is_usable_in_full_and_the_singlet_half():
    p = np.array([0.4, 0.15, 0.05, 0.4])
    rho = np.diag(p).astype(complex)
    assert ps.usable(rho) == pytest.approx(ps.mutual(rho, [0], [1]), rel=1e-9)
    assert ps.usable(nl1.singlet()) == pytest.approx(log(2), rel=1e-9) and ps.mutual(nl1.singlet(), [0], [1]) == pytest.approx(2 * log(2), rel=1e-9)


def test_bell_diagonal_usable_part_is_the_largest_axis():
    t = np.array([-0.8, 0.5, 0.45])
    rho = np.eye(4, dtype=complex) / 4
    for ti, s in zip(t, (nl1.SX, nl1.SY, nl1.SZ)):
        rho = rho + ti * np.kron(s, s) / 4
    if np.linalg.eigvalsh(rho).min() < 0:
        pytest.fail("not a state")
    assert ps.usable(rho) == pytest.approx(ps.bit_gain(0.8), rel=1e-8)
    assert ps.usable(rho) < ps.mutual(rho, [0], [1])


def test_gain_of_a_measurement_along_each_axis():
    t = np.array([0.3, -0.6, 0.25])
    rho = np.eye(4, dtype=complex) / 4
    for ti, m in zip(t, (nl1.SX, nl1.SY, nl1.SZ)):
        rho = rho + ti * np.kron(m, m) / 4
    for ti, (th, ph) in zip(t, ((np.pi / 2, 0), (np.pi / 2, np.pi / 2), (0, 0))):
        assert ps.gain_given(rho, th, ph) == pytest.approx(ps.bit_gain(abs(ti)), rel=1e-9)
    assert ps.usable(rho) == pytest.approx(ps.bit_gain(0.6), rel=1e-8)


# 5 a late message ---------------------------------------------------------------------------------------------------
@pytest.mark.parametrize("c,g,t", [(1.0, 0.3, 0.5), (0.6, 1.0, 0.2), (0.9, 0.2, 2.0)])
def test_late_message_against_the_channel(c, g, t):
    rho = np.diag([(1 + c) / 4, (1 - c) / 4, (1 - c) / 4, (1 + c) / 4]).astype(complex)
    out = ps.apply(rho, ps.flip((1 - exp(-2 * g * t)) / 2), 1)
    assert ps.usable(out) == pytest.approx(ps.late(c, g, t), rel=1e-7)
    assert ps.late(c, g, t) < ps.late(c, g, 0) == pytest.approx(ps.usable(rho), rel=1e-7)


def test_small_correlation_falls_at_four_times_the_flip_rate():
    c, g = 1e-3, 0.7
    for t in (0.3, 1.0):
        assert ps.late(c, g, t) / ps.late(c, g, 0) == pytest.approx(exp(-4 * g * t), rel=1e-5)
    assert ps.bit_gain(c) == pytest.approx(c * c / 2, rel=1e-5)


@pytest.mark.parametrize("seed", range(6))
def test_waiting_never_helps(seed):
    rng = np.random.default_rng(seed + 40)
    rho, k = state(2, rank=2, rng=rng), channel(rng)
    once = ps.apply(rho, k, 1)
    assert ps.usable(ps.apply(once, k, 1)) <= ps.usable(once) + 1e-8 <= ps.usable(rho) + 2e-8


# 6 size -------------------------------------------------------------------------------------------------------------
def herm(d, rng):
    G = rng.normal(size=(d, d)) + 1j * rng.normal(size=(d, d))
    return (G + G.conj().T) / 2


@pytest.mark.parametrize("seed", range(20))
def test_boundary_store_is_at_most_the_contact_energy(seed):
    rng = np.random.default_rng(seed)
    a, b = rng.integers(2, 5, 2)
    T = float(np.exp(rng.uniform(-2, 2)))
    store, bound = ps.contact_bound(herm(a, rng), herm(b, rng), 0.7 * herm(a * b, rng), T)
    assert 0 <= store <= bound + 1e-10
    z = ps.contact_bound(herm(a, rng), herm(b, rng), np.zeros((a * b, a * b)), T)
    assert z == pytest.approx((0, 0), abs=1e-9)


def test_chain_boundary_store_stays_while_the_chain_grows():
    def chain(n, J=0.6, h=0.9):
        H = np.zeros((2**n, 2**n), complex)
        for i in range(n):
            H += -h * np.kron(np.kron(np.eye(2**i), nl1.SX), np.eye(2 ** (n - i - 1)))
        for i in range(n - 1):
            H += -J * np.kron(np.kron(np.eye(2**i), np.kron(nl1.SZ, nl1.SZ)), np.eye(2 ** (n - i - 2)))
        return H

    got, per = [], []
    for n in (2, 3, 4):
        H, half = chain(2 * n), chain(n)
        Hxy = H - np.kron(half, np.eye(2**n)) - np.kron(np.eye(2**n), half)
        store, bound = ps.contact_bound(half, half, Hxy, 0.7)
        rho = ps.gibbs(half, 0.7)
        F = np.trace(rho @ half).real - 0.7 * ps.entropy(rho)
        got.append(store), per.append(store / abs(2 * F))
        assert store <= bound <= 2 * 0.6 + 1e-12  # two ends of one bond
    assert abs(got[2] - got[1]) < 0.2 * got[1] and per[0] > per[1] > per[2]


def test_high_temperature_store_falls_as_one_over_temperature():
    rng = np.random.default_rng(8)
    Hx, Hy, Hxy = herm(3, rng), herm(3, rng), herm(9, rng)
    s = [ps.contact_bound(Hx, Hy, Hxy, T)[0] for T in (200.0, 400.0)]
    assert s[0] / s[1] == pytest.approx(2, rel=0.02)  # I ~ beta^2, T I ~ beta


# 7 help and harm ----------------------------------------------------------------------------------------------------
@pytest.mark.parametrize("r", [0.3, 0.7, 0.95])
def test_same_information_opposite_use(r):
    g, F, s = 0.1, 1.0, 0.5
    assert ps.shock_information(r) == pytest.approx(ps.shock_information(-r), rel=1e-12)
    assert ps.last_for_ever(g, F, s, r) < ps.last_for_ever(g, F, s, 0.0) < ps.last_for_ever(g, F, s, -r)
    # Gaussian mutual information by entropies of the covariance
    C = np.array([[1, r], [r, 1]])
    assert ps.shock_information(r) == pytest.approx(-0.5 * np.log(np.linalg.det(C)), rel=1e-12)
    # exact survival of one store with the drift and noise of the sum: exponent 2 (2 g)(2 F)/(2 s^2 (1 + r))
    assert ps.last_for_ever(g, F, s, r) == pytest.approx(1 - exp(-2 * (2 * g) * (2 * F) / (2 * s * s * (1 + r))), rel=1e-12)


def test_survival_of_the_shared_pair_by_simulation():
    g, F, s, r = 0.3, 0.6, 0.6, 0.5
    rng, n, dt = np.random.default_rng(2), 20000, 0.002
    x, al = np.full(n, 2 * F), np.ones(n, bool)
    for _ in range(10000):
        z = rng.standard_normal((2, n))
        noise = s * sqrt(dt) * (z[0] + r * z[0] + sqrt(1 - r * r) * z[1])
        x = np.where(al, x + 2 * g * dt + noise, x)
        al &= x > 0
    assert al.mean() == pytest.approx(ps.last_for_ever(g, F, s, r), abs=0.025)
