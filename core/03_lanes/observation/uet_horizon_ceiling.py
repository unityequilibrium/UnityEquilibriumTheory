"""Wave CE1: the author's horizon as a ceiling, not an engine - which dark-energy histories does it allow?

Question (topic 0.26, page R14; author chose "separate roles" in chat 2026-12-03): the expansion is
driven by the usual Friedmann equation (the first law holds at the apparent horizon, Basari, Krishna
and Mathew 2022, 2209.00304), and the edge of what can be seen (future event horizon R_E, author's
choice 2026-12-02) only sets a ceiling. HC1's two principles, read as inequalities:

  no overfill: vacuum energy inside the R_E sphere <= mass of a black hole of radius R_E
               (Cohen, Kaplan, Nelson 1999 with Li's factor, as in HC1):  f = Omega_de (H R_E)^2 <= 1
  no shrink:   the area of R_E never falls:  dR_E/dt = H R_E - 1 >= 0  <=>  H R_E >= 1

Which (w0, wa) histories of dark energy (Chevallier-Polarski-Linder, w = w0 + wa (1 - a) for a <= 1)
pass both, at all past and future times? The DESI DR2 fits favour w0 > -1, wa < 0, i.e. w < -1 in the
past (AI recall, data not opened).

Derivation [AI derivation]
1. Flat universe, H0 = 1, c = 1: E^2(N) = Omega_r e^-4N + Omega_m e^-3N + Omega_de rho(N), N = ln a.
2. Comoving event horizon chi(N) = int_N^inf e^-N'/E dN' (conformal time still to come);
   physical R_E = e^N chi, and dR_E/dt = H R_E - 1 (differentiate; HC1 step 1).
3. Constant w with dark energy alone: E ~ e^{-3(1+w)N/2}, so H R_E = -2/(1 + 3w) for w < -1/3
   (no horizon for w >= -1/3). Then f = (H R_E)^2: w > -1 overfills (f > 1), w < -1 shrinks
   (H R_E < 1), only w = -1 passes both - HC1's c = 1 seen from the dark-energy side.
4. The horizon depends on the whole future, which data never see. CPL says nothing about a > 1, so
   the future is an explicit AI choice, scanned here:
     'cpl'    CPL continued (wa < 0 makes w -> +inf, matter takes over, no event horizon at all);
     'freeze' w = w0 for a > 1;
     'relax'  w = -1 + (w0 + 1) a^-k for a > 1 (continuous at a = 1, tends to -1);
     'lambda' w = -1 for a > 1 (the k -> infinity end of 'relax').
   With no event horizon (R_E infinite) any nonzero vacuum energy overfills: f = infinity.

Nearest known theory: the Cohen-Kaplan-Nelson bound and holographic dark energy (Li 2004) as bounds;
event-horizon area theorems (Davies 1988, AI recall). Not UET-distinct in form: the inequalities are
HC1's; what is new is applying them to general w(a) histories with the Friedmann dynamics kept.
What it does NOT fix: the future history (AI choice above); Omega_m (0.31), Omega_r (9.1e-5) are
illustrative, not fitted; which energy the bound counts (vacuum only, AI choice carried from HC1).

Results (numbers in docs/standard/results/R_CE1_HORIZON_CEILING.json)
    a. LambdaCDM passes both: H0 R_E = 1.147, fill 0.907 today, both reach 1 only as a -> infinity.
    b. Any constant w != -1 for ever fails: w = -0.9 overfills (f -> 1.38), w = -1.1 shrinks the area
       (H R_E -> 0.87). CPL continued with wa < 0 has no event horizon at all, so it overfills.
       The ceiling therefore demands that the future becomes Lambda.
    c. A temporary phantom phase is allowed: w0 = -1.2 with w = -1 from today passes; the area shrinks
       only if the phantom lingers (relaxing as a^-k: k = 1 gives H R_E 0.941, k = 2.5 gives 0.9994,
       k = 3 stays at 1).
    d. The past verdict is set by today's horizon, which depends on the unseen future. For the DESI-like
       point w0 = -0.75, wa = -0.8 (AI recall) the past fills to 2.35 (w frozen at w0), 1.11 (k = 3),
       1.05 (k = 5), 0.997 (k = 10), 0.94 (w = -1 from today): it fails or passes by the AI's future choice.
    e. With w = -1 from today, the past overfills only for w0 above -0.771 (wa = 0), -0.649 (wa = -0.8),
       -0.565 (wa = -1.6).
    So the author's horizon as a ceiling allows a DESI-like past only if dark energy becomes Lambda soon
    after today; it cannot judge the past from past data alone. Not UET-distinct.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from scipy.integrate import solve_ivp

OM = 0.31
OR = 9.1e-5
TOL = 1e-9  # numerical tolerance on the two inequalities (LambdaCDM reaches 1 only asymptotically)


@dataclass(frozen=True)
class Model:
    w0: float
    wa: float
    future: str = "relax"  # 'cpl', 'freeze', 'relax', 'lambda'
    k: float = 3.0
    om: float = OM
    orad: float = OR

    @property
    def ode(self) -> float:
        return 1.0 - self.om - self.orad

    def w(self, N: float) -> float:
        a = np.exp(N)
        if N <= 0.0 or self.future == "cpl":
            return self.w0 + self.wa * (1.0 - a)
        if self.future == "freeze":
            return self.w0
        if self.future == "lambda":
            return -1.0
        return -1.0 + (self.w0 + 1.0) * a ** (-self.k)

    def ln_rho(self, N):
        """ln(rho_de/rho_de0)."""
        N = np.asarray(N, dtype=float)
        past = -3.0 * ((1.0 + self.w0 + self.wa) * N + self.wa * (1.0 - np.exp(N)))
        if self.future == "cpl":
            return past
        if self.future == "freeze":
            fut = -3.0 * (1.0 + self.w0) * N
        elif self.future == "lambda":
            fut = 0.0 * N
        else:
            fut = -3.0 * (self.w0 + 1.0) * (1.0 - np.exp(-self.k * N)) / self.k
        return np.where(N <= 0.0, past, fut)

    def E2(self, N):
        N = np.asarray(N, dtype=float)
        return self.orad * np.exp(-4 * N) + self.om * np.exp(-3 * N) + self.ode * np.exp(self.ln_rho(N))

    def E(self, N):
        return np.sqrt(self.E2(N))

    def omega_de(self, N):
        return self.ode * np.exp(self.ln_rho(N)) / self.E2(N)


@dataclass
class Horizon:
    exists: bool
    N: np.ndarray
    chi: np.ndarray
    sol: object = None  # dense solution: chi at any N in range via sol(N)[0]


def horizon(m: Model, n_lo: float = -8.0, n_cut: float = 40.0, rtol: float = 1e-11) -> Horizon:
    """Comoving event horizon chi(N) on [n_lo, n_cut - 5], with the tail beyond n_cut taken as a power law."""
    h = 1e-3
    lnI = lambda N: -N - 0.5 * np.log(m.E2(N))  # ln of integrand e^-N/E
    beta = -(lnI(n_cut + h) - lnI(n_cut - h)) / (2 * h)  # integrand ~ e^{-beta N} at the cut
    if not np.isfinite(beta) or beta <= 1e-6:
        return Horizon(False, np.array([]), np.array([]))
    tail = float(np.exp(lnI(n_cut)) / beta)
    sol = solve_ivp(lambda N, y: [-np.exp(lnI(N))], [n_cut, n_lo], [tail], method="DOP853",
                    rtol=rtol, atol=1e-300, dense_output=True)
    N = np.linspace(n_lo, n_cut - 5.0, 4001)
    return Horizon(True, N, sol.sol(N)[0], sol.sol)


def ceiling(m: Model, **kw) -> dict:
    """H R_E and fill f = Omega_de (H R_E)^2 along the history; extremes split into past (a <= 1) and future."""
    hz = horizon(m, **kw)
    if not hz.exists:
        return {"horizon": False, "pass": False}
    HR = m.E(hz.N) * np.exp(hz.N) * hz.chi
    f = m.omega_de(hz.N) * HR**2
    past, fut = hz.N <= 0.0, hz.N > 0.0
    chi0 = float(hz.sol(0.0)[0])  # exactly at N = 0 (not the nearest grid point)
    HR0 = float(m.E(0.0)) * chi0
    out = {
        "horizon": True,
        "HR_today": HR0,
        "fill_today": float(m.omega_de(0.0)) * HR0**2,
        "min_HR_past": min(float(HR[past].min()), HR0),
        "max_fill_past": max(float(f[past].max()), float(m.omega_de(0.0)) * HR0**2),
        "min_HR_future": float(HR[fut].min()),
        "max_fill_future": float(f[fut].max()),
        "N": hz.N, "HR": HR, "fill": f,
    }
    out["pass_past"] = out["min_HR_past"] >= 1.0 - TOL and out["max_fill_past"] <= 1.0 + TOL
    out["pass_future"] = out["min_HR_future"] >= 1.0 - TOL and out["max_fill_future"] <= 1.0 + TOL
    out["pass"] = out["pass_past"] and out["pass_future"]
    return out


def hr_constant_w(w: float) -> float:
    """H R_E for dark energy alone with constant w < -1/3 (step 3)."""
    return -2.0 / (1.0 + 3.0 * w)


def scan(w0s, was, future: str = "relax", k: float = 3.0):
    rows = []
    for w0 in w0s:
        for wa in was:
            c = ceiling(Model(w0, wa, future, k))
            rows.append((w0, wa, c))
    return rows


def w0_max_lambda_future(wa: float) -> float:
    """Largest w0 whose past does not overfill when w = -1 from today on ('lambda' future)."""
    from scipy.optimize import brentq

    return brentq(lambda w0: ceiling(Model(w0, wa, "lambda"))["max_fill_past"] - 1.0, -1.0, -0.4, xtol=1e-6)


def report() -> None:
    lcdm = ceiling(Model(-1.0, 0.0, "lambda"))
    print(f"LambdaCDM: H0 R_E = {lcdm['HR_today']:.4f}, fill today = {lcdm['fill_today']:.4f}")
    for w in (-0.9, -1.1):
        c = ceiling(Model(w, 0.0, "freeze"))
        print(f"constant w = {w}: fill max {max(c['max_fill_past'], c['max_fill_future']):.3f}, "
              f"min H R_E {min(c['min_HR_past'], c['min_HR_future']):.3f} (DE-only limit {hr_constant_w(w):.4f})")
    print("CPL continued, wa = -0.8: event horizon exists:", ceiling(Model(-0.75, -0.8, "cpl"))["horizon"])
    print("DESI-like point w0 = -0.75, wa = -0.8 (AI recall), by future choice:")
    for fut, k in [("freeze", 0), ("relax", 1), ("relax", 3), ("relax", 5), ("relax", 10), ("lambda", 0)]:
        c = ceiling(Model(-0.75, -0.8, fut, k))
        print(f"  {fut:6s} k={k:<3} fill today {c['fill_today']:.4f} max past {c['max_fill_past']:.4f} "
              f"min H R_E {min(c['min_HR_past'], c['min_HR_future']):.6f} pass {c['pass']}")
    print("phantom w0 = -1.2, wa = 0, relaxing as a^-k: min future H R_E")
    for k in (1.0, 2.0, 2.5, 3.0):
        print(f"  k = {k}: {ceiling(Model(-1.2, 0.0, 'relax', k))['min_HR_future']:.6f}")
    for wa in (-1.6, -0.8, 0.0):
        print(f"lambda future: w0_max(wa = {wa}) = {w0_max_lambda_future(wa):.3f}")


if __name__ == "__main__":
    report()
