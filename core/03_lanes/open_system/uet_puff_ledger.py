"""Wave H7 (topic 0.10): why pipe flow turns turbulent near Re 2000, read as births and deaths of stores.

Question: a turbulent puff in a pipe is a store of eddy energy fed from the mean flow (H2, H4). It can die
(relaminarise) or split (give birth to a second puff). Where do births outweigh deaths, and what does layer 3
(C_L3_ONE_STORE: stores are born, burn and die) add to the field's answer?

Field answer (Avila et al. 2011, Science 333, 192; read in full, PDF kept outside the repo, sha256
060f9b94...0408874): both processes are memoryless; their mean times are superexponential in Re,
    splitting  tau_s = exp(exp(-0.003115 Re + 9.161)),  decay  tau_d = exp(exp(0.005556 Re - 8.499))
(times in D/U; fits to experiment and DNS, not derived), crossing at Re = 2040 +- 10. The rates are NOT given by
the parent action or by UET: they come from Navier-Stokes simulation and experiment. This wave only reads them.

[AI derivation; core/05_tests/physics/test_puff_ledger.py]
1. Mean field: each puff splits at rate b = 1/tau_s and dies at rate d = 1/tau_d, so N(t) = N0 exp((b - d) t).
   Births outweigh deaths above the crossing Re_x (b = d).
2. One puff alone is a linear birth-death process: its line dies out with probability min(1, d/b)
   (embedded random walk, gambler's ruin); checked against Monte Carlo.
3. Spatial correction (field, Avila 2011 and Hinrichsen 2000): in a 1D contact process (directed percolation) the
   active phase survives only when b/d exceeds about 3.298 [recall]; with superexponential rates this moves the
   critical point by only a few Re above Re_x.
4. Energy: at the same flux a turbulent pipe burns f_turb/f_lam times the laminar power (H2 ledger:
   all input is burnt at steady state); with Blasius f = 0.3164 Re^(-1/4) (fit for Re about 4e3-1e5,
   extrapolated here) against 64/Re this is about 1.5 at Re_x. So the transition costs more burning per unit flow.

Layer-3 reading (AI interpretation): a puff is a store whose existence depends on a net birth rate; the
transition is the point where stores of the turbulent kind persist (C_L3_ONE_STORE persistence language),
and they persist while burning more for the same throughput. Not UET-distinct: the numbers are the field's.
"""

from __future__ import annotations

import math

import numpy as np
from scipy.optimize import brentq

SPLIT_A, SPLIT_B = -0.003115, 9.161  # Avila 2011 fit
DECAY_A, DECAY_B = 0.005556, -8.499  # Avila 2011 fit
DP_RATIO_1D = 3.29785  # 1D contact process critical rate ratio [recall: Dickman; Hinrichsen 2000]


def tau_split(Re):
    return np.exp(np.exp(SPLIT_A * np.asarray(Re, float) + SPLIT_B))


def tau_decay(Re):
    return np.exp(np.exp(DECAY_A * np.asarray(Re, float) + DECAY_B))


def log_rate_ratio(Re):
    """ln(b/d) = ln tau_d - ln tau_s."""
    return float(np.exp(DECAY_A * Re + DECAY_B) - np.exp(SPLIT_A * Re + SPLIT_B))


def net_rate(Re):
    return float(1.0 / tau_split(Re) - 1.0 / tau_decay(Re))


def crossing_re(ratio=1.0):
    """Re where b/d equals the given ratio (1 = balance; DP_RATIO_1D = contact-process threshold)."""
    return brentq(lambda r: log_rate_ratio(r) - math.log(ratio), 1500.0, 3000.0, xtol=1e-10)


def extinction_probability(b, d):
    return min(1.0, d / b)


def extinction_before(b, d, M):
    """Gambler's ruin: probability one puff's line reaches 0 before M puffs."""
    r = d / b
    if abs(r - 1.0) < 1e-14:
        return 1.0 - 1.0 / M
    return (r - r**M) / (1.0 - r**M)


def simulate_extinction(b, d, M, trials, seed=0):
    """Monte Carlo of the embedded walk: up with probability b/(b+d)."""
    rng = np.random.default_rng(seed)
    n = np.ones(trials, dtype=int)
    alive = np.ones(trials, dtype=bool)
    p = b / (b + d)
    while alive.any():
        step = np.where(rng.random(alive.sum()) < p, 1, -1)
        n[alive] += step
        alive = (n > 0) & (n < M)
    return float(np.mean(n == 0))


def f_laminar(Re):
    return 64.0 / Re


def f_blasius(Re):
    return 0.3164 * Re ** -0.25


def burn_ratio(Re):
    """Turbulent over laminar burn at equal flux (H2: steady burn = Delta P Q, Delta P proportional to f)."""
    return f_blasius(Re) / f_laminar(Re)


def report() -> dict:
    rx = crossing_re()
    return {"Re_cross": rx, "Re_dp": crossing_re(DP_RATIO_1D), "tau_at_cross": float(tau_split(rx)),
            "ratio_plus10": math.exp(log_rate_ratio(rx + 10.0)), "burn_ratio_at_cross": burn_ratio(rx)}


if __name__ == "__main__":  # pragma: no cover
    print(report())
