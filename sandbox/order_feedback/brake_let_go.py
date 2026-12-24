"""What moves the brake when the parts adapt? (sandbox, L0, no claim; follows settle_or_not.py)

Physics in words
    Something keeps trouble down: a brake b. The brake must be kept up, and keeping it up costs e all the time
    (a structure that is held burns). Its use is seen only through trouble: w is how much each unit of trouble
    X makes the parts care. No trouble seen, so the cost alone is felt, and the brake is let go little by
    little. Trouble grows by itself at rate 2(m - b) when the brake is weaker than m, saturates (c), and is
    started again and again by small knocks from outside (D). The parts go by what they remember (time T).

        dX/dt = 2 (m - b) X - c X^2 + D
        dY/dt = (X - Y)/T
        db/dt = r (w Y - e)  +  q (B - b)        q = 0: only seen trouble feeds the brake
                                                 q > 0: a rule or custom pulls the brake to B whatever is seen

[AI derivation], q = 0
    1. If b stays bounded, the long-run average of db/dt is zero, so  <X> = <Y> = e/w,  steady or swinging,
       whatever m, c, D, T, r are. (Volterra's law of averages has the same root.)
    2. Standing state: X* = e/w, spare brake  b* - m = (D w/e - c e/w)/2.  Quieter outside, less spare brake.
    3. With p = D w/e + c e/w it settles exactly when  p (p + 1/T) > 2 r e  (Routh). T -> 0 always settles.
    With q > 0 the average is  w <X> = e - (q/r)(B - <b>):  the rule replaces the trouble that had to be seen.
    A weak rule that also pulls a strong brake down (<b> > B after a fright) makes the average worse; a rule that
    is only a floor, q max(B - b, 0), never does.

Known pieces: dynamics tuned by the order parameter end at the edge (Sornette et al. 1994); a costly careful rule
is dropped near calm (Brock and Hommes 1997); Bauch 2005 for vaccination has the same third equation in
logit(x), with w/e = omega, and Oraby et al. 2014 add the social norm.

Run: python sandbox/order_feedback/brake_let_go.py   (well under a minute)
"""
import numpy as np
from scipy.integrate import solve_ivp


def run(m=1.0, c=0.0, D=0.01, T=10.0, r=0.05, w=1.0, e=1.0, q=0.0, B=0.0, floor=False, t_end=3000.0, b0=None,
        x0=None):
    """Integrated in ln X so that very quiet spells are followed exactly."""
    def f(t, s):
        lx, y, b = s
        x = np.exp(lx)
        gap = max(B - b, 0.0) if floor else B - b
        return [2 * (m - b) - c * x + D / x, (x - y) / T, r * (w * y - e) + q * gap]
    s0 = [np.log(1.2 * e / w if x0 is None else x0), e / w, m if b0 is None else b0]
    return solve_ivp(f, (0, t_end), s0, method="LSODA", rtol=1e-9, atol=1e-11, dense_output=True)


def tail(sol, frac=0.6, n=400001):
    """Average, peak and waiting time between peaks over the last part, cut at whole swings if there are any."""
    t = np.linspace(sol.t[-1] * (1 - frac), sol.t[-1], n)
    lx, _, b = sol.sol(t)
    x = np.exp(lx)
    up = np.flatnonzero((x[1:-1] > x[:-2]) & (x[1:-1] >= x[2:])) + 1
    big = up[x[up] > 0.5 * x.max()] if np.ptp(x) > 1e-3 * x.mean() else []
    if len(big) >= 3:
        i, j = big[0], big[-1]
        mean = np.trapezoid(x[i:j + 1], t[i:j + 1]) / (t[j] - t[i])
        return mean, x.max(), (t[j] - t[i]) / (len(big) - 1), b.min(), b.max()
    return np.trapezoid(x, t) / (t[-1] - t[0]), x.max(), np.nan, b.min(), b.max()


def settles(c, D, T, r, w, e):
    p = D * w / e + c * e / w
    return p * (p + 1 / T) > 2 * r * e


def eigen_settles(c, D, T, r, w, e):
    p, x = D * w / e + c * e / w, e / w
    return np.linalg.eigvals([[-p, 0, -2 * x], [1 / T, -1 / T, 0], [0, r * w, 0]]).real.max() < 0


