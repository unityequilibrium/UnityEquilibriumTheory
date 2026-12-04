"""Wave WC1 (topic 0.2): where does a black hole's shocked wind burn its energy, and where does it keep it?

Question (author 2026-12-04, "คำนวณเลย" after MS1): MS1 (`C_HOLE_FEEDBACK_MSIGMA`) showed that the sigma^4 threshold
needs a cooled (burned) wind and that a kept wind has no mass threshold; the switch was borrowed. This wave computes
the switch: the radius R_C inside which the shocked wind loses its heat before the swept-up shell moves on.

Field (passages read, arXiv 1204.2547 sec. 2.2): Faucher-Giguere & Quataert 2012 (FGQ). Three times decide:
the flow time R_s / v_s, and the cooling time of the shocked wind. King 2003 assumed one temperature (electrons as hot
as protons) and inverse Compton cooling in the hole's light, eq. (15),
    t_Comp = 3 m_e^2 c^3 / (32 sigma_T U_ph k T_e),   U_ph = L / (4 pi R^2 c),   T_e = T_sh(v_in);
FGQ point out that the protons carry the heat and only the electrons radiate, so heat leaks out at the Coulomb rate
t_ei (eq. 7); the electrons sit at a plateau T_e^eq set by Coulomb heating = Compton cooling (eq. 16), and the protons
cool on t_p,cool = t_ei(T_e^eq) (eq. 17). The shocked-wind density is eq. (14), n_p = tau L / (pi R^2 v_s v_in c m_p).
Mapping (AI, from the sources): "burned" = radiated by the shocked wind, "kept" = heat that stays and pushes (BH2 words).
Parameters borrowed: wind speed v_in = eta c with eta = 0.1 and tau = 1 (Eddington wind, momentum L/c, as in MS1),
ln Lambda = 40, Compton temperature T_X = 2e7 K, mu = 1/2 (FGQ fiducials); f_g, kappa as in MS1.
AI choice: the shell speed v_s. At M = M_sigma the MS1 cooled shell has no escape speed, so v_s is set to the galaxy's
own speed sigma (the size the problem gives); FGQ's v_s = 1000 km/s is also reported. R_C scales as 1/v_s (one
temperature) or v_s^(-7/5) (two temperatures).

Results [AI derivation; checked in core/05_tests/physics/test_hole_wind_cooling.py]
1. Both cooling times grow as R^2 / L, while the flow time grows as R, so the wind is burned inside
       R_C = L / (K v_s),   K = t_cool L / R^2,
   and kept outside. With L = L_Edd(M_sigma) ~ sigma^4 and v_s = sigma: R_C ~ sigma^3 (one temperature) and
   sigma^(3 - 2/5) (two temperatures).
2. The natural size to compare with is the hole's sphere of influence r_h = G M / sigma^2, fixed by the same M and
   sigma (no choice). MS1's isothermal-sphere shell ignores the hole's own gravity, so it only holds outside r_h.
3. At sigma = 200 km/s (M_sigma = 3.1e8 M_sun, r_h = 34 pc) with v_s = sigma:
       one temperature (King):  R_C = 885 pc, about 26 r_h: the wind is burned across the bulge;
       two temperatures (FGQ):  R_C = 33 pc, about 1.0 r_h: the wind is burned only inside the hole's own sphere.
   With v_s = 1000 km/s: 177 pc and 3.5 pc. R_C(two T) / r_h = 4 pi c sigma^2 / (kappa K v_s) grows as sigma^0.6
   (0.65 at 100 km/s, 1.25 at 300 km/s). So the cooled shell that MS1 needs for sigma^4 has room in the galaxy only
   if the electrons stay as hot as the protons (King); with Coulomb coupling only (FGQ) the burned zone ends about
   where the galaxy's isothermal gravity takes over from the hole's.
4. Integrating FGQ eqs. (12)-(13) directly: the electrons warm up from T_p m_e/m_p for ~1e8 yr, then sit on the
   eq. (16) plateau; the protons lose half their heat in about 0.5 t_p,cool. Without light the two species only
   trade heat (sum conserved).

Where it fails: free-free, synchrotron and mixing with cold gas (FGQ sec. 2.3) are left out; mixing shortens the
cooling time, so the two-temperature R_C is a lower bound in that sense. Electron heating at the shock beyond Coulomb
collisions is not modelled (FGQ argue the plateau does not depend on it). The shell speed is an AI choice. No data.
Not UET-distinct: this reproduces King 2003 and FGQ 2012 and reads their dispute with the MS1 numbers.
"""

