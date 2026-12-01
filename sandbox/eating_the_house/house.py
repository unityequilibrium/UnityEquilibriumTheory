# level: L0_SPECULATIVE (sandbox; not citable as a claim)
"""A house is a layer-3 store: dE/dt = S - P - C, starts at F, dies when E = 0 or at random (hazard b). Occupants draw C in total.
g = S - P (what the house can spare), gam = g/(b F). One occupant, fixed draw c = g + d (d > 0): Y = c (1 - exp(-u))/b, u = b F/d."""
import numpy as np
from scipy.optimize import brentq, minimize_scalar

def Y1(u, gam):            # yield / F, fixed draw, one occupant
    return (1 / u + gam) * -np.expm1(-u)
def ustar(gam):            # interior optimum: exp(u) = 1 + u + gam u^2
    if gam <= 0.5: return 0.0
    return brentq(lambda u: (np.expm1(u) - u) / u**2 - gam, 1e-4, 60)
def gc_local(n):           # n independent occupants: interior rest point needs gam > min_u (n(e^u-1)-u)/u^2
    if n == 1: return 0.5, 0.0
    r = minimize_scalar(lambda u: (n * np.expm1(u) - u) / u**2, bounds=(1e-3, 20), method="bounded"); return r.fun, r.x
def unash(n, gam):         # stable rest point = larger root
    g0, u0 = gc_local(n)
    if gam <= g0: return 0.0
    return brentq(lambda u: (n * np.expm1(u) - u) / u**2 - gam, u0 if n > 1 else 1e-4, 60)
def gc_global(n):          # rest point beats the grabber who takes the whole store F at once
    if n == 1: return 0.5
    f = lambda gam: Y1(unash(n, gam), gam) / n - 1
    lo = gc_local(n)[0] * 1.0000001; return lo if f(lo) > 0 else brentq(f, lo, 1e3)

if __name__ == "__main__":
    np.set_printoptions(precision=4, suppress=True)
    print("A. no renewal: share of store taken c/(P+c), always rising; with random death slope >= 0:")
    rng = np.random.default_rng(1); P, c, x = rng.lognormal(0, 2, (3, 100000)); x = np.minimum(x, 50)
    print("   min of exp(x)-1-x c/(P+c) over 1e5 random points:", (np.expm1(x) - x * c / (P + c)).min())
    print("B. concave conversion c^a, no renewal: numeric argmax c/P vs a/(1-a)")
    for a in (.25, .5, .75):
        cc = np.exp(minimize_scalar(lambda l: -np.exp(a * l) / (1 + np.exp(l)), bounds=(-12, 12), method="bounded", options=dict(xatol=1e-10)).x); print("  ", a, cc, a / (1 - a))
    print("C. renewing house, one occupant, fixed draw")
    for gam in (.3, .5, .51, .6, 1, 2, 5, 20, 100):
        u = ustar(gam); ug = np.geomspace(1e-5, 50, 400001); k = Y1(ug, gam).argmax()
        print(f"   gam {gam:6} u* {u:.4f} (grid {ug[k]:.4f}) Y/F {Y1(u, gam) if u else 1:.4f} adaptive 1+gam {1+gam:.2f}  draw/g {(1+1/(gam*u)) if u else np.inf:.3f}  chance house dies by eating {np.exp(-u) if u else 1:.4f}")
    print("D. second route: simulation of houses (100 steps/time scale), gam=2, five draws")
    F, b, g = 1., 1., 2.
    for u in (.3, 1., ustar(2.), 3., 6.):
        c = g + b * F / u; D = rng.exponential(1 / b, 200000); E = np.full(D.size, F); got = np.zeros(D.size); t = 0.; dt = 2e-3; alive = np.ones(D.size, bool)
        while alive.any() and t < 14:
            got[alive] += c * np.minimum(dt, np.maximum(D[alive] - t, 0)) ; E[alive] += (g - c) * dt; t += dt; alive &= (E > 0) & (D > t)
        print(f"   u {u:.3f} sim {got.mean():.4f} +- {got.std()/np.sqrt(D.size):.4f} formula {Y1(u, 2.):.4f}")
    print("E. gamma-distributed house life (hazard starts at zero, k=2): always interior? Y/F at gam=.1..")
    for gam in (.05, .1, .3):
        # mean life 1 (k=2, rate 2): E[min(D,T)] = int_0^T (1+2t) e^{-2t} dt = 1 - (1+T) e^{-2T}
        u = np.geomspace(1e-4, 50, 200001); y = (1 / u + gam) * (1 - (1 + u) * np.exp(-2 * u)); print("   gam", gam, "u*", u[y.argmax()], "Y/F", y.max())
    print("F. n rivals in one house: thresholds in gam")
    for n in (1, 2, 3, 5, 10):
        print("   n", n, "rest point exists above", np.round(gc_local(n)[0], 3), " beats the grabber above", np.round(gc_global(n), 3))
    print("G. n rivals, gam=20: total taken / F, against one owner and adaptive")
    for n in (1, 2, 3, 5, 10):
        u = unash(n, 20.); print("   n", n, "Y/F", Y1(u, 20.) if u else 1., "house eaten before its own death", np.exp(-u) if u else 1.)
    print("H. best-response check for n=3, gam=20: payoff of one deviant draw against two residents")
    n, gam = 3, 20.; u = unash(n, gam); C = gam + 1 / u; c0 = C / n; dev = np.geomspace(c0 * .2, c0 * 400, 400001); d = dev + (n - 1) * c0 - gam
    with np.errstate(all="ignore"): y = np.where(d > 0, dev * -np.expm1(-1 / d), dev)
    near = (dev > .5 * c0) & (dev < 1.6 * c0); print("   resident", c0, "payoff", c0 * -np.expm1(-u), "best nearby", dev[near][y[near].argmax()], "best anywhere", dev[y.argmax()], y.max())
