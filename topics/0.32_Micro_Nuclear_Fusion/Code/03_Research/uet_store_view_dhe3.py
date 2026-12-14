"""What does UET say about holding heat in the D-He3 plasma? (topic 0.32, 2026-12-14).

SUMMARY_DHE3_ROUTE_GAP_2026-12-14.md found the hardest step: high beta with tokamak-class heat confinement. This wave
asks what UET's own records say about it, in the author's frame (core/AUTHOR_PROPOSITION.md section 2):
behaviour = energy flowing through; capital (store) = T D, free energy above equilibrium; burn = T Sigma;
steady state = capital in equals capital burned (OS1, C_L3_ONE_STORE: dF = [inflow - P(F)] dt + ...); lifetime
tau = integral dF / P(F) (C_B7_FREE_ENERGY_BURN, C_L3_BURN_LAW_SELECTION).

Physics in words:
  - The hot plasma is a store: free energy held far above the wall's temperature. Fusion of charged products is the
    inflow; heat leaking across the field (transport) plus radiation is the burn. Ignition is the steady state
    "inflow = burn", which is the Lawson condition in the field's words.
  - The usable part of a heat store at T0 against a divider at Tc is C[(T0 - Tc) - Tc ln(T0/Tc)]
    (C_L3_ENTROPY_DIVIDER). With T0 = 100 keV and a 300 K wall, almost all of the heat is usable, so UET's store
    equals the field's stored energy W to a few parts per million [expected before the number].
  - The burn function P(F) is where the leak rate chi lives. The parent action (fields Phi and chi, the portal) has
    nothing about plasma transport, so it cannot fix P(F); like the pipe-flow rates of C_PUFF_STORE_TRANSITION,
    the rate must come from experiment or plasma theory.
  - What the store law does give: a steady store F* of dF/dt = I(F) - P(F) persists against small kicks only if the
    burn rises faster than the inflow, P'(F*) > I'(F*) [standard fixed-point stability; AI derivation inside the
    store law]. In the field this is the thermal stability of a burning plasma.
Method: at fixed density (beta 0.5 operating point of the 66 cm, 10 T, R 0.9 device, one temperature), store F ~ W
~ T, so the exponents are logarithmic slopes in T. Inflow exponent h = d ln(P_ch - P_x - P_cyc) / d ln T from the
earlier waves' formulas. Burn exponent m = 1 + d ln chi / d ln T at fixed n and B: Bohm chi ~ T (m = 2), gyro-Bohm
chi ~ T^1.5 (m = 2.5), classical chi ~ T^-1/2 (m = 0.5) [field scalings, recall]. Persistence (stability) if m > h.
Nearest theory: zero-dimensional burn stability of fusion plasmas (field) and Prigogine's open-system balance.
Not UET-distinct: the store view reproduces the field's balance and adds no transport physics.
Note: Doc/NOTE_UET_STORE_VIEW_DHE3_2026-12-14.md.
"""
import math
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dhe3_cyclotron as cy
import dhe3_lawson_size as ls
import proton_orbit_channeling_dhe3 as po

K_B_EV = 8.617333262e-5

def exergy_fraction(t0_ev, tc_ev):
    """Usable share of a heat store (constant heat capacity) against a divider at tc (C_L3_ENTROPY_DIVIDER)."""
    return ((t0_ev - tc_ev) - tc_ev * math.log(t0_ev / tc_ev)) / t0_ev

def net_inflow(t, n_i, b, r, a):
    """Charged fusion power minus X-rays minus cyclotron, W/m^3, at fixed ion density."""
    h = cy.heating_per_m3(t, n_i)
    return h - cy.cyclotron_per_m3(t, 1.5 * n_i, b, r, a)

def inflow_exponent(t, n_i, b, r, a, d=1e-3):
    lo, hi = net_inflow(t * (1 - d), n_i, b, r, a), net_inflow(t * (1 + d), n_i, b, r, a)
    if lo <= 0 or hi <= 0:
        return float("nan")
    return (math.log(hi) - math.log(lo)) / (math.log(1 + d) - math.log(1 - d))

if __name__ == "__main__":
    tc = 300 * K_B_EV
    print(f"check: exergy fraction -> 0 when the divider is as warm as the store: {exergy_fraction(1.0, 1.0):.2e};"
          f" small gap (T0 = 1.01 Tc) ~ (gap)^2/(2 T0^2) = {exergy_fraction(1.01, 1.0):.3e} vs {0.01**2/2/1.01**2:.3e}")
    for t_kev in (10, 100):
        f = exergy_fraction(t_kev * 1e3, tc)
        print(f"store at {t_kev} keV against a 300 K wall: usable share {f:.7f} (1 - share = {1 - f:.1e})")

    b, r = 10.0, 0.9
    a = 12 * po.rho(14.7e3, po.M_P, 1, b)
    n_i = cy.n_from_beta(100, b, 0.5)
    print(f"\nfixed-density device: B {b} T, R {r}, radius {a:.3f} m, n_i {n_i:.2e} m^-3 (beta 0.5 at 100 keV)")
    print(" T (keV) | net inflow (W/m^3) | inflow exponent h | stable with classical (m 0.5)? | Bohm (m 2)? | gyro-Bohm (m 2.5)?")
    for t in (40, 50, 60, 70, 80, 90, 100, 120):
        p = net_inflow(t, n_i, b, r, a)
        h = inflow_exponent(t, n_i, b, r, a)
        if p <= 0 or math.isnan(h):
            print(f"   {t:4d} | {p:.2e} | net inflow <= 0, no burning steady state")
            continue
        print(f"   {t:4d} | {p:.2e} | {h:5.2f} | {'yes' if 0.5 > h else 'no'} | {'yes' if 2 > h else 'no'} | {'yes' if 2.5 > h else 'no'}")
