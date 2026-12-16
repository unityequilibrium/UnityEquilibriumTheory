"""Wave FR1: is psi "something that already exists" (author, 2026-12-16), i.e. curvature written as a field (f(R))?

Question
    The author chose that psi is not a new field but a way of writing something that already exists (2026-12-16),
    with g_c = 0 (2026-12-15) and xi_c < 0 (2026-12-16). The field's standard example of a scalar that is only
    curvature written as a field is metric f(R) gravity, which equals Brans-Dicke with omega = 0 plus a potential
    (Sotiriou and Faraoni 2010, Rev. Mod. Phys. 82, 451 [memory]). Which restriction of the parent action is f(R),
    what f(R) is it, and what does that leave of m_psi?

Physics in words (written before the code)
    A field with its own kinetic term carries its own energy from place to place: that would be something new. Take the
    kinetic term away (k = 0) and psi can no longer move by itself; its equation becomes a rule that sets psi from the
    local curvature at each point, so psi is only a second way of writing the curvature. That is f(R). With xi_c < 0
    dense matter (large R) pushes psi to zero, so gravity there is exactly GR; only at low curvature, and only if the
    card's mu2 is negative, could psi switch on.
    AI guess before the code: the card's degenerate point epsilon = 0 is f(R), and f(R) needs a heavy scalaron, so
    m_psi >~ 1e-3 eV from Eot-Wash. (Recorded so it can be checked below.)

[AI derivation] steps (card: S = sqrt(-g)[F (R - 2 Lambda)/(2 kappa) - eps (k (grad phi)^2/2 + U) ...],
F = 1 + eps xi delta^2, U = rho_star + mu2 delta^2/2 + lam delta^4/4, g_c = h = 0)
    1. Brans-Dicke form: Phi = F. Then grad Phi = 2 eps xi delta grad delta and the card's kinetic term
       eps k (grad delta)^2/2 equals omega/(2 kappa Phi) (grad Phi)^2 with omega(delta) = kappa k F/(4 eps xi^2 delta^2).
       omega = 0 (f(R)) only for k = 0. epsilon -> 0 multiplies the whole psi sector by zero and removes psi: it is
       GR plus chi, not f(R). The AI guess above is wrong on this point.
    2. k = 0: the psi equation is algebraic, delta (xi (R - 2 Lambda)/kappa - mu2 - lam delta^2) = 0, so
       delta^2 = X/lam with X = xi (R - 2 Lambda)/kappa - mu2 when X > 0, and delta = 0 otherwise.
    3. Putting it back: f(R) = (R - 2 Lambda)/(2 kappa) - eps rho_star + eps X^2/(4 lam) theta(X): GR below the
       threshold R_c = 2 Lambda + kappa mu2/xi and GR plus an R^2 term (Starobinsky form) on the other side.
    4. Identities: f_R = F(delta*)/(2 kappa) (the f(R) <-> omega = 0 map); f_RR = eps xi^2/(2 lam kappa^2) > 0 when
       eps/lam > 0 (no tachyon, Dolgov-Kawasaki).
    5. Scalaron mass on the R^2 side, m_s^2 = (f_R - R f_RR)/(3 f_RR) = (lam kappa/(eps xi^2) - R_c)/3, the same at
       every R.
    6. With xi < 0: X > 0 needs R < R_c. Every region of the universe has R = kappa (rho - 3p) + 4 Lambda >= 4 Lambda.
       If mu2 >= 0 then R_c <= 2 Lambda < 4 Lambda, so psi = 0 everywhere and the theory is exactly GR + Lambda.
       Nothing propagates and there is no psi mass to bound. If mu2 < 0, an R^2 branch exists only where
       R < R_c, which needs kappa |mu2|/|xi| > 2 Lambda.

What the action does not fix: k = 0 is a restriction chosen by the AI to express the author's "not a new field". It is
not on the Theory Card, and adopting it is the author's decision. The sign of mu2 and the size of lam/(eps xi^2) stay
open. Nearest known theory: metric f(R) (Starobinsky R + R^2/(6 M^2) on the branch), Brans-Dicke omega = 0.
Not UET-distinct.
"""
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Params:
    eps: float
    xi: float
    k: float
    mu2: float
    lam: float
    kappa: float = 1.0
    Lambda: float = 0.0
    rho_star: float = 0.0


