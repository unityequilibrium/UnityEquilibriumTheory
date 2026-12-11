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
3. For B, K_B (the quark-mass sensitivity of nuclear binding, through the pion mass) is NOT fixed by the action or by NP1.
   Q_body is linear in K_B (element_q, a + b K_B). The published value is element dependent: Damour and Donoghue 2010 eq. 58
   (data DAMOUR_DONOGHUE_2010_BINDING) give m_hat d(-B)/d m_hat = A m_amu [0.045 - 0.036 A^(-1/3) - 0.020 (A-2Z)^2/A^2
   - 1.42e-4 Z(Z-1) A^(-4/3)], error about 29% (their eq. 49). This is K_B = -3.7 (Ti) to -4.4 (Pt): binding weakens
   strongly as the light quarks get heavier (element_q_dd). Strange-quark sensitivity of binding is not included.
3b. With the gauge couplings held at a high scale, alpha also runs through the charged-fermion thresholds:
   d ln alpha/d ln s = +(2 alpha/3 pi) sum N_c Q_f^2 = +0.0124 (one loop; light quarks perturbative, AI approximation),
   acting on the nuclear Coulomb energy (a_c from their eq. 57). EM parts of nucleon masses and electron binding ignored.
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


# ---- Binding sensitivity from Damour and Donoghue 2010 (data DAMOUR_DONOGHUE_2010_BINDING) ----
# K_B is element dependent: eq. 58 gives m_hat d(-B)/d m_hat per atomic mass, at fixed alpha, error 0.10/0.35 (eq. 49).
DD_REL_ERR = 0.10 / 0.35
A_C_MEV = 0.13 / 0.184  # Coulomb coefficient used in their eq. 57
MAMU_DD = 931.0
# One-loop alpha with the gauge coupling held at a high scale (AI reading, as for alpha_s in NP1): every charged fermion
# mass scales with s, so d ln alpha / d ln s = +(2 alpha / 3 pi) sum N_c Q_f^2 = +(2 alpha/3 pi) * 8 (heavier fermions screen
# over a shorter range, so low-energy alpha grows; light quarks treated
# perturbatively: AI approximation).
ALPHA = 1.0 / 137.035999
DLN_ALPHA = (2.0 * ALPHA / (3.0 * 3.141592653589793)) * (3 * 1.0 + 3 * 3 * 4.0 / 9.0 + 3 * 3 * 1.0 / 9.0)


def dd_binding_light_quark(z, a_mean):
    """m_hat d(-B)/d m_hat in MeV (Damour-Donoghue eq. 58 times m_A F_A = A m_amu)."""
    a = a_mean
    bracket = 0.045 - 0.036 / a ** (1 / 3) - 0.020 * (a - 2 * z) ** 2 / a**2 - 1.42e-4 * z * (z - 1) / a ** (4 / 3)
    return a * MAMU_DD * bracket


def coulomb_energy(z, a_mean):
    return A_C_MEV * z * (z - 1) / a_mean ** (1 / 3)


def element_q_dd(z, a_mean, atomic_weight, dd_scale=1.0, alpha_running=True):
    """psi charge per unit mass with the element-dependent binding sensitivity of Damour and Donoghue:
    dM/d ln s = Z m_p Q_p + N m_n Q_n + Z m_e - (2/9) B + (7/9) D_A + E_C d ln alpha/d ln s."""
    m = atomic_weight * U
    b = binding_energy(z, a_mean, atomic_weight)
    dm = (z * M_P * nucleon_q("p") + (a_mean - z) * M_N * nucleon_q("n") + z * M_E
          - 2.0 / 9.0 * b + 7.0 / 9.0 * dd_scale * dd_binding_light_quark(z, a_mean))
    if alpha_running:
        dm += coulomb_energy(z, a_mean) * DLN_ALPHA
    return dm / m


def effective_k_b(z, a_mean, atomic_weight):
    """The K_B that element_q would need to match element_q_dd without the alpha term: K_B = -D_A / B."""
    return -dd_binding_light_quark(z, a_mean) / binding_energy(z, a_mean, atomic_weight)


def microscope_pair_dd(v, dd_scale=1.0, alpha_running=True):
    q = {el: element_q_dd(Z_OF[el], v[f"{el}_mean_A"], v[f"{el}_atomic_weight"], dd_scale, alpha_running) for el in Z_OF}
    ta6v = alloy([(v["TA6V_mass_fraction_Ti"], q["Ti"]), (v["TA6V_mass_fraction_Al"], q["Al"]), (v["TA6V_mass_fraction_V"], q["V"])])
    ptrh = alloy([(v["PtRh10_mass_fraction_Pt"], q["Pt"]), (v["PtRh10_mass_fraction_Rh"], q["Rh"])])
    return ta6v, ptrh
