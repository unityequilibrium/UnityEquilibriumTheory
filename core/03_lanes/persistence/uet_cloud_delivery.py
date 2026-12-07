"""Wave CD1 (topic 0.2): how do cold clouds lose the spin that keeps them from falling onto the hole?

Question (author 2026-12-07: "Cloud delivery", then "คำนวณเลย"; the question is an AI choice following CF1). CF1 found
the hole needs only ~1e-3 of the gas that cools (eta = 0.1); PT1 found condensation at t_cool/t_ff ~ 10 needs pc to
tens-of-pc blobs. Clouds keep the angular momentum of the turbulent gas they condense from, so they orbit instead of
falling. Three routes are sized: falling straight in by chance, cancelling spin in collisions, and losing it to drag.

Field: chaotic cold accretion, collisions between clouds, filaments and a clumpy torus cancel angular momentum
(Gaspari, Ruszkowski, Oh 2013, 1301.3130; Gaspari, Temi, Brighenti 2017, 1608.08216, collisional mean free path
~100 pc inside ~500 pc, pressure torques beyond [abstracts]); cold gas crossing 1 kpc has nearly isotropic angular
momentum, cancelling on a dynamical time (Prasad, Sharma, Babul 2017, 1611.02710 [abstract]); collisional cascades
carry gas from ~10 pc to sub-pc (Faber & Dehnen 2018, 1804.08499 [abstract]); cloud drag C v^2 3/(8a) as in
Pizzolato & Soker 2005 [recall]. The field has the picture from simulations; the wave gives closed forms for each
route. Not UET-distinct. Mapping (income reaching the hole, PT1 blob = cloud): AI.

Set-up (AI choices): potential Phi = v_c^2 ln r - G M / r (flat circular speed plus the hole); a cloud released at r
with an isotropic Gaussian velocity of 1D dispersion sigma (inherited turbulence); "captured" when its pericentre is
inside r_cap. Units kpc, km/s, M_sun.

Results [AI derivation; checked in core/05_tests/physics/test_cloud_delivery.py]
1. The effective potential Phi + j^2/(2 r^2) has a single minimum here, so a cloud reaches r_cap iff
   v_t^2 <= r_cap^2 (2 dPhi + v_r^2) / (r^2 - r_cap^2), dPhi = Phi(r) - Phi(r_cap). Averaging over Gaussian v_r and
   Rayleigh v_t gives the closed form
       P_ball = 1 - exp(-A) / sqrt(1 + 2 B sigma^2),  B = r_cap^2 / (2 sigma^2 (r^2 - r_cap^2)),  A = 2 B dPhi.
   Clouds keep their orbits, so this is the whole ballistic share.
2. Collisions (toy): if n clouds merge inelastically, their mean specific angular momentum is a random walk; with
   isotropic j of 1D spread sigma_j = r sigma sqrt(2/3) the merged share below j_cap follows a Maxwell law with scale
   sigma_j / sqrt(n). n_needed is the group size that puts the share at the CF1 fraction.
3. Drag: a cloud of radius a and density contrast chi slows as v0 / (1 + t / t_d), t_d = 8 chi a / (3 C v0). It forgets
   its orbit within one orbit (t_d < 2 pi r / v_c with v0 = v_c) outside r_stop = 4 chi a / (3 pi C), so drag lets it sink
   with the hot gas, without a centrifugal barrier, down to r_stop (if the hot gas has no net rotation).
3b. A PT1 blob (radius a0, contrast 2) that condenses at fixed mass shrinks as chi^(-1/3), so a chi grows as
   chi^(2/3) and r_stop moves out.
4. Numbers (v_c = 300, sigma = 150 km/s, M = 1e9 M_sun, C = 0.75; AI round values): the hole's sphere of influence
   G M / v_c^2 = 48 pc.
   - Released at 10 kpc: ballistic share reaching 48 pc, 1 pc, 0.01 pc = 5.9e-4, 2.3e-6, 1.9e-8; clouds that must
     merge to put 1e-3 there: 14, 3.6e3, 4.2e5.
   - Released at 1 kpc: 0.037, 2.2e-4, 1.9e-6; merging groups 1, 37, 4.2e3.
   - Drag: PT1 blobs of 3, 10, 40 pc condensed to chi = 3e3 (warm 1e4 K gas in pressure balance) keep moving with the
     hot gas down to r_stop = 0.44, 1.5, 5.9 kpc (chi = 100: 46, 154, 614 pc).
   So the outer kpc is crossed with the hot gas (drag), the step to the sphere of influence is easy (4% from 1 kpc,
   well above the ~1e-3 CF1 needs), and the hard step is the last one, from ~50 pc to sub-pc: it needs thousands of
   clouds to merge their spin (or a disc), the collisional cascade of Faber & Dehnen 2018.

Where it fails: one release radius and an isotropic Gaussian velocity; no cloud destruction, evaporation, star formation
or hot-gas rotation; the collision model is a random walk of merged angular momentum, not hydrodynamics; r_cap, chi and
a are not known per system (they are research questions, here ranges).
"""

