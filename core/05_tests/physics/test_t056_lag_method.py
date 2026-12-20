"""Method tests for the T056 script on synthetic data (no ERA5 needed)."""

import importlib

import numpy as np
import pytest

pytestmark = pytest.mark.physics

t = importlib.import_module("docs.core.03_lanes.persistence.t056_era5_bam_lag")
sw8 = importlib.import_module("docs.core.03_lanes.persistence.uet_damping_split_lag")


def simulate_pair(gamma, delta, a, c, years, seed, dt=0.1):
    """Euler-Maruyama of the SW8 pair, daily means; noise on the heat flux only."""
    rng = np.random.default_rng(seed)
    n_day = 365 * years
    sub = int(round(1 / dt))
    b = F = 0.0
    gb, gF = np.empty(n_day), np.empty(n_day)
    for d in range(n_day):
        sb = sF = 0.0
        noise = rng.standard_normal(sub) * np.sqrt(dt)
        for k in range(sub):
            b, F = b + (-gamma * b - c * F) * dt, F + (a * b - delta * F) * dt + noise[k]
            sb += b
            sF += F
        gb[d], gF[d] = sb / sub, sF / sub
    return gb, gF


@pytest.mark.parametrize("which", [0, 1])
def test_recovers_the_model_lag_from_45_synthetic_years(which):
    p = sw8.placements(0.05, 0.25, 40.0)[which]
    A = sw8.drift(*p)
    expected = sw8.peak_lag(A, sw8.stationary_cov(A), 2 * np.pi / np.sqrt(0.05))[0]
    g, h = simulate_pair(*p, years=45, seed=5600 + which)
    lag, rmax, err = t.lag_with_uncertainty(np.split(g, 45), np.split(h, 45), n_boot=200)
    assert abs(lag - expected) < max(3 * err, 0.5)
    assert rmax > 0


def test_heat_flux_sign_is_poleward_positive():
    # Southward wind (v < 0) carrying warm air (T* > 0) in the south is poleward flux: index must be positive.
    lat = np.array([-45.0, -50.0, -55.0])
    lon = np.linspace(0, 357.5, 144)
    wave = np.cos(np.radians(3 * lon))
    T = 270 + np.broadcast_to(wave, (2, 3, 144))
    v = -np.broadcast_to(wave, (2, 3, 144))
    assert np.all(t.heat_flux_index(v, T, lat) > 0)


def test_gradient_index_sign_and_weights():
    lat = np.array([-30.0, -35.0, -40.0, -50.0, -55.0, -60.0])
    T = np.broadcast_to((290 + 0.5 * (lat + 60))[None, :, None], (1, 6, 8))
    g = t.gradient_index(T, lat)[0]
    w1, w2 = np.cos(np.radians(lat[:3])), np.cos(np.radians(lat[3:]))
    ref = np.sum(T[0, :3, 0] * w1) / w1.sum() - np.sum(T[0, 3:, 0] * w2) / w2.sum()
    assert g > 0 and abs(g - ref) < 1e-12


def test_anomalies_remove_cycle_and_trend_exactly():
    n = 365 * 6
    doy = np.arange(n) % 365
    x = 3 + 0.002 * np.arange(n) + 2 * np.cos(2 * np.pi * doy / 365.25) + 0.5 * np.sin(4 * np.pi * doy / 365.25)
    assert np.max(np.abs(t.anomalies(x, doy.astype(float)))) < 1e-9


def test_verdict_bands():
    assert t.verdict(5.0, 0.5, 0.3) == "PASS"
    assert t.verdict(12.0, 0.5, 0.3) == "FAIL"
    assert t.verdict(7.5, 0.5, 0.3) == "INCONCLUSIVE"
    assert t.verdict(5.0, 1.5, 0.3) == "INCONCLUSIVE"
    assert t.verdict(5.0, 0.5, -0.1) == "INCONCLUSIVE"


def test_multi_year_file_cut_equals_single_year_files():
    # Amendment 2026-12-20: a 3-year file must give the same daily series as three 1-year files.
    rng = np.random.default_rng(7)
    times = np.arange(np.datetime64("1983-01-01T00"), np.datetime64("1986-01-01T00"), np.timedelta64(6, "h"))
    g6, h6 = rng.normal(size=times.size), rng.normal(size=times.size)
    joint = t.daily_by_year(g6, h6, times)
    assert len(joint) == 3
    for k, y in enumerate((1983, 1984, 1985)):
        m = times.astype("datetime64[Y]") == np.datetime64(str(y), "Y")
        (g1, h1, d1), = t.daily_by_year(g6[m], h6[m], times[m])
        np.testing.assert_allclose(joint[k][0], g1, rtol=0, atol=1e-14)
        np.testing.assert_allclose(joint[k][1], h1, rtol=0, atol=1e-14)
        np.testing.assert_array_equal(joint[k][2], d1)
        assert joint[k][0].size == (366 if y == 1984 else 365)
        np.testing.assert_allclose(joint[k][0][0], g6[m][:4].mean(), rtol=1e-12)
