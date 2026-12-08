"""Wave SC2 (topic 0.2): with the compression cutoff at its physical value, how big must a seed be to give 10?

Question (author 2026-12-07: "อะไรทำให้ก้อนไม่แตก", then "คำนวณเลย"; the question is an AI choice following SC1).
SC1 found that Singh & Sharma's threshold t_cool/t_ff ~ 10 needs the compression cutoff beta = 0.012-0.064, i.e. a
blob that keeps being compressed until it has met 16-86 times its own mass, while the cutoff their own motivation
gives (mixing after meeting about its own mass; Klein, McKee & Colella 1994 [recall]) is beta ~ 1, which gives ~1.
A bigger blob meets less gas per unit of its own mass on the way in (swept mass ~ a^2, own mass ~ a^3), so it is
compressed for longer. This wave fixes beta at 1 and asks how large the seed must be for the threshold to reach 10,
and compares that size with the region it falls through. Field: Singh & Sharma 2015 (1409.1220, eqs. 22-24 and Table 1
[full text]) found the same trend with blob size at fixed beta. Not UET-distinct. Mapping: AI, from the field (as SC1).

Model: the SC1 equations (core/03_lanes/persistence/uet_spherical_compression.py), unchanged; only the seed radius a0
(units of the release radius r0) and beta are varied.

Results [AI derivation; checked in core/05_tests/physics/test_seed_size.py]
1. Without drag, a0 enters only through mu = M_encr / M ~ 1 / a0, so the motion depends on beta / a0 alone:
   (a0, beta) and (k a0, k beta) give the same blob. With drag (C = 0.75) bigger blobs also fall more freely.
2. At beta = 1 the threshold rises with seed size: a0 = 0.01, 0.03, 0.1, 0.2, 0.3, 0.5 r0 give R_crit = 1.0, 1.1,
   1.6, 2.6, 4.0, 8.7. R_crit = 10 needs a0 = 0.54 r0 (no drag 0.57, q = 0.5 0.69); at beta = 0.3, 0.15 r0; at
   beta = 3 it is not reached for any a0 <= r0 (R_crit 4.2 at a0 = r0).
3. So with the physical cutoff, 10 needs a seed about half the radius it falls from: 5-20 kpc for release at 10-40 kpc.
   That breaks the model's own assumption a << r (a lone blob in a smooth atmosphere); such a seed is a large-scale
   (low-l, shell-like) perturbation of the atmosphere itself. The cloud that condenses from it near r_end has
   a ~ 0.005 r0 (about 50 pc for r0 = 10 kpc).
   Inference (not computed): the threshold near 10 seen in simulations and data then points to large-scale
   perturbations (uplift by bubbles, sloshing) rather than small blobs, consistent with the field's picture of
   condensation along uplifted filaments (McNamara et al. 2016 [recall]); testing this needs a shell or low-l model.
Numbers: topics/0.2_Black_Hole_Physics/Result/sc2_seed_size_2026-12-07.json (script
core/03_lanes/persistence/sc2_seed_size_scan.py).

Where it fails: everything SC1 lists, and the blob model is used at a0 ~ r0 where it is no longer valid (it is the
model's answer that is reported, read as a sign that small blobs cannot do it); the drag and mixing laws are the
source's, the criteria are AI choices.
"""

from __future__ import annotations

from math import exp, log

from scipy.optimize import brentq

import uet_spherical_compression as sc


def seed_size_for_ratio(target=10.0, beta=1.0, lo=3e-3, hi=1.0, **kw):
    """Result 2: seed radius (units of r0) at which the threshold equals `target` for a fixed beta."""
    g = lambda la: log(sc.critical_ratio(beta, a0=exp(la), n_iter=22, **kw) or 1e3) - log(target)  # noqa: E731
    return exp(brentq(g, log(lo), log(hi), xtol=2e-3))


def condensed_state(R0, beta, **kw):
    """Radius, blob radius (units of r0) and swept mass when delta reaches 1e4; None if it does not condense."""
    out, sol = sc.evolve(R0, beta, **kw)
    if out != "condensed":
        return None
    _, p = sc.profile(kw.get("q", 1.0), kw.get("alpha_k", sc.ALPHA_K))
    r, s = sol.y[0][-1], sol.y[2][-1]
    a = kw.get("a0", sc.A0) * ((1.0 + kw.get("delta0", sc.DELTA0)) / exp(-0.6 * s)) ** (1.0 / 3.0) * r ** (p / 3.0)
    return {"r": float(r), "a": float(a), "mu": float(sol.y[3][-1])}
