"""Wave NP1 (core, matter sector): how much of the nucleon mass psi reaches in route B.

Question (core/NUCLEON_PSI_PLAN_2026-12-10.md): Theory Card 1b scales every fermion mass by s(psi) and leaves the gauge
sector as given. The nucleon's mass is mostly gluon energy. What is its psi charge Q_N = d ln m_N / d ln s?

Physics (plain): psi reaches the light-quark part of the nucleon mass directly (sigma terms) and the gluon part through
the heavy quarks: with the strong coupling held at a high scale (AI reading of 'gauge as given'), the low-energy scale
Lambda_3 depends on where c, b and t drop out of the running, so it moves when their masses move.

[AI derivation; core/05_tests/physics/test_nucleon_psi_charge.py]
1. One-loop running with beta0(nf) = 11 - 2 nf/3 and continuous alpha_s at each heavy-quark mass gives
   Lambda_3 = Lambda_6^(7/9) (m_c m_b m_t)^(2/27); so d ln Lambda_3 / d ln m_Q = 2/27 per heavy quark and 2/9 for all three
   (closed form; checked by integrating the running numerically).
2. Feynman-Hellmann: d m_N / d ln s = sum over all quarks of sigma_q = m_q <N|qbar q|N>. Heavy-quark sigma terms follow
   from the trace anomaly, sigma_Q = (2/27)(m_N - sigma_light) (Shifman, Vainshtein and Zakharov 1978) - the same 2/27,
   a second route.
3. Hence Q_N = 2/9 + (7/9) sigma_light / m_N with sigma_light = sigma_piN + sigma_s. The electron has Q_e = 1.
   Limits: sigma_light -> 0 gives 2/9; sigma_light -> m_N gives 1.
4. sigma_light is NOT fixed by the action: it is measured (pion-nucleon scattering) or computed (lattice QCD), and the
   two disagree. Published inputs (data SIGMA_TERMS_2015_2024): scattering sigma_piN = 59.1(3.5) (Hoferichter et al. 2015);
   FLAG 2024 sigma_piN = 60.9(6.5) (Nf=2+1+1) or 42.2(2.4) (Nf=2+1), sigma_s = 41.0(8.8) or 44.9(6.4). The three sets give
   Q_N = 0.305, 0.307, 0.294; the sigma dispute moves Q_N by about 0.013. Hoferichter et al. eq. 24 quote the same
   combination 2/9 + (7/9)(f_u + f_d + f_s) = 0.305(9) (a published second route).
Not included: two-loop running, isospin (proton vs neutron), electromagnetic and nuclear binding (NP2).

Consequence (AI): in route B psi reaches about 30%, not all, of the nucleon mass, and all of the electron mass. The old
nucleon-number lane (T005, T016, T019, MR1) assumed Q_N = 1, Q_e = 0. Nearest known theory: dilaton couplings to matter
(Damour and Donoghue 2010). Not UET-distinct.
"""

from __future__ import annotations

import math

from scipy.integrate import solve_ivp

M_NUCLEON_MEV = 938.92


def beta0(nf):
    return 11.0 - 2.0 * nf / 3.0


def lambda3_closed(lambda6, mc, mb, mt):
    return lambda6 ** (7.0 / 9.0) * (mc * mb * mt) ** (2.0 / 27.0)


def lambda6_from_alpha(alpha_uv, mu_uv):
    return mu_uv * math.exp(-2.0 * math.pi / (beta0(6) * alpha_uv))


def run_alpha(alpha_uv, mu_uv, mu_low, masses, rtol=1e-12):
    """Integrate d(1/alpha)/d ln mu = beta0(nf)/(2 pi) downward from mu_uv with nf set by the heavy masses (c, b, t)."""
    mc, mb, mt = masses
    edges = sorted([mu_low, mc, mb, mt, mu_uv], reverse=True)
    inv = 1.0 / alpha_uv
    for hi, lo in zip(edges[:-1], edges[1:]):
        if hi <= mu_low:
            break
        lo = max(lo, mu_low)
        mid = math.sqrt(hi * lo)
        nf = 3 + sum(1 for m in (mc, mb, mt) if mid > m)
        sol = solve_ivp(lambda t, y: [beta0(nf) / (2.0 * math.pi)], (math.log(hi), math.log(lo)), [inv],
                        method="RK45", rtol=rtol, atol=1e-14)
        inv = sol.y[0, -1]
    return 1.0 / inv


def lambda3_numeric(alpha_uv, mu_uv, masses, mu_low=None):
    """Lambda_3 from the running coupling at a scale below m_c: Lambda_3 = mu exp(-2 pi / (beta0(3) alpha))."""
    mu = mu_low if mu_low is not None else 0.5 * masses[0]
    a = run_alpha(alpha_uv, mu_uv, mu, masses)
    return mu * math.exp(-2.0 * math.pi / (beta0(3) * a))


def heavy_sigma(m_n, sigma_light):
    """SVZ: sigma_Q = (2/27)(m_N - sigma_light) per heavy quark."""
    return 2.0 / 27.0 * (m_n - sigma_light)


def nucleon_charge(sigma_light, m_n=M_NUCLEON_MEV):
    """Q_N = d ln m_N / d ln s = 2/9 + (7/9) sigma_light/m_N."""
    return 2.0 / 9.0 + 7.0 / 9.0 * sigma_light / m_n


def nucleon_charge_feynman_hellmann(sigma_light, m_n=M_NUCLEON_MEV, n_heavy=3):
    return (sigma_light + n_heavy * heavy_sigma(m_n, sigma_light)) / m_n


def mu_ratio_charge(q_n, q_e=1.0):
    """d ln (m_p/m_e) / d ln s."""
    return q_n - q_e


# Published sigma terms in MeV, (value, error), data SIGMA_TERMS_2015_2024
SIGMA_SETS = {
    "scattering_2015_with_flag_s_2p1p1": ((59.1, 3.5), (41.0, 8.8)),
    "flag_2024_2p1p1": ((60.9, 6.5), (41.0, 8.8)),
    "flag_2024_2p1": ((42.2, 2.4), (44.9, 6.4)),
}


def charge_with_error(sigma_pin, sigma_s, m_n=M_NUCLEON_MEV):
    (a, da), (b, db) = sigma_pin, sigma_s
    return nucleon_charge(a + b, m_n), 7.0 / 9.0 * (da * da + db * db) ** 0.5 / m_n


def report() -> dict:
    out = {"Q_N_sigma0": nucleon_charge(0.0)}
    for k, (spn, ss) in SIGMA_SETS.items():
        q, dq = charge_with_error(spn, ss)
        out[k] = {"Q_N": q, "dQ_N": dq, "mu_charge": mu_ratio_charge(q)}
    return out


if __name__ == "__main__":  # pragma: no cover
    print(report())