def vaccinate(omega, kappa, delta=0.0, r0=10.0, gamma=0.1, mu=1 / (50 * 365), alpha=1e-8, years=2000):
    """Bauch 2005 eqs 2.10-2.12 in ln I and z = logit x, with import alpha; delta adds a custom delta(2x - 1)."""
    beta = r0 * (gamma + mu)

    def f(t, s):
        S, li, z = s
        i, x = np.exp(li), 1 / (1 + np.exp(-z))
        return [mu * (1 - x) - beta * S * i - mu * S - alpha, beta * S - gamma - mu + alpha / i,
                kappa * (omega * i - 1 + delta * (2 * x - 1))]
    sol = solve_ivp(f, (0, years * 365), [0.05, np.log(1e-4), np.log(0.95 / 0.05)], method="LSODA",
                    rtol=1e-8, atol=1e-10, max_step=60.0)
    k = sol.t > 0.4 * sol.t[-1]
    t, i, x = sol.t[k], np.exp(sol.y[1][k]), 1 / (1 + np.exp(-sol.y[2][k]))
    return np.trapezoid(i, t) / (t[-1] - t[0]), i.max(), x.min(), x.max(), sol.y[2][k][-1] - sol.y[2][k][0], t[-1] - t[0]


if __name__ == "__main__":
    rng = np.random.default_rng(7)
    print("1. Settling rule against eigenvalues, 20000 random systems")
    wrong = 0
    for c, D, T, r, w, e in np.exp(rng.uniform(-4, 2, (20000, 6))):
        wrong += settles(c, D, T, r, w, e) != eigen_settles(c, D, T, r, w, e)
    print("   disagreements:", wrong)

    print("2. The quieter the outside, the rarer and larger the trouble; the average stays e/w = 1")
    print("      D        rule      average   largest   time between")
    for D in (1.0, 0.3, 0.1, 1e-2, 1e-4, 1e-6):
        a = tail(run(D=D))
        print(f"   {D:8.0e}  {'settles' if settles(0, D, 10, .05, 1, 1) else 'swings ':8s} {a[0]:7.3f}  {a[1]:8.2f}  {a[2]:8.1f}")

    print("3. The average for other settings (expected e/w)")
    for kw in (dict(m=5.0), dict(T=1.0), dict(T=40.0, t_end=12000.0), dict(r=0.2), dict(c=0.05), dict(e=0.5), dict(w=2.0), dict(e=0.1)):
        a = tail(run(**kw))
        print(f"   {str(kw):30s} average {a[0]:.3f}   expected {kw.get('e', 1.0) / kw.get('w', 1.0):.3f}   largest {a[1]:.2f}")

    print("4. A rule that holds the brake whether or not trouble is seen (B = 2, m = 1, D = 1e-4)")
    print("               pulls both ways              only a floor")
    for q in (0.0, 0.01, 0.02, 0.03, 0.04, 0.05, 0.1):
        a, f = (tail(run(D=1e-4, q=q, B=2.0, b0=1.0, floor=k, t_end=5000.0)) for k in (False, True))
        print(f"   q = {q:4.2f}  average {a[0]:7.4f} largest {a[1]:7.2f}   average {f[0]:7.4f} largest {f[1]:7.2f}")
    print("   the calm brake is B - r e/q; it exceeds m = 1 when q > r e/(B - m) = 0.05")

    print("5. The same law in Bauch 2005 (vaccination): average share ill against 1/omega")
    for omega, kappa, delta in ((3000, 0.001, 0), (5000, 0.001, 0), (10000, 0.001, 0), (10000, 0.001, 0.5), (10000, 0.001, 1.5)):
        mean, top, lo, hi, dz, span = vaccinate(omega, kappa, delta)
        fix = (1 + dz / (kappa * span)) / omega if delta == 0 else np.nan
        print(f"   omega={omega:6d} custom={delta:3.1f}  average*omega {mean * omega:.3f}  largest/average {top / mean:7.1f}"
              f"  vaccinated {lo:.2f} to {hi:.2f}" + (f"  (law with end terms {fix * omega:.3f})" if delta == 0 else ""))
