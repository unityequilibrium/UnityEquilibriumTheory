"""Wave NP2 (core, matter sector): psi charge of real materials in route B and the MICROSCOPE Eotvos signal.

Question: with the nucleon psi charge of wave NP1, what psi charge per unit mass does a real body carry, how much do two
materials differ, and how does that change the reading of the old nucleon-number lane (T005, T016, T019)?

[AI derivation; core/05_tests/physics/test_material_psi_charge.py]
1. Feynman-Hellmann for a whole atom: d M / d ln s = Z dm_p + N dm_n + Z m_e - dB, with dm_N = m_N Q_N and the nuclear
   binding energy B = Z m_p + N m_n + Z m_e - M (atomic mass, electron binding ignored: below 1e-3 of B).
2. Every QCD energy has the form E = Lambda_3 f(m_q / Lambda_3); with d ln Lambda_3/d ln s = 2/9 (NP1) its charge is
   Q_E = 2/9 + (7/9) K_E, K_E = d ln E / d ln m_q at fixed Lambda_3. For the nucleon K = sum_q f_q (light quarks).
   Proton and neutron differ (f_u, f_d from Hoferichter et al. 2015 eq. 23; f_s = sigma_s/m_N from FLAG 2024).
   The electron charge is 1.
3. For B, K_B (the quark-mass sensitivity of nuclear binding, through the pion mass) is NOT fixed by the action or by NP1:
   it is a published nuclear-physics number (Damour and Donoghue 2010 [recall]) not yet taken in. Q_body is linear in K_B,
   so results are given as a + b K_B; K_B = 0 means binding scales with Lambda_3 only.
4. Charge per unit mass Q_body = (dM/d ln s)/M. With the normalisation of the old lane (m_chi = m_N, AI choice kept so the
   g_c bounds compare), the Eotvos parameter is eta = alpha Q_source (Q_1 - Q_2) Phi, the old lane being Q -> eps = N m_N/M.
   The bound on alpha scales as eps_E d_eps / (Q_E dQ) and on g_c as its square root.
Nearest known theory: dilaton charges of Damour and Donoghue 2010. Not UET-distinct.
"""

from __future__ import annotations

import importlib

npc = importlib.import_module("core.03_lanes.scalar_tensor.uet_nucleon_psi_charge")

# CODATA 2018 masses in MeV [recall]
M_P, M_N, M_E, U = 938.27208816, 939.56542052, 0.51099895000, 931.49410242
# Hoferichter et al. 2015 eq. 23; FLAG 2024 sigma_s (Nf = 2+1+1); data SIGMA_TERMS_2015_2024
F_UD = {"p": 20.8e-3 + 41.1e-3, "n": 18.9e-3 + 45.1e-3}
SIGMA_S = 41.0
Z_OF = {"Ti": 22, "Al": 13, "V": 23, "Pt": 78, "Rh": 45}


def nucleon_q(kind, sigma_s=SIGMA_S):
    m = M_P if kind == "p" else M_N
    return npc.nucleon_charge(m * F_UD[kind] + sigma_s, m)


def binding_q(k_b):
    return 2.0 / 9.0 + 7.0 / 9.0 * k_b


def binding_energy(z, a_mean, atomic_weight):
    return z * M_P + (a_mean - z) * M_N + z * M_E - atomic_weight * U


def element_q(z, a_mean, atomic_weight, k_b=0.0):
    """psi charge per unit mass of a natural element."""
    m = atomic_weight * U
    b = binding_energy(z, a_mean, atomic_weight)
    dm = z * M_P * nucleon_q("p") + (a_mean - z) * M_N * nucleon_q("n") + z * M_E - b * binding_q(k_b)
    return dm / m


def element_q_parts(z, a_mean, atomic_weight):
    """Q = a + b K_B."""
    a = element_q(z, a_mean, atomic_weight, 0.0)
    return a, element_q(z, a_mean, atomic_weight, 1.0) - a


def alloy(parts):
    tot = sum(w for w, _ in parts)
    return sum(w * q for w, q in parts) / tot


def microscope_pair(v, k_b=0.0):
    """Q of TA6V and PtRh10 from the T016 composition rows v."""
    q = {el: element_q(Z_OF[el], v[f"{el}_mean_A"], v[f"{el}_atomic_weight"], k_b) for el in Z_OF}
    ta6v = alloy([(v["TA6V_mass_fraction_Ti"], q["Ti"]), (v["TA6V_mass_fraction_Al"], q["Al"]), (v["TA6V_mass_fraction_V"], q["V"])])
    ptrh = alloy([(v["PtRh10_mass_fraction_Pt"], q["Pt"]), (v["PtRh10_mass_fraction_Rh"], q["Rh"])])
    return ta6v, ptrh


def bound_ratio_alpha(eps_e, d_eps, q_e, d_q):
    """alpha_max(route B) / alpha_max(old lane) at equal geometry and eta limit."""
    return (eps_e * d_eps) / (q_e * d_q)


def element_parts(z, a_mean, atomic_weight):
    """Pieces of Q relative to a pure nucleon charge: electrons, n-p difference, binding at K_B = 0."""
    m = atomic_weight * U
    b = binding_energy(z, a_mean, atomic_weight)
    qp = nucleon_q("p")
    return {"electrons": z * M_E * (1.0 - qp) / m,
            "neutron_minus_proton": (a_mean - z) * M_N * (nucleon_q("n") - qp) / m,
            "binding_K0": -b * (binding_q(0.0) - qp) / m}
