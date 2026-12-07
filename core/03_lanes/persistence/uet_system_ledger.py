"""Wave SL1 (topic 0.2): does the hole make the whole system last longer, and who pays?

Question (author 2026-12-07: "นิยามการอยู่รอด", chose "แบบ ง ทั้งระบบ", then "คำนวณเลย"). The author's picture: the
hole "scrapes space" (CV1: carves cavities) and sacrifices so that the others do not burn themselves out. Survival
is the lifetime of the whole system - hole, hot gas and stars as stores under one law - with a separate account for
each member: who pays, who gains. The layer-3 lifetime is tau = F / P (store over burn).
Field: feedback stops cooling flows from turning core gas into stars at the classical rate (Croton et al. 2006;
Bower et al. 2006; McNamara & Nulsen 2007; residual star formation of a few per cent, O'Dea et al. 2008 [recall]).
Not UET-distinct; new here is only the whole-system ledger in the one store law. Mapping (stores): AI.

Stores [AI derivation; AI choices marked], units: hot gas mass M_h0 = 1, energy in M_h0 c^2, time in Gyr:
hot gas (mass M_h, enthalpy e_th = 5/2 kT / mu m_p c^2 = 1.8e-5 at 4 keV, nuclear fuel eps_f + eps_s per mass);
young stars (eps_f = 7e-4 released over tau_f = 0.1 Gyr: light per star-formation rate of ~4e43 erg/s per Msun/yr,
Kennicutt 1998 [recall]); long-lived stars (eps_s = 1e-3 over tau_s = 10 Gyr, AI choices, scanned); hole spin store
(2.9e-3: hole 1e-2 of the gas mass at 0.29 M c^2, scanned 0-8.7e-3); accretion at eta = 0.1 once the spin is gone.
Each store moves by the OS1 flow (inflow - burn - draw).
- Without feedback the gas cools at M_h / t_dep (t_dep = 0.1-1 Gyr: 100-1000 Msun/yr for 1e11 Msun) into stars.
- With feedback (the HL1/CV1 loop held steady) only s = 1-10 % of that forms stars; the hole replaces the heat the gas
  radiates, e_th (1 - s) per cooling mass, from spin, then from accretion (it eats k = e_th (1 - s)/(eta + e_th)).
Results [checked in core/05_tests/physics/test_system_ledger.py]
1. Energy ledger: stores + radiated - rest energy the hole converts is constant (identity).
2. Closed forms: with spin, M_h = e^(-s t / t_dep) and the hole spends e_th (1 - s)/s per gas rest energy over the
   gas's life (1.6e-4 to 1.8e-3 for s = 0.1-0.01: 0.1 to 1 times all the gas's nuclear fuel, 1.7e-3).
3. Fuel (gas and stars) half-life: 1.7-3.1 Gyr without feedback, 3.1-76 Gyr with it: 1.8-25 times longer
   (t_dep = 0.1-1 Gyr, s = 0.01-0.1; 6.4 at t_dep = 0.3, s = 0.03; 3.3-16 over the scanned eps_s, tau_s).
4. Whole-system lifetime U / P (U = all stores including spin, P = X-rays + starlight): 5-14 times longer at
   0.05 Gyr, but 0.25-1.9 times at 10 Gyr (0.48 at the base case): once the starburst of the no-feedback system is
   over it burns slowly, while the system with feedback keeps radiating the heat the hole pays for.
5. Total: the hole's spending leaves as extra X-rays, so after all the gas is used the system with feedback holds
   0.39-0.94 of the energy the system without it holds (spin store 2.9e-3; 0.34 with 8.7e-4). A small hole (spin 8.7e-4, s = 0.01) empties its
   spin at 20 Gyr and then eats 0.9 % of the gas.
   Inference (AI interpretation, not compared with data): in the author's terms the hole does sacrifice - it pays
   from its own store and the gas and stars keep their fuel 2-25 times longer - but the whole system gains time, not
   energy: it ends with less, and after a few Gyr it burns faster than a system whose starburst is over. Whether the
   whole "survives longer" therefore depends on when it is judged; the fuel of the gas and stars lasts longer in every
   case scanned. Negative check (definition b): with feedback star formation stays at s = 1-10 % of the classical rate.
Numbers: topics/0.2_Black_Hole_Physics/Result/sl1_system_ledger_2026-12-07.json (script
core/03_lanes/persistence/sl1_system_ledger_scan.py).

Where it fails: one zone, no infall of new gas from outside or gas ejected; constant temperature and t_dep per mass;
two-class stars with fixed yields; heating efficiency 1 and the loop held at its steady state (no cycles); the hole's
rest-mass growth and spin-up by accretion not followed; eps_s, tau_s and the hole's spin store are AI choices.
"""

