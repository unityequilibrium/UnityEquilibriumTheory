"""Method checks for the blind seasonal BAM fit-error script (topic 0.10, PROPOSAL_BAM_SEASONAL_BLIND_2026-12-17.md).

(a) Identity at 20 random draws: the damped-cosine autocorrelation used in the fit is the exact autocorrelation of
    the stochastically forced damped oscillator, so fitting it recovers alpha mu = w^2 + b^2 = w0^2 to 1e-8.
(b) Season split: JJA and DJF segments are 92 and 90 days per year, never overlapping, over 45 years.
"""

from __future__ import annotations

import importlib.util
from pathlib import Path

import numpy as np
import pytest

pytestmark = pytest.mark.physics

_path = Path(__file__).resolve().parents[3] / "topics" / "0.10_Fluid_Dynamics_Chaos" / "Code" / "bam_seasonal_fit_error.py"
_spec = importlib.util.spec_from_file_location("bam_seasonal_fit_error", _path)
m = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(m)


@pytest.mark.parametrize("seed", range(20))
def test_fit_recovers_alpha_mu_from_exact_acf(seed):
    rng = np.random.default_rng(seed)
    b = rng.uniform(0.05, 0.3)
    w0sq = b * b + rng.uniform(0.01, 0.2)  # underdamped by construction (no skips: the CI runner counts a skip as incomplete)
    w = np.sqrt(w0sq - b * b)
    L = np.arange(31)
    acf = m.model(L, b, w)
    assert abs(m.fit_alpha_mu(acf) - w0sq) < 1e-8 * w0sq


def test_season_segments():
    jja = m.season_segments(2)
    djf = m.season_segments(0)
    assert len(jja) == m.YEARS
    assert all(len(s) == 92 for s in jja)
    assert sum(len(s) for s in djf) == 90 * m.YEARS
    assert not set(np.concatenate(jja)) & set(np.concatenate(djf))
