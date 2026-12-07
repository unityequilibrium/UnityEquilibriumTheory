"""Wave UP1 (topic 0.2): how far must gas be lifted for it to condense at t_cool/t_ff ~ 10?

Question (author 2026-12-07: "เทียบเส้นใยแนวรัศมี", then "คำนวณเลย"; the question is an AI choice following FC1).
SH1-FC1 explained the threshold ~10 with flat, radially thin sheets whose field lies along them; observed Halpha and
molecular filaments are mostly radial, narrow and trail rising bubbles (Fabian et al. 2008; McDonald et al. 2010;
Russell et al. 2019 [recall]). A radial filament is long in r and thin across, so its buoyancy factor f = k_h^2 / k^2
is ~1 and the flat-sheet route does not apply. The field's alternative: bubbles lift low-entropy gas, which then
starts with a large over-density (McNamara et al. 2016; Voit et al. 2017 [recall]); large-amplitude perturbations
condense at higher t_cool/t_ff (Choudhury, Sharma & Quataert 2019 [recall]). This wave asks how large a lift that
takes in the SC1 atmosphere. Not UET-distinct. Mapping (hot store -> cold income, as PT1): AI, from the field.

Model [AI derivation; AI choices marked]: gas lifted adiabatically from r1 to the release radius r = 1 (lift factor
u = 1 / r1) keeps the entropy of r1, K ~ r^alpha_K, so in pressure balance it starts with
    1 + delta0 = u^(3 alpha_K / 5)      (u = 2: delta0 = 0.58),
and is released at rest (AI choice; gas still rising would do better). Then the SH1 parcel: no geometric
compression, buoyancy factor f = 1 (radial filament), and either no drag or the SC1 drag C = 0.75 on a blob of radius
a0 (5e-3 r0, 50 pc at 10 kpc, close to the ~70 pc width of Perseus filaments [recall]; drag along a filament's axis
would be smaller, so the two cases bracket it). Criteria as SC1 (delta >= 1e4 before r = 0.05).
Results [AI derivation; checked in core/05_tests/physics/test_uplift.py]
1. Threshold R_crit (t_cool/t_ff of the ambient gas at the release radius) against lift factor u:
   no drag: u = 1.05, 1.2, 1.5, 2, 3, 5, 10 give 0.64, 0.92, 1.37, 2.05, 3.3, 5.7, 11.6;
   with drag (a0 = 5e-3): 1.5, 3.1, 5.5, 8.7, 13.4, 20.5, 34.3.
2. Lift factor for R_crit = 10 (20, 30): no drag 8.6 (17, 26); with drag on a blob of a0 = 1e-3, 5e-3, 2e-2 r0
   (10, 50, 200 pc at 10 kpc): 1.37 (2.1, 3.1), 2.2 (4.8, 8.3), 4.3 (10, 17). So without drag the lift must be
   large (gas from ~1/9 of the radius), while a filament tens of pc wide that falls back against drag condenses at
   t_cool/t_ff ~ 10 after a lift of about 1.4-2.2 in radius. The drag law decides the answer; it is the weak point.
   Inference (not computed): lifts of ~2 are of the size suggested by cold and metal-rich gas found out to the radius
   of the bubbles (McNamara et al. 2016; Kirkpatrick & McNamara 2015 [recall]); a numerical comparison needs a Test Card.
Numbers: topics/0.2_Black_Hole_Physics/Result/up1_uplift_2026-12-07.json (script
core/03_lanes/persistence/up1_uplift_scan.py).

Where it fails: one parcel released at rest; drag law of a sphere; no conduction (FC1: along-field conduction does
not cross a radial filament's width), magnetic support or mixing; power-law atmosphere and SC1 criteria.
"""

from __future__ import annotations

from math import exp, log

from scipy.optimize import brentq

import uet_shell_modes as sh
import uet_spherical_compression as sc


def contrast_from_lift(u: float, alpha_k: float = sc.ALPHA_K) -> float:
    """delta0 of gas lifted by a factor u in radius, keeping its entropy, in pressure balance."""
    return u ** (0.6 * alpha_k) - 1.0


def lift_threshold(u: float, drag: bool = False, a0: float = sc.A0, n_iter: int = 25) -> float | None:
    """Result 1: largest ambient t_cool/t_ff at the release radius at which the lifted gas condenses."""
    d0 = contrast_from_lift(u)
    if drag:
        return sc.critical_ratio(0.0, sph=0.0, c=sc.C_DRAG, a0=a0, delta0=d0, n_iter=n_iter, lo=1e-2, hi=1e4)
    return sh.sheet_critical_ratio(1.0, delta0=d0, n_iter=n_iter, lo=1e-2, hi=1e4)


def lift_for_ratio(target: float = 10.0, drag: bool = False, a0: float = sc.A0) -> float:
    """Result 2: lift factor u at which the threshold equals `target`."""
    g = lambda lu: log(lift_threshold(exp(lu), drag, a0, n_iter=20) or 1e-2) - log(target)  # noqa: E731
    return exp(brentq(g, log(1.01), log(100.0), xtol=2e-3))