from __future__ import annotations

from dataclasses import dataclass, replace
from math import log

import numpy as np
from scipy.integrate import solve_ivp

import uet_one_store as os1

MEC2_KEV = 938272.088  # proton rest energy, keV


def enthalpy_per_c2(kt_kev=4.0, mu=0.6):
    """5/2 kT / (mu m_p c^2): enthalpy per unit rest energy of the hot gas."""
    return 2.5 * kt_kev / (mu * MEC2_KEV)


@dataclass(frozen=True)
class Params:
    t_dep: float = 0.3     # Gyr, hot gas mass / classical cooling rate
    s_star: float = 0.03   # share of the cooling rate still forming stars with feedback
    eps_fast: float = 7e-4  # energy per c^2 a young population gives within ~0.1 Gyr
    tau_fast: float = 0.1  # Gyr
    eps_slow: float = 1e-3  # energy per c^2 the long-lived stars give later
    tau_slow: float = 10.0  # Gyr
    e_th: float = enthalpy_per_c2()
    spin0: float = 2.9e-3  # hole spin energy / (hot gas mass c^2) at the start
    eta: float = 0.1       # accretion efficiency once the spin store is empty


def rates(y, p, feedback):
    """Flows between stores. y = [M_h, S_fast, S_slow, E_spin, W, C, R] in units of M_h0 (c^2)."""
    mh, sf, ss, es = y[0], y[1], y[2], y[3]
    mdot = max(mh, 0.0) / p.t_dep
    light = sf / p.tau_fast + ss / p.tau_slow
    xray = p.e_th * mdot
    if not feedback:
        return dict(stars=mdot, eat=0.0, spin_draw=0.0, xray=xray, light=light, heat=0.0)
    stars = p.s_star * mdot
    need = p.e_th * mdot * (1.0 - p.s_star)  # heat to replace what the hot phase radiates, less what leaves cold
    if es > 0.0:
        return dict(stars=stars, eat=0.0, spin_draw=need, xray=xray, light=light, heat=need)
    eat = need / (p.eta + p.e_th)  # eaten gas leaves cold, so the hole also covers its enthalpy
    return dict(stars=stars, eat=eat, spin_draw=0.0, xray=xray, light=light, heat=p.eta * eat)


def rhs(t, y, p, feedback):
    """Each store moves by the one store law (OS1 flow): inflow - burn - draw."""
    r = rates(y, p, feedback)
    z = lambda F: 0.0 * F  # noqa: E731
    one = lambda v: np.array([v])  # noqa: E731
    d_mh = os1.flow(one(y[0]), 0.0, z, z, draw=r["stars"] + r["eat"])[0]
    d_sf = os1.flow(one(y[1]), 0.0, z, lambda F: F / p.tau_fast, inflow=p.eps_fast * r["stars"])[0]
    d_ss = os1.flow(one(y[2]), 0.0, z, lambda F: F / p.tau_slow, inflow=p.eps_slow * r["stars"])[0]
    d_es = os1.flow(one(y[3]), 0.0, z, z, draw=r["spin_draw"])[0]
    return [d_mh, d_sf, d_ss, d_es, r["eat"], p.eta * r["eat"], r["xray"] + r["light"]]


def conserved(y, p):
    """Energy held + radiated - rest energy the hole converted: constant (identity, tested)."""
    en = p.eps_fast + p.eps_slow
    return (p.e_th + en) * y[0] + y[1] + y[2] + y[3] + en * y[4] + y[6] - y[5]