from __future__ import annotations

from dataclasses import dataclass
from math import pi, sqrt

from scipy.integrate import solve_ivp
from scipy.optimize import brentq

G = 6.674e-8
C = 2.998e10
M_SUN = 1.989e33
KM = 1.0e5
PC = 3.086e18
YR = 3.156e7
KPC = 1.0e3 * PC
M_E = 9.109e-28
M_P = 1.6726e-24
K_B = 1.3807e-16
E_CHARGE = 4.803e-10
SIGMA_T = 6.652e-25
F_G = 0.16
KAPPA = 0.34
ETA = 0.1
TAU = 1.0
LN_LAMBDA = 40.0
T_X = 2.0e7
MU = 0.5


def m_sigma(sigma: float, f_g: float = F_G, kappa: float = KAPPA) -> float:
    return f_g * kappa * sigma**4 / (pi * G**2)


def luminosity(m: float, kappa: float = KAPPA) -> float:
    return 4.0 * pi * G * m * C / kappa


def r_influence(m: float, sigma: float) -> float:
    return G * m / sigma**2


def t_shock(v: float, mu: float = MU) -> float:
    """Post-shock temperature of a strong gamma = 5/3 shock, 3 mu m_p v^2 / (16 k)."""
    return 3.0 * mu * M_P * v**2 / (16.0 * K_B)


def u_photon(lum: float, r: float) -> float:
    return lum / (4.0 * pi * r**2 * C)


def n_shocked(lum: float, r: float, v_s: float, v_in: float, tau: float = TAU) -> float:
    """FGQ eq. (14)."""
    return tau * lum / (pi * r**2 * v_s * v_in * C * M_P)


def t_compton_one_temp(lum: float, r: float, v_in: float) -> float:
    """FGQ eq. (15): King's relativistic inverse Compton time with T_e = T_sh(v_in)."""
    return 3.0 * M_E**2 * C**3 / (32.0 * SIGMA_T * u_photon(lum, r) * K_B * t_shock(v_in))


def t_ei(n_p: float, t_e: float, t_p: float, ln_lambda: float = LN_LAMBDA) -> float:
    """FGQ eq. (7), Spitzer electron-proton equilibration time."""
    a = K_B * t_e / M_E + K_B * t_p / M_P
    return 3.0 * M_E * M_P * a**1.5 / (8.0 * sqrt(2.0 * pi) * n_p * E_CHARGE**4 * ln_lambda)


def t_e_plateau(n_p: float, t_p: float, u_ph: float, ln_lambda: float = LN_LAMBDA) -> float:
    """FGQ eq. (16), first form: Coulomb heating = non-relativistic Compton cooling."""
    inner = (M_E**3 * E_CHARGE**8 * C**2 * ln_lambda**2 * n_p**2 * t_p**2
             / (SIGMA_T**2 * K_B**3 * M_P**2 * u_ph**2))
    return (2.0 * pi) ** 0.2 * inner**0.2


def t_cool_two_temp(lum: float, r: float, v_s: float, v_in: float) -> float:
    """Proton cooling time t_ei(T_e^eq) built from eqs. (7), (11), (14), (16)."""
    n_p = n_shocked(lum, r, v_s, v_in)
    t_p = 2.0 * t_shock(v_in)
    t_e = t_e_plateau(n_p, t_p, u_photon(lum, r))
    return t_ei(n_p, t_e, 0.0)


def t_cool_two_temp_closed(lum: float, r: float, v_s: float, v_in: float,
                           tau: float = TAU, mu: float = MU, ln_lambda: float = LN_LAMBDA) -> float:
    """FGQ eq. (17) closed form."""
    inner = (M_E**2 * M_P**7 * mu**3 * v_s**2 * v_in**8 * C**8
             / (SIGMA_T**3 * E_CHARGE**8 * ln_lambda**2 * tau**2))
    return 3.0**1.6 / 8.0 * (pi / 2.0) ** 0.8 * inner**0.2 * r**2 / lum