from __future__ import annotations

from math import erf, exp, expm1, log, log1p, pi, sqrt

G = 4.30091e-6  # kpc (km/s)^2 / M_sun


def phi(r: float, v_c: float, m_bh: float) -> float:
    return v_c * v_c * log(r) - G * m_bh / r


def capture_speed2(v_r: float, r: float, r_cap: float, v_c: float, m_bh: float) -> float:
    """Result 1: largest tangential speed^2 that still reaches r_cap."""
    return r_cap**2 * (2.0 * (phi(r, v_c, m_bh) - phi(r_cap, v_c, m_bh)) + v_r**2) / (r**2 - r_cap**2)


def ballistic_fraction(r: float, r_cap: float, v_c: float, sigma: float, m_bh: float) -> float:
    b = r_cap**2 / (2.0 * sigma**2 * (r**2 - r_cap**2))
    a = 2.0 * b * (phi(r, v_c, m_bh) - phi(r_cap, v_c, m_bh))
    # 1 - exp(-A) / sqrt(1 + 2 B sigma^2), written to keep precision when both terms are tiny
    return -expm1(-a - 0.5 * log1p(2.0 * b * sigma**2))


def influence_radius(v_c: float, m_bh: float) -> float:
    return G * m_bh / (v_c * v_c)


def maxwell_cdf(x: float, scale: float) -> float:
    """P(|j| < x) for a 3D isotropic Gaussian vector with component spread scale."""
    z = x / scale
    return erf(z / sqrt(2.0)) - sqrt(2.0 / pi) * z * exp(-0.5 * z * z)


def merged_share(n: float, j_cap: float, sigma_j: float) -> float:
    return maxwell_cdf(j_cap, sigma_j / sqrt(n))


def group_size_needed(f_need: float, j_cap: float, sigma_j: float) -> float:
    """Result 2: n with merged_share(n) = f_need (bisection in log n)."""
    lo, hi = 0.0, 80.0
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        if merged_share(exp(mid), j_cap, sigma_j) < f_need:
            lo = mid
        else:
            hi = mid
    return exp(0.5 * (lo + hi))


def drag_speed(t: float, v0: float, chi: float, a: float, c_drag: float = 0.75) -> float:
    """Result 3: v(t) under quadratic drag; a and v0 t in the same length unit."""
    return v0 / (1.0 + t / (8.0 * chi * a / (3.0 * c_drag * v0)))


def drag_stop_radius(chi: float, a: float, c_drag: float = 0.75) -> float:
    return 4.0 * chi * a / (3.0 * pi * c_drag)


def condensed_stop_radius(a0: float, chi0: float, chi: float, c_drag: float = 0.75) -> float:
    """Result 3b: r_stop after a blob of radius a0 and contrast chi0 condenses to contrast chi at fixed mass."""
    return drag_stop_radius(chi, a0 * (chi0 / chi) ** (1.0 / 3.0), c_drag)


def example() -> dict:
    v_c, sigma, m = 300.0, 150.0, 1e9
    r_inf = influence_radius(v_c, m)
    out = {"r_influence_pc": 1e3 * r_inf, "release": {}, "condensed_drag_stop_pc": {}}
    for r in (10.0, 1.0):
        sigma_j = r * sigma * sqrt(2.0 / 3.0)
        rows = {}
        for label, rc in (("r_influence", r_inf), ("1 pc", 1e-3), ("0.01 pc", 1e-5)):
            j_cap = r * sqrt(capture_speed2(0.0, r, rc, v_c, m))
            rows[label] = {"ballistic": ballistic_fraction(r, rc, v_c, sigma, m),
                           "group_size_for_1e-3": max(1.0, group_size_needed(1e-3, j_cap, sigma_j))}
        out["release"][f"{r} kpc"] = rows
    for a0_pc in (3.0, 10.0, 40.0):
        out["condensed_drag_stop_pc"][a0_pc] = {chi: 1e3 * condensed_stop_radius(a0_pc * 1e-3, 2.0, chi)
                                                for chi in (1e2, 3e3, 1e5)}
    return out


if __name__ == "__main__":
    import json
    print(json.dumps(example(), indent=1, default=str))
