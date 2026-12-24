"""Physics tests for wave CM1: how much the later one catches (uet_catch.py)."""

import importlib

import numpy as np
import pytest
from scipy.integrate import quad, solve_ivp
from scipy.optimize import minimize_scalar

pytestmark = pytest.mark.physics

cm = importlib.import_module("core.03_lanes.open_system.uet_catch")


def swing(k, g, o, d, s, T, a0=0.0):
    """Amplitude and burnt energy by running the equation of the swing; s(t) complex."""
    K = k + o + g
    def rhs(t, y):
        a = y[0] + 1j * y[1]
        da = -(1j * d + K / 2) * a + np.sqrt(k) * s(t)
        return [da.real, da.imag, g * abs(a) ** 2]
    r = solve_ivp(rhs, (0, T), [a0, 0.0, 0.0], rtol=1e-10, atol=1e-13, dense_output=True)
    return r


def test_steady_share_and_store_by_running_the_swing():
    rng = np.random.default_rng(1)
    for _ in range(25):
        k, g, o, R = rng.uniform(0.2, 2, 4)
        d = rng.uniform(-2, 2)
        r = swing(k, g, o, d, lambda t: np.sqrt(R), 60 / (k + g + o))
        a = r.y[0, -1] + 1j * r.y[1, -1]
        assert g * abs(a) ** 2 / R == pytest.approx(cm.share(k, g, o, d), rel=1e-6)
        back = abs(np.sqrt(R) - np.sqrt(k) * a) ** 2                          # what leaves by the way it came
        assert back + (o + g) * abs(a) ** 2 == pytest.approx(R, rel=1e-6)       # nothing lost
        r = swing(k, g, o, 0.0, lambda t: np.sqrt(R), 60 / (k + g + o))
        assert r.y[0, -1] ** 2 == pytest.approx(cm.store(R, k, g, o), rel=1e-6)


def string(lam, g, W=1.0, h=0.05, cells=400, T=1300.0):
    """Second route, no rates put in: a string on a grid, phi_tt = phi_zz - lam x' at one place, and there a mass on a spring,
    x'' + g x' + W^2 x = lam phi_t. A tone is sent in from the left. Returns the shares burnt, sent back and sent on."""
    m, w = cells // 2, 40 * 2 * np.pi / W
    tone = lambda t: np.sin(W * t) * np.clip(t / 200, 0, 1)
    old, now = np.zeros(cells), np.zeros(cells)
    xo = x = 0.0
    burnt = came = back = on = 0.0
    older = last = 0.0
    for i in range(int(T / h)):
        t = i * h
        new = np.empty(cells)
        new[1:-1] = now[2:] + now[:-2] - old[1:-1]
        new[0] = tone(t + h) + now[1] - tone(t - h)                            # what comes from the string leaves freely
        new[-1] = now[-2]
        # the place of the mass: phi_new = A - lam (xn - xo)/2, with xn from its own equation
        A, c = new[m], lam / (2 * h)
        xn = ((2 * x - xo) / h ** 2 + g * xo / (2 * h) - W * W * x + c * (A + lam * xo / 2 - old[m])) / (1 / h ** 2 + g / (2 * h) + c * lam / 2)
        new[m] = A - lam * (xn - xo) / 2
        ref = new[1] - tone(t)                                                 # what runs back to the left
        if t > T - w:
            v = (xn - xo) / (2 * h)
            burnt += g * v * v
            came += ((tone(t + h) - tone(t - h)) / (2 * h)) ** 2
            on += ((new[-1] - old[-1]) / (2 * h)) ** 2
            back += ((ref - older) / (2 * h)) ** 2
        older, last = last, ref
        old, now, xo, x = now, new, x, xn
    return burnt / came, back / came, on / came


def test_a_wave_on_a_string_gives_the_same_share():
    for lam, g in ((0.4, 0.08), (0.4, 0.02), (0.3, 0.2)):
        k = lam ** 2 / 4
        b, back, on = string(lam, g)
        assert b + back + on == pytest.approx(1, abs=1e-3)
        assert b == pytest.approx(cm.share(k, g, other=k), rel=5e-3)
    assert string(0.4, 0.08)[0] == pytest.approx(0.5, abs=3e-3)                 # matched, open to both sides: half at most


def test_share_of_a_source_that_dies_away():
    rng = np.random.default_rng(2)
    for _ in range(12):
        k, g, o, s = rng.uniform(0.2, 2, 4)
        d = rng.uniform(-1, 1)
        T = 45 / min(s, k + g + o)
        r = swing(k, g, o, d, lambda t: np.exp(-s * t / 2), T)
        assert r.y[2, -1] * s == pytest.approx(cm.share(k, g, o, d, s), rel=1e-5)


def test_share_of_what_arrives_out_of_step():
    """Second route: add up tones over a line of width `spread`."""
    rng = np.random.default_rng(3)
    for _ in range(20):
        k, g, o, s = rng.uniform(0.2, 2, 4)
        d = rng.uniform(-2, 2)
        f = lambda x: s / 2 / np.pi / ((x - d) ** 2 + s * s / 4) * cm.share(k, g, o, x)
        assert quad(f, -np.inf, np.inf, limit=400, epsabs=1e-12)[0] == pytest.approx(cm.share(k, g, o, d, s), rel=1e-7)


