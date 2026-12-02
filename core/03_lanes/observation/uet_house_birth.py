"""Wave HB1 (topic 0.14 with 0.26, page R13): when is a new house born? Theory problem 3 of core/MAIN_LOGIC_DRAFT.md.

Question (author: systems sit inside systems and live together; behaviour = energy flowing through, chosen 2026-12-02). D13
(C_L3_OPENNESS_ORDER) says when a structure can stay alive; R2C and HS1 say when a house dies. When does a new structure start by itself?

Field (all parts are known). A fluid layer heated from below starts to roll when the Rayleigh number Ra = g alpha dT d^3/(nu kappa)
passes Ra_c: 1707.76 (rigid-rigid), 1100.65 (rigid-free, an open pot), 657.51 (free-free) (web summaries; Hebert et al. 2010 abstract).
Lorenz 1963 (read through a text tool): the free-free truncation X' = -sigma X + sigma Y, Y' = -XZ + rX - Y, Z' = XY - bZ, r = Ra/Ra_c,
Ra_c = pi^4 (1 + a^2)^3 / a^2 at its least 27 pi^4 / 4 (a^2 = 1/2); rest state stable for r < 1; for r > 1 steady rolls X = Y =
+-sqrt(b (r - 1)), Z = r - 1, Z > 0 meaning the steepest temperature gradients sit at the walls; steady rolls lose stability at
r_H = sigma (sigma + b + 3)/(sigma - b - 1) = 24.74 for sigma = 10, b = 8/3. Whether the state chosen is the one that burns most is
disputed: Endres 2017 (PMC5663838) yes in a stochastic chemical model; Meysman and Bruers 2010 (PMC2871902) no in food webs with
more than one level; Volk and Pauluis 2010 (PMC2871912): how entropy is made matters more than how much. Not taken up here.

Units: Lorenz's dimensionless ones. Heat carried through the layer in units of pure conduction is the Nusselt number Nu.

Results [AI derivation; checked in core/05_tests/physics/test_house_birth.py]
1. Birth. The rest state's largest growth rate, lambda = [-(sigma + 1) + sqrt((sigma + 1)^2 + 4 sigma (r - 1))]/2, crosses zero at
   r = 1: a ripple fed by the flow through grows once feeding beats fading (viscosity and heat diffusion), as in MB1 (rate x time).
2. Heat through. From Lorenz's temperature expansion, the gradient at the walls is (dT/H)(1 + 2Z/r), so Nu = 1 + 2Z/r; on steady
   rolls Nu = 1 + 2(r - 1)/r. The new house carries more energy through (author's 'behaviour' rises), and Nu - 1 grows from zero
   like r - 1 just above birth while the roll strength grows like sqrt(r - 1).
3. The house that is born burns more: entropy made per unit time scales with the heat carried, so it rises by the factor Nu.
   This is the field's 'living state burns more than the dead one' (Meysman and Bruers' first hypothesis, which held), not the
   disputed 'most burning wins'.
4. Ra_c of the free-free layer, 27 pi^4 / 4 = 657.51, comes out by minimising pi^4 (1 + a^2)^3/a^2 over the roll shape a.
5. The born house has its own end of steadiness: past r_H steady rolls give way to unsteady motion (eq. 34 of Lorenz).

Where it fails: three-mode truncation, valid only slightly above onset (Lorenz's own warning); free-free walls; Boussinesq fluid.
The mapping 'house = roll, birth = onset, behaviour = heat through' is AI. Not UET-distinct.
"""

from __future__ import annotations

import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import minimize_scalar

SIGMA, B = 10.0, 8.0 / 3.0


def lorenz(t, v, r, sigma=SIGMA, b=B):
    x, y, z = v
    return [-sigma * x + sigma * y, -x * z + r * x - y, x * y - b * z]


def jacobian(v, r, sigma=SIGMA, b=B):
    x, y, z = v
    return np.array([[-sigma, sigma, 0.0], [r - z, -1.0, -x], [y, x, -b]])


def growth_rate(r, sigma=SIGMA, b=B):
    """Largest real part of the rest state's eigenvalues, computed from the Jacobian."""
    return float(np.max(np.linalg.eigvals(jacobian((0.0, 0.0, 0.0), r, sigma, b)).real))


def growth_rate_formula(r, sigma=SIGMA):
    return (-(sigma + 1) + np.sqrt((sigma + 1) ** 2 + 4 * sigma * (r - 1))) / 2


def steady_rolls(r, b=B):
    s = np.sqrt(b * (r - 1))
    return np.array([s, s, r - 1])


def rolls_stability(r, sigma=SIGMA, b=B):
    """Largest real part of the eigenvalues at the steady rolls."""
    return float(np.max(np.linalg.eigvals(jacobian(steady_rolls(r, b), r, sigma, b)).real))


def hopf_r(sigma=SIGMA, b=B):
    """Lorenz 1963 eq. 34."""
    return sigma * (sigma + b + 3) / (sigma - b - 1)


def nusselt(z, r):
    """Heat through the layer over pure conduction: 1 + 2Z/r."""
    return 1 + 2 * z / r


def settle(r, t_end=400.0, v0=(1e-3, 0.0, 0.0), rtol=1e-10):
    """Run the model from a small ripple; return the final state and the time-averaged Nusselt number over the last half."""
    sol = solve_ivp(lorenz, (0, t_end), v0, args=(r,), method="LSODA", rtol=rtol, atol=1e-12, dense_output=True)
    t = np.linspace(t_end / 2, t_end, 20001)
    z = sol.sol(t)[2]
    return sol.y[:, -1], float(np.mean(nusselt(z, r)))


def critical_rayleigh_free_free():
    """Minimise pi^4 (1 + a^2)^3 / a^2 over a^2."""
    res = minimize_scalar(lambda a2: np.pi ** 4 * (1 + a2) ** 3 / a2, bounds=(0.05, 5), method="bounded", options={"xatol": 1e-12})
    return float(res.fun), float(res.x)
