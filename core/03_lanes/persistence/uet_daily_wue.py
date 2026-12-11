"""Wave DW1 (layer 3 supply chain, share f2, leaf-to-ecosystem step 2): how much does the daily cycle lower the
water-use efficiency of PF1, for slow and for instant stomatal adjustment?

Question (author, 2026-12-11, in chat: "ต่อๆ" after the words-first note): plants take carbon only in light, the air is
driest in the afternoon, and some water leaves at night. Daily WUE = sum A / sum E weights the dry afternoon and the
night more than WUE at the 24-hour mean deficit, which PF1 and LA1 used.

Two field readings of how fast stomata follow the least-cost rule (the data, not this wave, must choose):
- SLOW (P-model, Stocker 2020): chi acclimates to daytime mean conditions over weeks; within a day chi is fixed at
  chi_opt(<D>_I), <D>_I the light-weighted deficit. Light-limited A(t) is proportional to I(t), g_s = A / (c_a (1-chi)),
  E = 1.6 g_s D(t), so daily WUE = c_a (1 - chi) / (1.6 <D>_I) exactly.
- FAST (instant least cost): chi(t) = chi_opt(D(t)) at every moment. With G* -> 0 this is c_i/c_a = g1/(g1 + sqrt(D)),
  the unified stomatal optimisation form of Medlyn et al. 2011 (from Cowan and Farquhar 1977), with g1 = xi; A(t) is
  proportional to I(t) m(chi(t)), m = (c_i - G*)/(c_i + 2 G*) (electron-transport-limited rate).
Night water loss: E_night = f_n * sum E_day with no carbon gain, so WUE falls by 1/(1 + f_n).

Result at the AI example climates (report()): the daily factor is 0.90 (humid) and 0.80 (dry) without night loss, and
0.81 and 0.73 with 10% night loss. SLOW and FAST differ by under 0.5%, so this step cannot tell the two readings apart
(the words-first guess of a factor-two difference was wrong): the light-weighted deficit does nearly all the work.

Reference: WUE at the 24-hour mean deficit with chi set there (what PF1 does when given a climatological D).

Shapes [AI choices, not data]: I(t) = sin(pi (t - 6)/12) from 6 to 18 h, zero at night;
D(t) = D24 (1 + a cos(2 pi (t - t_peak)/24)), t_peak = 14.5 h; temperature held fixed over the day (its cycle would
move K and G* a little, ignored). Nearest known theory: P-model acclimation versus Medlyn-type instantaneous
optimisation; diurnal WUE hysteresis. Not UET-distinct. What this does NOT fix: a, t_peak, f_n (position and species).
"""

from __future__ import annotations

from math import cos, pi, sin

import importlib

import numpy as np

ps = importlib.import_module("core.03_lanes.persistence.uet_plant_share")


def light(t: float) -> float:
    return max(0.0, sin(pi * (t - 6.0) / 12.0))


def deficit(t: float, D24: float, a: float, t_peak: float = 14.5) -> float:
    return D24 * (1.0 + a * cos(2.0 * pi * (t - t_peak) / 24.0))


def _grid(n: int) -> np.ndarray:
    """Daytime grid 6-18 h with n intervals (aligned with sunrise and sunset)."""
    return np.linspace(6.0, 18.0, n + 1)


def _trap(y: np.ndarray, x: np.ndarray) -> float:
    return float(np.sum(0.5 * (y[1:] + y[:-1]) * np.diff(x)))


def light_weighted_deficit(D24: float, a: float, t_peak: float = 14.5, n: int = 2000) -> float:
    t = _grid(n)
    I = np.array([light(v) for v in t])
    D = np.array([deficit(v, D24, a, t_peak) for v in t])
    return _trap(I * D, t) / _trap(I, t)


def m_light(chi: float, ca: float, T: float) -> float:
    ci, g = chi * ca, ps.gamma_star(T)
    return (ci - g) / (ci + 2.0 * g)


def daily_wue(mode: str, T: float, D24: float, a: float, ca: float, f_night: float = 0.0,
              t_peak: float = 14.5, n: int = 2000, **kw) -> float:
    """sum A / sum E over a day, mol C per mol water."""
    t = _grid(n)
    I = np.array([light(v) for v in t])
    D = np.array([deficit(v, D24, a, t_peak) for v in t])
    if mode == "slow":
        chi = np.full_like(t, ps.chi_opt(T, light_weighted_deficit(D24, a, t_peak, n), ca, **kw))
    elif mode == "fast":
        chi = np.array([ps.chi_opt(T, d, ca, **kw) for d in D])
    else:
        raise ValueError(mode)
    A = I * np.array([m_light(c, ca, T) for c in chi])
    E = 1.6 * A * D / (ca * (1.0 - chi))
    return _trap(A, t) / (_trap(E, t) * (1.0 + f_night))


def daily_factor(mode: str, T: float, D24: float, a: float, ca: float, f_night: float = 0.0, **kw) -> float:
    """Daily WUE over WUE at the 24-hour mean deficit."""
    return daily_wue(mode, T, D24, a, ca, f_night, **kw) / ps.wue_molar(T, D24, ca)


def report() -> dict:
    """AI example: 25 C, 400 ppm; humid D24 1 kPa a 0.3, dry D24 2 kPa a 0.6; night loss 0 and 0.1."""
    out = {}
    for name, (D24, a) in {"humid": (1000.0, 0.3), "dry": (2000.0, 0.6)}.items():
        out[f"Dlight_over_D24_{name}"] = light_weighted_deficit(D24, a) / D24
        for mode in ("slow", "fast"):
            out[f"factor_{mode}_{name}"] = daily_factor(mode, 25.0, D24, a, 40.0)
            out[f"factor_{mode}_{name}_night0.1"] = daily_factor(mode, 25.0, D24, a, 40.0, f_night=0.1)
    return out


if __name__ == "__main__":
    for k, v in report().items():
        print(f"{k}: {v:.4g}")
