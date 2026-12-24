"""Method-error estimate for the blind seasonal BAM test (no real data; synthetic only).

Brief: topics/0.10_Fluid_Dynamics_Chaos/Doc/PROPOSAL_BAM_SEASONAL_BLIND_2026-12-17.md (step 3).
Question: with about 45 years of daily data, how well can the BAM natural frequency squared (alpha mu) be
fitted separately for JJA and DJF, and can a winter/summer ratio of 1.5 or 2 be told apart from 1?

Synthetic truth: a stochastically forced damped oscillator x'' + 2 beta x' + w0^2 x = noise, the field's BAM
form (Thompson and Barnes 2014; Moon et al. 2021), with beta = 0.136 per day (TB's r = 4 d and Moon's
1/gamma = 45 d: 2 beta = 1/r + gamma) and an annual-mean w0^2 = 0.05 per day^2. w0^2 changes as a step
between seasons: winter (JJA) = 0.05 sqrt(ratio), summer (DJF) = 0.05/sqrt(ratio), equinox seasons 0.05.
The real atmosphere changes smoothly and its damping may change too; this is the simplest case.

Fit method (fixed here, before any real data, and to be used unchanged on the data): remove each season
segment's mean; pool the lag autocorrelation over all segments of one season using only pairs inside a
segment; fit rho(L) = exp(-b L) (cos(w L) + (b/w) sin(w L)) on lags 0-30 days; alpha mu = w^2 + b^2.

Usage: python topics/0.10_Fluid_Dynamics_Chaos/Code/bam_seasonal_fit_error.py   (seeded, about a minute)
Written by Claude Opus 5.5.
"""

from __future__ import annotations

import json

import numpy as np
from scipy.optimize import curve_fit

YEARS, DT, SUB = 45, 0.1, 10          # 45 years, 0.1-day steps, daily sampling
BETA, W0SQ = 0.136, 0.05
MONTH = np.repeat(np.arange(12), [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31])
SEAS = np.where(np.isin(MONTH, [11, 0, 1]), 0, np.where(np.isin(MONTH, [5, 6, 7]), 2, 1))  # 0 DJF, 2 JJA, 1 other


def simulate(n_real, ratio, rng):
    days = YEARS * 365
    w2 = np.where(SEAS == 2, W0SQ * np.sqrt(ratio), np.where(SEAS == 0, W0SQ / np.sqrt(ratio), W0SQ))
    w2 = np.tile(w2, YEARS)
    x = np.zeros(n_real); v = np.zeros(n_real)
    out = np.empty((days, n_real))
    for _ in range(400 * SUB):  # spin-up
        v += (-2 * BETA * v - W0SQ * x) * DT + np.sqrt(DT) * rng.standard_normal(n_real)
        x += v * DT
    for d in range(days):
        for _ in range(SUB):
            v += (-2 * BETA * v - w2[d] * x) * DT + np.sqrt(DT) * rng.standard_normal(n_real)
            x += v * DT
        out[d] = x
    return out


def season_segments(season):
    mask = np.tile(SEAS == season, YEARS)
    idx = np.nonzero(mask)[0]
    breaks = np.nonzero(np.diff(idx) > 1)[0] + 1
    return np.split(idx, breaks)


def pooled_acf(series, segments, maxlag=30):
    num = np.zeros(maxlag + 1); cnt = np.zeros(maxlag + 1)
    for s in segments:
        y = series[s] - series[s].mean()
        for L in range(maxlag + 1):
            if len(y) > L:
                num[L] += np.dot(y[: len(y) - L], y[L:]); cnt[L] += len(y) - L
    c = num / cnt
    return c / c[0]


def model(L, b, w):
    return np.exp(-b * L) * (np.cos(w * L) + (b / w) * np.sin(w * L))


def fit_alpha_mu(acf):
    L = np.arange(len(acf))
    (b, w), _ = curve_fit(model, L, acf, p0=(0.1, 0.2), bounds=([1e-4, 1e-3], [2.0, 2.0]))
    return w * w + b * b


def main(n_real=200, seed=20261217):
    rng = np.random.default_rng(seed)
    segs = {s: season_segments(s) for s in (0, 2)}
    report = {}
    for ratio in (1.0, 1.5, 2.0):
        X = simulate(n_real, ratio, rng)
        est = []
        for r in range(n_real):
            a_s = fit_alpha_mu(pooled_acf(X[:, r], segs[0]))
            a_w = fit_alpha_mu(pooled_acf(X[:, r], segs[2]))
            est.append((a_w, a_s, a_w / a_s))
        est = np.array(est)
        lr = np.log(est[:, 2])
        report[str(ratio)] = {
            "true_winter": W0SQ * np.sqrt(ratio), "true_summer": W0SQ / np.sqrt(ratio),
            "median_winter": float(np.median(est[:, 0])), "median_summer": float(np.median(est[:, 1])),
            "median_ratio": float(np.exp(np.median(lr))), "sd_log_ratio": float(np.std(lr)),
            "ratio_5_95": [float(np.exp(np.percentile(lr, 5))), float(np.exp(np.percentile(lr, 95)))],
        }
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