def two_temp_rhs(t, y, n_p, u_ph, t_x=T_X, ln_lambda=LN_LAMBDA):
    """FGQ eqs. (12)-(13) without free-free; non-relativistic Compton exchange with the radiation."""
    t_e, t_p = y
    comp = 4.0 * u_ph * SIGMA_T * n_p * C * K_B * (t_e - t_x) / (M_E * C**2)
    coup = (t_p - t_e) / t_ei(n_p, t_e, t_p, ln_lambda)
    return [-2.0 * comp / (3.0 * K_B * n_p) + coup, -coup]


def half_cooling_time(lum: float, r: float, v_s: float, v_in: float, t_e0_ratio: float = M_E / M_P) -> float:
    """Integrate eqs. (12)-(13) from T_p = 2 T_sh, T_e = ratio * T_p until the protons hold half their heat."""
    n_p = n_shocked(lum, r, v_s, v_in)
    u_ph = u_photon(lum, r)
    t_p0 = 2.0 * t_shock(v_in)
    ev = lambda t, y, *a: y[1] - 0.5 * t_p0  # noqa: E731
    ev.terminal = True
    t_guess = t_cool_two_temp(lum, r, v_s, v_in)
    sol = solve_ivp(two_temp_rhs, (0.0, 50.0 * t_guess), [t_e0_ratio * t_p0, t_p0], args=(n_p, u_ph),
                    method="LSODA", rtol=1e-9, atol=1.0, events=ev)
    return float(sol.t_events[0][0])


def cooling_radius(t_cool, lum: float, v_s: float, v_in: float) -> float:
    """Radius where t_cool(R) = R / v_s, found by root search on the general functions."""
    f = lambda r: t_cool(r) / (r / v_s) - 1.0  # noqa: E731
    return brentq(f, 1e-6 * PC, 1e9 * PC, rtol=1e-13)


def r_c_one_temp(sigma: float, v_s: float | None = None, eta: float = ETA) -> float:
    m = m_sigma(sigma)
    lum = luminosity(m)
    v_s = sigma if v_s is None else v_s
    return cooling_radius(lambda r: t_compton_one_temp(lum, r, eta * C), lum, v_s, eta * C)


def r_c_two_temp(sigma: float, v_s: float | None = None, eta: float = ETA) -> float:
    m = m_sigma(sigma)
    lum = luminosity(m)
    v_s = sigma if v_s is None else v_s
    return cooling_radius(lambda r: t_cool_two_temp(lum, r, v_s, eta * C), lum, v_s, eta * C)


def burned_zone_over_influence(sigma: float, v_s: float | None = None, eta: float = ETA) -> float:
    """R_C (two temperatures) / r_h at M = M_sigma: 4 pi c sigma^2 / (kappa K v_s), K = t_cool L / R^2."""
    v_s = sigma if v_s is None else v_s
    k_coef = t_cool_two_temp_closed(1.0, 1.0, v_s, eta * C)
    return 4.0 * pi * C * sigma**2 / (KAPPA * k_coef * v_s)


@dataclass
class Numbers:
    sigma_kms: float
    m_sigma_msun: float
    r_influence_pc: float
    r_c_one_pc: float
    r_c_two_pc: float
    r_c_one_1000_pc: float
    r_c_two_1000_pc: float
    burned_over_influence: float


def report(sigma_kms: float = 200.0) -> Numbers:
    s = sigma_kms * KM
    m = m_sigma(s)
    return Numbers(sigma_kms, m / M_SUN, r_influence(m, s) / PC, r_c_one_temp(s) / PC, r_c_two_temp(s) / PC,
                   r_c_one_temp(s, 1000 * KM) / PC, r_c_two_temp(s, 1000 * KM) / PC,
                   burned_zone_over_influence(s))


if __name__ == "__main__":
    for sg in (100.0, 200.0, 300.0):
        print(report(sg))
    lum = 1e46
    print("FGQ check eq15 yr:", t_compton_one_temp(lum, KPC, 3e4 * KM) / YR)
    print("FGQ check eq17 yr:", t_cool_two_temp_closed(lum, KPC, 1e3 * KM, 3e4 * KM) / YR,
          t_cool_two_temp(lum, KPC, 1e3 * KM, 3e4 * KM) / YR)
    n = n_shocked(lum, KPC, 1e3 * KM, 3e4 * KM)
    print("Te_eq K:", t_e_plateau(n, 2 * t_shock(3e4 * KM), u_photon(lum, KPC)))
    print("half time yr (ode):", half_cooling_time(lum, KPC, 1e3 * KM, 3e4 * KM) / YR)