def usable(y, p):
    """The whole system's stores: hot gas heat and nuclear fuel, stars' remaining fuel, hole spin."""
    return (p.e_th + p.eps_fast + p.eps_slow) * y[0] + y[1] + y[2] + y[3]


def fuel(y, p):
    """Nuclear fuel still held by gas and stars."""
    return (p.eps_fast + p.eps_slow) * y[0] + y[1] + y[2]


def burn_rate(y, p, feedback):
    """Total power the whole system gives off (X-rays and starlight; jet heat leaves as X-rays)."""
    r = rates(y, p, feedback)
    return r["xray"] + r["light"]


class _Run:
    """Dense solution over one or two phases (spin-paid, then accretion-paid once the spin store is empty)."""

    def __init__(self, parts):
        self.parts = parts

    def sol(self, t):
        for s in self.parts:
            if t <= s.t[-1]:
                return s.sol(t)
        return self.parts[-1].sol(self.parts[-1].t[-1])


def run(p, feedback, t_end=300.0):
    y0 = [1.0, 0.0, 0.0, p.spin0, 0.0, 0.0, 0.0]
    f0 = fuel(y0, p)
    half = lambda t, y, *a: fuel(y, p) - 0.5 * f0  # noqa: E731
    empty = lambda t, y, *a: y[3]  # noqa: E731
    empty.terminal, empty.direction = True, -1
    kw = dict(method="LSODA", rtol=1e-10, atol=1e-15, dense_output=True)
    events = (half, empty) if (feedback and p.spin0 > 0.0) else (half,)
    s1 = solve_ivp(rhs, (0.0, t_end), y0, args=(p, feedback), events=events, **kw)
    parts, halves, ts = [s1], list(s1.t_events[0]), None
    if len(events) == 2 and len(s1.t_events[1]):
        ts = float(s1.t_events[1][0])
        y1 = s1.y[:, -1].copy()
        y1[3] = 0.0
        s2 = solve_ivp(rhs, (ts, t_end), y1, args=(p, feedback), events=(half,), **kw)
        parts.append(s2)
        halves += list(s2.t_events[0])
    th = float(halves[0]) if halves else None
    return _Run(parts), th, ts


def ledger(p, feedback=True, times=(0.05, 1.0, 3.0, 10.0), t_end=300.0):
    """Whole-system lifetime U / P (the layer-3 tau = F / P) at several times, and who paid."""
    sol, th, ts = run(p, feedback, t_end)
    y0 = np.array([1.0, 0, 0, p.spin0, 0, 0, 0])
    out = {"fuel_half_life_gyr": th, "spin_empty_gyr": ts, "tau_whole_gyr": {}, "burn_rate": {}}
    for t in times:
        y = sol.sol(t)
        out["tau_whole_gyr"][str(t)] = float(usable(y, p) / burn_rate(y, p, feedback))
        out["burn_rate"][str(t)] = float(burn_rate(y, p, feedback))
    for name, t in (("10gyr", 10.0), ("end", t_end)):
        y = sol.sol(t)
        out[name] = {"gas_left": float(y[0]), "spin_used": float(p.spin0 - max(y[3], 0.0)), "eaten": float(y[4]),
                     "converted": float(y[5]), "radiated": float(y[6]), "usable_left": float(usable(y, p)),
                     "fuel_left_share": float(fuel(y, p) / fuel(y0, p))}
    return out


def spin_cost(p):
    """Spin the hole spends while the gas lasts (spin-paid feedback): e_th (1 - s) / s per gas rest energy."""
    return p.e_th * (1.0 - p.s_star) / p.s_star


def fuel_half_life_fast_limit(p):
    """Known limit (t_dep, tau_fast -> 0, no feedback): fuel halves when eps_slow e^(-t/tau_slow) = (eps_f + eps_s)/2."""
    en = p.eps_fast + p.eps_slow
    if 2.0 * p.eps_slow <= en:
        return 0.0
    return p.tau_slow * log(2.0 * p.eps_slow / en)


def with_(p, **kw):
    return replace(p, **kw)
