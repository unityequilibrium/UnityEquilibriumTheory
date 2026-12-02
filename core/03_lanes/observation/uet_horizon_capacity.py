"""Wave HC1: does the horizon-capacity principle fix the holographic constant c?

Question (theory problem 4, core/MAIN_LOGIC_DRAFT.md): the energy of empty space in a sphere of the
horizon of what can be seen (author's choice 2026-12-02: the future event horizon) is
rho_de = 3 c^2 M_P^2 / R_h^2 (Li 2004, hep-th/0403127, eq. 1 and 6). Do two principles fix c?

  upper: the vacuum energy inside the horizon sphere must not exceed the mass of a black hole of the
         same radius (Cohen, Kaplan, Nelson 1999, hep-th/9803132, eq. 2, with the exact factor of
         Li eq. 10): (4 pi/3) R_h^3 rho_de <= R_h/(2G)  <=>  c^2 <= 1.
  lower: the horizon area must not fall. The registered horizon ledger (C_HORIZON_LEDGER_SCALAR)
         lets A fall only when T_kk < 0.

Derivation [AI derivation]
1. R_h = a int_t^inf dt'/a, so dR_h/dt = H R_h - 1 (differentiate the definition).
2. Flat matter + holographic energy: rho_de = Omega_de * 3 M_P^2 H^2 gives H R_h = c / sqrt(Omega_de).
3. Hence dR_h/dt >= 0  <=>  c >= sqrt(Omega_de). With Li eq. 18 Omega_de' > 0 and Omega_de -> 1,
   so the horizon never falls at any time  <=>  c >= 1.
4. The equation of state w = -1/3 - 2 sqrt(Omega_de)/(3c) (Li eq. 9 generalised) gives the same
   condition as w >= -1: horizon shrinking and phantom energy are the same statement.
5. Upper and lower together: c = 1. Then w today = -1/3 - 2 sqrt(Omega_de0)/3 and w -> -1 later.

Nearest known theory: holographic dark energy (Li 2004); c = 1 is Li's own preferred value, argued
there from saturation plus the second law. What this wave adds: the lower bound follows from the
area ledger already registered, and the upper bound from the no-collapse bound as an inequality, so
saturation is not assumed. Not UET-distinct in form.

What it does NOT fix:
- Which energy the no-collapse bound counts. Counting only the vacuum part is an AI choice (Li's).
  Counting all energy gives H R_h <= 1, i.e. dR_h/dt <= 0, which with the lower bound leaves only
  pure de Sitter (checked in `total_energy_bound`).
- The exact factor in the CKN bound (CKN give orders of magnitude; the factor is Li's step).
- Omega_de today: an input, not derived.
"""

from __future__ import annotations

import numpy as np
from scipy.integrate import quad, solve_ivp


def omega_rate(omega: float, c: float) -> float:
    """dOmega_de/dlna for flat matter + holographic energy (Li 2004 eq. 18)."""
    return omega**2 * (1.0 - omega) * (1.0 / omega + 2.0 / (c * np.sqrt(omega)))


def omega_path(c: float, omega0: float, x_lo: float = -8.0, x_hi: float = 12.0):
    """Omega_de(x), x = ln a with a = 1 today; returns a callable."""
    f = lambda x, o: [omega_rate(min(o[0], 1.0), c)]
    up = solve_ivp(f, [0.0, x_hi], [omega0], method="DOP853", rtol=1e-12, atol=1e-14, dense_output=True)
    dn = solve_ivp(f, [0.0, x_lo], [omega0], method="DOP853", rtol=1e-12, atol=1e-14, dense_output=True)

    def omega(x: float) -> float:
        return float(min((up.sol(x) if x >= 0 else dn.sol(x))[0], 1.0 - 1e-15))

    return omega


def hubble(x: float, omega: float, omega0: float) -> float:
    """H/H0 from flatness: Omega_m = (1 - omega0) e^{-3x} / H^2 = 1 - omega."""
    return float(np.sqrt((1.0 - omega0) * np.exp(-3.0 * x) / (1.0 - omega)))


def w_de(omega: float, c: float) -> float:
    """Equation of state of the holographic energy (Li eq. 9 with matter present)."""
    return -1.0 / 3.0 - 2.0 * np.sqrt(omega) / (3.0 * c)


def w_from_density(x: float, omega: float, c: float) -> float:
    """w = -1 - (1/3) dln rho_de/dx with rho_de ~ Omega H^2 and dlnH^2/dx = -3 + Omega'/(1 - Omega)."""
    op = omega_rate(omega, c)
    dln = op / omega - 3.0 + op / (1.0 - omega)
    return -1.0 - dln / 3.0


def horizon_li(x: float, omega: float, omega0: float, c: float) -> float:
    """H0 R_h from H R_h = c / sqrt(Omega_de)."""
    return c / (np.sqrt(omega) * hubble(x, omega, omega0))


def horizon_direct(x: float, c: float, omega0: float, x_cut: float = 7.0) -> float:
    """H0 R_h = e^x int_x^inf e^{-x'}/(H/H0) dx' by quadrature; tail beyond x_cut with constant w."""
    om = omega_path(c, omega0)
    body = quad(lambda y: np.exp(-y) / hubble(y, om(y), omega0), x, x_cut, limit=500, epsabs=1e-13, epsrel=1e-10)[0]
    oc = om(x_cut)
    tail = np.exp(-x_cut) / (hubble(x_cut, oc, omega0) * (1.0 - 1.5 * (1.0 + w_de(oc, c))))
    return float(np.exp(x) * (body + tail))


def horizon_rate(omega: float, c: float) -> float:
    """dR_h/dt = H R_h - 1 = c/sqrt(Omega_de) - 1."""
    return c / np.sqrt(omega) - 1.0


def capacity_ratio(c: float) -> float:
    """Vacuum energy in the horizon sphere over the black-hole mass of that radius: equals c^2."""
    G = 1.0
    R, H = 2.7, 1.3  # any values: the ratio is independent of them
    omega = c**2 / (H * R) ** 2
    rho = omega * 3.0 * H**2 / (8.0 * np.pi * G)
    return (4.0 * np.pi / 3.0) * R**3 * rho / (R / (2.0 * G))


def lowest_c_keeping_area(c_grid, omega0: float, x_hi: float = 12.0, n: int = 400):
    """Smallest c on the grid for which dR_h/dt >= 0 at every sampled time from x = -4 to x_hi."""
    for c in sorted(c_grid):
        om = omega_path(c, omega0, x_hi=x_hi)
        if all(horizon_rate(om(x), c) >= -1e-9 for x in np.linspace(-4.0, x_hi, n)):
            return float(c)
    return None


def total_energy_bound(omega: float, c: float) -> float:
    """If the no-collapse bound counted all energy: allowed iff H R_h <= 1; returns H R_h."""
    return c / np.sqrt(omega)


def w_today_and_slope(c: float, omega0: float, dz: float = 1e-4):
    """w(z=0) and the instantaneous dw/dz at z = 0. Li eq. 29 (-0.903 + 0.104 z at 0.73) uses the mean w
    over [0, z] (his eq. 26-27), whose z coefficient is half of dw/dz."""
    om = omega_path(c, omega0)
    w0 = w_de(om(0.0), c)
    xp = -np.log(1.0 + dz)
    return w0, (w_de(om(xp), c) - w0) / dz
