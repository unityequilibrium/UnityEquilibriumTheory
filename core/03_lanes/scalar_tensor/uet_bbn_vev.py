"""Wave BV1 (core, matter sector): can route B give the Higgs-vev uplift at BBN that the field uses to ease the lithium problem?

Field: Feng, Luo, Kajino, Sun & Shima 2026 (2609.18168) run a full BBN network with v_BBN / v_0 free, holding the
strong scale and G fixed (m_e, m_q, the n-p mass difference and G_F scale with v). A 0.2% uplift partly eases the
cosmic Li problem while keeping the CMB baryon density; 1.58% brings 4He (EMPRESS), D and Li together but needs a
different baryon density. Fung et al. 2021 (2102.11257, axi-Higgs) use about 1%; Mori & Kusakabe 2019 (1901.03943)
find Li consistent for delta m_q / m_q = (4-8)e-3.

[AI derivation; core/05_tests/physics/test_uet_bbn_vev.py]
1. Route B (author, 2026-12-11): the vev and every SM mass carry s(psi) = exp(beta_s psi / M). Lambda_QCD then
   carries s^(2/9) through the quark thresholds (NP3, uet_mu_route_b). The field's "v uplift at fixed strong scale"
   is the dimensionless change Delta ln(v / Lambda_QCD) = (1 - 2/9) Delta ln s = (7/9) beta_s Delta psi / M.
   (Route B also shifts v / M_P by Delta ln s; the field's runs hold G fixed, so this is the part they do not vary.)
2. Field excursion since BBN: with V >= 0, |d psi / dN| <= sqrt(6 Omega_psi) M (wave ME1). BBN (T about 0.07 MeV,
   after e+e- annihilation [recall]) to today is Delta N = ln(T_BBN / T_0), T_0 = 2.7255 K [recall]: about 19.5
   e-folds, so |Delta psi| <= 47.8 M with Omega_psi <= 1.
3. At the T051 bound beta_s <= 8.8e-6: |Delta ln(v / Lambda_QCD)| <= 3.3e-4, six times below the 0.2% partial easing
   and 48 times below 1.58%.
Result: route B cannot give the BBN vev uplift the field uses for lithium. Since Omega_psi <= 1 is generous (BBN bounds
Delta N_eff), the real cap is lower. Not UET-distinct; the field's own reading (stellar depletion, Fields & Olive)
is untouched.
"""

from __future__ import annotations

import importlib
import math

me = importlib.import_module("core.03_lanes.scalar_tensor.uet_me_recombination")

K_B_EV = 8.617333262e-5  # eV / K [recall, CODATA]
T0_EV = 2.7255 * K_B_EV
T_BBN_EV = 0.07e6
LAMBDA_QCD_CHARGE = 2.0 / 9.0  # NP3: Lambda_QCD ~ s^(2/9) when all six quark masses carry s


def z_bbn(t_bbn_ev=T_BBN_EV):
    """1 + z = T / T_0 (adiabatic after e+e- annihilation)."""
    return t_bbn_ev / T0_EV - 1.0


def max_dln_v_over_lqcd(beta_s=me.BETA_S_T051, omega_max=1.0, t_bbn_ev=T_BBN_EV):
    return (1.0 - LAMBDA_QCD_CHARGE) * me.max_dln_me(beta_s, omega_max, z_bbn(t_bbn_ev))


def summary() -> dict:
    cap = max_dln_v_over_lqcd()
    return {"z_bbn": z_bbn(), "efolds": math.log1p(z_bbn()), "max_dpsi_M": me.max_dpsi(1.0, z_bbn()),
            "max_dln_v_over_lqcd": cap, "ratio_partial_0p2pct": 0.002 / cap, "ratio_full_1p58pct": 0.0158 / cap}


if __name__ == "__main__":
    import json

    print(json.dumps(summary(), indent=2))