def F(delta, p: Params):
    """Gravity strength factor of the card, F = 1 + eps xi delta^2."""
    return 1.0 + p.eps * p.xi * delta * delta


def bd_omega(delta, p: Params):
    """Brans-Dicke omega of the card with Phi = F (step 1)."""
    return p.kappa * p.k * F(delta, p) / (4.0 * p.eps * p.xi**2 * delta * delta)


def kinetic_card(delta, grad_delta, p: Params):
    """Card kinetic term eps k (grad delta)^2 / 2 (one gradient component)."""
    return p.eps * p.k * grad_delta * grad_delta / 2.0


def kinetic_bd(delta, grad_phi, p: Params):
    """Brans-Dicke kinetic term omega/(2 kappa Phi) (grad Phi)^2 for the same configuration."""
    return bd_omega(delta, p) / (2.0 * p.kappa * F(delta, p)) * grad_phi * grad_phi


def lagrangian_k0(delta, R, p: Params):
    """Card Lagrangian density at k = 0 and h = 0 for constant delta: F (R - 2 Lambda)/(2 kappa) - eps U."""
    U = p.rho_star + p.mu2 * delta**2 / 2.0 + p.lam * delta**4 / 4.0
    return F(delta, p) * (R - 2.0 * p.Lambda) / (2.0 * p.kappa) - p.eps * U


def X_of_R(R, p: Params):
    return p.xi * (R - 2.0 * p.Lambda) / p.kappa - p.mu2


def delta_sq_of_R(R, p: Params):
    """Step 2: the algebraic psi equation solved for delta^2 (the stable root)."""
    x = X_of_R(R, p)
    return x / p.lam if x.real > 0 else 0.0 * x


def f_of_R(R, p: Params):
    """Step 3: the f(R) the k = 0 card is equal to."""
    x = X_of_R(R, p)
    branch = p.eps * x * x / (4.0 * p.lam) if x.real > 0 else 0.0 * x
    return (R - 2.0 * p.Lambda) / (2.0 * p.kappa) - p.eps * p.rho_star + branch


def f_RR_branch(p: Params):
    """Step 4: f''(R) on the R^2 side."""
    return p.eps * p.xi**2 / (2.0 * p.lam * p.kappa**2)


def R_threshold(p: Params):
    """R_c = 2 Lambda + kappa mu2 / xi, where X changes sign."""
    return 2.0 * p.Lambda + p.kappa * p.mu2 / p.xi


def scalaron_mass_sq(f_R, f_RR, R):
    """General f(R) scalaron mass, m^2 = (f_R - R f_RR) / (3 f_RR) (overall normalisation drops out)."""
    return (f_R - R * f_RR) / (3.0 * f_RR)


def scalaron_mass_sq_closed(p: Params):
    """Step 5: m_s^2 = (lam kappa/(eps xi^2) - R_c)/3 on the R^2 side."""
    return (p.lam * p.kappa / (p.eps * p.xi**2) - R_threshold(p)) / 3.0


if __name__ == "__main__":
    # Illustration in units kappa = 1 (AI values): xi < 0, the two signs of mu2.
    for mu2 in (0.5, -0.5):
        p = Params(eps=1.0, xi=-0.3, k=0.0, mu2=mu2, lam=0.2, Lambda=0.01)
        print(f"mu2 = {mu2}: R_c = {R_threshold(p):.4f}, 4 Lambda = {4 * p.Lambda:.4f}, "
              f"psi switches on below R_c: {R_threshold(p) > 4 * p.Lambda}, m_s^2 = {scalaron_mass_sq_closed(p):.4f}")
