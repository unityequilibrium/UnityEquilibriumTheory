"""T056: the BAM lag between gradient and heat flux from ERA5, against the two damping placements (SW8).

Brief: core/03_lanes/persistence/PROPOSAL_SW8_BAM_LAG_2026-12-18.md (criteria) and its T056 addendum
(method, fixed before any ERA5 file is downloaded). Same criteria as T055; the data source differs.

Method (all AI choices, fixed before download):
- ERA5 6-hourly temperature T and northward wind v at 850 hPa, 20-70 S, all longitudes, 2.5 deg grid,
  1979-2023 (reanalysis-era5-pressure-levels, Copernicus CDS).
- Gradient index g(t): daily mean of the cos(lat)-weighted zonal-mean T over 30-40 S minus over 50-60 S.
- Heat-flux index h(t): daily mean of the cos(lat)-weighted mean over 40-60 S of -[v* T*], where * is the
  deviation from the zonal mean at each time; the minus sign makes poleward (southward) flux positive.
- Anomalies: remove a 4-harmonic mean annual cycle and a linear trend from each index.
- Lag: the tau in -30..30 days at which corr(g(t), h(t + tau)) is largest, refined by a parabola through
  the daily maximum. Uncertainty: half-width of the 5-95 percent range of the lag over 1000 resamples of
  whole years (seed 56).
- Verdict as T055: PASS 3.7-6.9 d, FAIL 8.5-17.7 d, INCONCLUSIVE otherwise or if the uncertainty exceeds 1 d
  or the peak correlation is not positive.

The script refuses to run unless docs/standard/tests/T056.json has status APPROVED, and it checks every raw
file's sha256 against the list in the registered request file. Raw files may hold one or several years
(amendment 2026-12-20); the loader cuts them into calendar years before the bootstrap.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
CARD = ROOT / "docs/standard/tests/T056.json"
MANIFEST = ROOT / "docs/standard/data_manifest.json"
STORE_RANGE = (3.7, 6.9)
FIELD_RANGE = (8.5, 17.7)
MAX_LAG = 30
N_BOOT = 1000
SEED = 56


def band_mean(field, lat, lo, hi):
    """cos(lat)-weighted mean over latitudes with lo <= |lat| <= hi; field[..., lat]."""
    sel = (np.abs(lat) >= lo) & (np.abs(lat) <= hi)
    w = np.cos(np.radians(lat[sel]))
    return np.tensordot(field[..., sel], w, axes=([-1], [0])) / w.sum()


def gradient_index(T, lat):
    """T[time, lat, lon] -> zonal-mean T over 30-40 S minus 50-60 S."""
    zm = T.mean(axis=-1)
    return band_mean(zm, lat, 30, 40) - band_mean(zm, lat, 50, 60)


def heat_flux_index(v, T, lat):
    """v, T [time, lat, lon] -> -[v* T*] averaged over 40-60 S (poleward positive in the south)."""
    vs = v - v.mean(axis=-1, keepdims=True)
    Ts = T - T.mean(axis=-1, keepdims=True)
    return band_mean(-(vs * Ts).mean(axis=-1), lat, 40, 60)


def anomalies(x, day_of_year):
    """Remove a 4-harmonic annual cycle and a linear trend by one least-squares fit."""
    t = np.arange(len(x), dtype=float)
    cols = [np.ones_like(t), t / len(t)]
    for k in range(1, 5):
        ph = 2 * np.pi * k * day_of_year / 365.25
        cols += [np.cos(ph), np.sin(ph)]
    X = np.column_stack(cols)
    coef, *_ = np.linalg.lstsq(X, x, rcond=None)
    return x - X @ coef


def lag_corr(g, h, max_lag=MAX_LAG):
    lags = np.arange(-max_lag, max_lag + 1)
    g = (g - g.mean()) / g.std()
    h = (h - h.mean()) / h.std()
    n = len(g)
    r = np.array([np.mean(g[max(0, -L):n - max(0, L)] * h[max(0, L):n - max(0, -L)]) for L in lags])
    return lags, r


def peak(lags, r):
    i = int(np.argmax(r))
    if 0 < i < len(r) - 1:
        y0, y1, y2 = r[i - 1], r[i], r[i + 1]
        den = y0 - 2 * y1 + y2
        return lags[i] + (0.5 * (y0 - y2) / den if den != 0 else 0.0), r[i]
    return float(lags[i]), r[i]


def lag_with_uncertainty(g_years, h_years, n_boot=N_BOOT, seed=SEED):
    """g_years, h_years: lists of per-year anomaly arrays. Lag of the joined series and year-bootstrap error."""
    lag, rmax = peak(*lag_corr(np.concatenate(g_years), np.concatenate(h_years)))
    rng = np.random.default_rng(seed)
    n = len(g_years)
    boot = []
    for _ in range(n_boot):
        idx = rng.integers(0, n, n)
        boot.append(peak(*lag_corr(np.concatenate([g_years[i] for i in idx]),
                                   np.concatenate([h_years[i] for i in idx])))[0])
    lo, hi = np.percentile(boot, [5, 95])
    return lag, rmax, 0.5 * (hi - lo)


def verdict(lag, err, rmax):
    if err > 1.0 or rmax <= 0:
        return "INCONCLUSIVE"
    if STORE_RANGE[0] <= lag <= STORE_RANGE[1]:
        return "PASS"
    if FIELD_RANGE[0] <= lag <= FIELD_RANGE[1]:
        return "FAIL"
    return "INCONCLUSIVE"


def _raw_files():
    entry = next(e for e in json.loads(MANIFEST.read_text(encoding="utf-8"))["entries"]
                 if e["data_id"] == "ERA5_BAM_850_REQUEST")
    req_path = ROOT / entry["path"]
    if hashlib.sha256(req_path.read_bytes()).hexdigest() != entry["sha256"]:
        raise SystemExit("ERA5_BAM_850_REQUEST: sha256 mismatch")
    req = json.loads(req_path.read_text(encoding="utf-8"))
    files = req.get("files", [])
    if not files:
        raise SystemExit("no ERA5 files registered yet")
    out = []
    for f in files:
        p = ROOT / f["path"]
        if hashlib.sha256(p.read_bytes()).hexdigest() != f["sha256"]:
            raise SystemExit(f"{f['path']}: sha256 mismatch")
        out.append(p)
    return out


def daily_by_year(g6, h6, times):
    """Daily means of the 6-hourly indices, cut into calendar years: [(g, h, day_of_year), ...].

    Amendment 2026-12-20: CDS queue limits made one request per year take days, so later files hold
    up to 5 years each. Cutting by calendar year here keeps the whole-year bootstrap unit unchanged.
    """
    days = np.asarray(times, dtype="datetime64[D]")
    yrs = days.astype("datetime64[Y]")
    out = []
    for y in np.unique(yrs):
        m = yrs == y
        ud, inv = np.unique(days[m], return_inverse=True)
        n = np.bincount(inv)
        out.append((np.bincount(inv, g6[m]) / n, np.bincount(inv, h6[m]) / n,
                    (ud - y.astype("datetime64[D]")).astype(int).astype(float)))
    return out


def _load_file(path):
    import xarray as xr  # local import: only the run needs it

    ds = xr.open_dataset(path)
    lat = ds["latitude"].values
    T = ds["t"].squeeze().values
    v = ds["v"].squeeze().values
    times = ds["valid_time"].values if "valid_time" in ds else ds["time"].values
    return daily_by_year(gradient_index(T, lat), heat_flux_index(v, T, lat), times)


def main():
    if json.loads(CARD.read_text(encoding="utf-8")).get("status") != "APPROVED":
        raise SystemExit("T056 is not approved; refusing to run")
    years = [y for p in _raw_files() for y in _load_file(p)]
    g_all = anomalies(np.concatenate([y[0] for y in years]), np.concatenate([y[2] for y in years]))
    h_all = anomalies(np.concatenate([y[1] for y in years]), np.concatenate([y[2] for y in years]))
    cuts = np.cumsum([len(y[0]) for y in years])[:-1]
    lag, rmax, err = lag_with_uncertainty(np.split(g_all, cuts), np.split(h_all, cuts))
    print(json.dumps({"lag_day": lag, "peak_corr": rmax, "uncertainty_day": err,
                      "outcome": verdict(lag, err, rmax)}, indent=2))


if __name__ == "__main__":
    main()