def test_best_burning_found_by_search():
    rng = np.random.default_rng(4)
    for _ in range(20):
        k, o, s = rng.uniform(0.1, 2, 3) * [1, rng.integers(0, 2), rng.integers(0, 2) * 5]
        r = minimize_scalar(lambda y: -cm.share(k, np.exp(y), o, 0.0, s), bounds=(-6, 6), method="bounded", options=dict(xatol=1e-9))
        assert np.exp(r.x) == pytest.approx(cm.best_burning(k, o, s), rel=1e-5)
    assert cm.share(1, cm.best_burning(1)) == pytest.approx(1) and cm.share(1, cm.best_burning(1, 1), 1) == pytest.approx(0.5)


def test_the_main_equation_with_this_intake_is_the_swing():
    """dF/dt = c(F) R - P(F) run as a store law, against the swing it stands for."""
    rng = np.random.default_rng(5)
    for _ in range(8):
        k, g, o, R = rng.uniform(0.2, 2, 4)
        F0 = rng.uniform(0.01, 5)
        T = 6 / (k + g + o)
        a = swing(k, g, o, 0.0, lambda t: np.sqrt(R), T, a0=np.sqrt(F0))
        f = solve_ivp(lambda t, F: cm.intake(F, R, k, o) - g * F, (0, T), [F0], rtol=1e-10, atol=1e-13, dense_output=True)
        for t in np.linspace(0, T, 9):
            assert f.sol(t)[0] == pytest.approx(a.sol(t)[0] ** 2, rel=1e-6)
        assert cm.intake(cm.store(R, k, g, o), R, k, o) == pytest.approx(g * cm.store(R, k, g, o), rel=1e-12)
    k, o, R = 0.7, 0.4, 1.3
    F = np.linspace(0, 4 * k * R / (k + o) ** 2, 200001)
    i = cm.intake(F, R, k, o)
    assert i[0] == 0 and abs(i[-1]) < 1e-12 and np.all(i[1:-1] > 0)
    assert F[i.argmax()] == pytest.approx(k * R / (k + o) ** 2, rel=1e-4) and i.max() == pytest.approx(k / (k + o) * R, rel=1e-8)


def test_no_thing_has_all_three():
    """Store most, use most, last longest are at different burning rates."""
    g = np.geomspace(1e-4, 1e3, 4001)
    F, c, t = cm.store(1.0, 1.0, g), cm.share(1.0, g), cm.life(1.0, g)
    assert F.argmax() == 0 and t.argmax() == 0 and g[c.argmax()] == pytest.approx(1, rel=5e-3)
    assert c[0] < 1e-3 and F[c.argmax()] == pytest.approx(F[0] / 4, rel=1e-2)
    k = np.geomspace(1e-3, 1e3, 4001)                                          # and at a given burning, the longest lived catches least
    assert cm.life(k, 1.0).argmax() == 0 and cm.share(k, 1.0)[0] < 5e-3


def test_life_after_the_source_ends():
    k, g, o = 0.5, 0.3, 0.2
    r = swing(k, g, o, 0.0, lambda t: 0.0, cm.life(k, g, o), a0=1.0)
    assert r.y[0, -1] ** 2 == pytest.approx(np.exp(-1), rel=1e-8)


def test_a_good_catcher_is_a_good_sender():
    """Noise from outside (W1) and from the burning side (W2): energy held and heat passed, by the equation of the mean square and by
    adding up the share over all tones."""
    rng = np.random.default_rng(6)
    for _ in range(12):
        k, g, W1, W2 = rng.uniform(0.2, 3, 4)
        r = solve_ivp(lambda t, F: -(k + g) * F + k * W1 + g * W2, (0, 60 / (k + g)), [0.0], rtol=1e-11, atol=1e-13)
        F = r.y[0, -1]
        flow = cm.intake_of_heat(F, W1, k)
        assert flow == pytest.approx(g * (F - W2), abs=1e-8)                    # in at one side, out at the other
        assert flow == pytest.approx(cm.openness(k, g) * (W1 - W2), abs=1e-8)
        assert quad(lambda x: cm.share(k, g, 0.0, x) / 2 / np.pi, -np.inf, np.inf)[0] == pytest.approx(cm.openness(k, g), rel=1e-8)


def test_heat_shared_by_a_random_swing():
    """The mean square itself, from many random runs with no formula for it."""
    rng = np.random.default_rng(8)
    k, g, W1, W2, dt, n = 0.8, 0.5, 2.0, 0.4, 0.01, 6000
    a = np.zeros(n, complex)
    for _ in range(1200):
        z = (rng.normal(size=n) + 1j * rng.normal(size=n)) / np.sqrt(2)
        a = a * (1 - (k + g) * dt / 2) + np.sqrt((k * W1 + g * W2) * dt) * z
    F = np.mean(abs(a) ** 2)
    assert cm.intake_of_heat(F, W1, k) == pytest.approx(cm.openness(k, g) * (W1 - W2), abs=0.06)


def test_a_body_in_the_open():
    """Second route: a round wave comes back changed by S; what is missing is burnt, what differs is thrown about."""
    for k, g in ((0.5, 0.5), (0.5, 0.1), (0.2, 1.0)):
        r = swing(k, g, 0.0, 0.0, lambda t: 1.0, 80 / (k + g))
        S = 1 - np.sqrt(k) * r.y[0, -1]
        for q in (0.7, 3.0):
            b, t = cm.in_the_open(q, k, g)
            assert b == pytest.approx(np.pi / q ** 2 * (1 - S ** 2), rel=1e-7)
            assert t == pytest.approx(np.pi / q ** 2 * (1 - S) ** 2, rel=1e-7)
            assert b <= np.pi / q ** 2 * (1 + 1e-12)
    b, t = cm.in_the_open(1.0, 0.5, 0.5)
    assert b == pytest.approx(t) == pytest.approx(np.pi)                         # lambda^2 / 4 pi, as much burnt as thrown about
