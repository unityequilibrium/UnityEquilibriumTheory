"""Wave TR1 (topic 0.26, page R11): how much a trace of the past can hold, from the store law.

Question (author: what we see is the past; time is the open point; page R11 checked a loop: expansion and gravity's pull give a hot source and a
cold sink, systems burn and leave traces, traces exist only of the past). Does the store law of OS1 (C_L3_ONE_STORE) set how much information a
trace can hold and how fast it fades, or must something be added?

Field (all parts are known). A trace needs separation, a temperature difference and slow relaxation, and holds at most
I < Cm (Te - Tm)^2 / (k Te Tm) (1 - exp(-tau_m/tau_em)) (Rovelli 2022, PMC9394364, read in part, eqs. 1-6). A state away from equilibrium at T
holds F - F_eq = k T D(p || p_eq) (Esposito and Van den Broeck 1104.5165, abstract), the form already used for boundary stores in PS1
(C_PAIR_STORE). Clausius inequality and the Carnot share: standard. Gain if it only matches: traces, burning and the store enter one ledger.

Units k = 1 (entropies and information in nats) except trace_bits_per_joule, which is in SI. Spectra are energy levels; states are probability
vectors or density matrices.

Results [AI derivation; checked in core/05_tests/physics/test_trace_store.py]
1. A trace is a store. A memory at Tm in the state p holds the store F(p) - F_eq = Tm D(p || p_eq) (classical and quantum): the information a
   trace holds is its store divided by Tm.
2. Ceiling. Energy dE that reaches a memory at Tm from a side at Te >= Tm leaves at most the Carnot share (1 - Tm/Te) dE as store (Clausius:
   the memory's entropy rises by at least dE/Te). So the information is at most dE (Te - Tm)/(Te Tm) = the entropy that dE would produce
   flowing from Te to Tm. Heating by contact stays below it; a reversible engine between Te and Tm that writes its work into the memory
   reaches it. Te = Tm gives nothing.
3. With Rovelli's energy dE = Cm (Te - Tm)(1 - exp(-tau_m/tau_em)) result 2 is his eq. (6) term for term. This is an identity (entropy
   produced = Carnot share / Tm), a re-reading of his bound in the store law, not a prediction.
4. Fading. A two-level memory relaxing at Tm with total rate g (detailed balance) loses its store monotonically, and for a small trace the
   information falls as exp(-2 g t): twice as fast as the trace itself, since the store is second order in the deviation (as the usable part
   of a pair store in PS1).
5. Size. 1 J of sunlight (Te = 5800 K) kept by a memory at 300 K: at most 0.948 J of store and 3.3e20 bits.

Where it fails: one hot side and one memory temperature, memory in contact with one bath while it fades; Rovelli's dE is his model input, the
store law does not set it. Does not say why the past had the temperature difference (page R11: expansion faster than equilibration, open in the
field) nor what time is. Not UET-distinct.
"""

from __future__ import annotations

from math import exp, log

import numpy as np

K_B = 1.380649e-23  # J/K, SI, only for trace_bits_per_joule


def gibbs(E, T):
    w = np.exp(-(np.asarray(E, float) - np.min(E)) / T)
    return w / w.sum()


def relative_entropy(p, q):
    p, q = np.asarray(p, float), np.asarray(q, float)
    m = p > 0
    return float((p[m] * np.log(p[m] / q[m])).sum())


def free_energy(p, E, T):
    p = np.asarray(p, float)
    m = p > 0
    return float((p * np.asarray(E, float)).sum() + T * (p[m] * np.log(p[m])).sum())


def store(p, E, T):
    """Store of a memory in state p at temperature T: F(p) - F_eq."""
    return free_energy(p, E, T) - free_energy(gibbs(E, T), E, T)


def held_information(p, E, T):
    """Information a trace holds, nats: its store over T."""
    return store(p, E, T) / T


def _vn(rho):
    w = np.linalg.eigvalsh(rho)
    w = w[w > 1e-300]
    return float(-(w * np.log(w)).sum())


def _thermal(H, T):
    w, V = np.linalg.eigh(H)
    p = gibbs(w, T)
    return (V * p) @ V.conj().T


def store_q(rho, H, T):
    """Quantum store tr(rho H) - T S(rho) - F_eq."""
    sig = _thermal(H, T)
    return float(np.trace(rho @ H).real - T * _vn(rho) - (np.trace(sig @ H).real - T * _vn(sig)))


def relative_entropy_q(rho, sig):
    a, U = np.linalg.eigh(rho)
    b, V = np.linalg.eigh(sig)
    la = np.where(a > 1e-300, np.log(np.clip(a, 1e-300, None)), 0.0)
    log_rho = (U * la) @ U.conj().T
    log_sig = (V * np.log(b)) @ V.conj().T
    return float(np.trace(rho @ (log_rho - log_sig)).real)


def carnot_store(dE, Te, Tm):
    """Most store that energy dE arriving from Te can leave in a memory at Tm (store law of OS1)."""
    return (1.0 - Tm / Te) * dE


def trace_ceiling(dE, Te, Tm):
    """Most information, nats, a trace written by dE from Te can hold at Tm."""
    return carnot_store(dE, Te, Tm) / Tm


def entropy_produced(dE, Te, Tm):
    """Entropy produced when dE flows from Te to Tm with nothing kept."""
    return dE * (1.0 / Tm - 1.0 / Te)


def heated_by_contact(E, Tm, Tp):
    """Memory heated from Gibbs(Tm) to Gibbs(Tp): heat taken and store left (at Tm)."""
    p0, p1 = gibbs(E, Tm), gibbs(E, Tp)
    Q = float((np.asarray(E) * (p1 - p0)).sum())
    return Q, store(p1, E, Tm)


def written_by_engine(E, Tm, Te, perm):
    """A reversible engine between Te and Tm writes work by permuting the Gibbs(Tm) populations: work W, heat drawn from Te, store left."""
    p0 = gibbs(E, Tm)
    p1 = p0[np.asarray(perm)]
    W = float((np.asarray(E) * (p1 - p0)).sum())
    return W, W / (1.0 - Tm / Te), store(p1, E, Tm)


def rovelli_energy(Cm, Te, Tm, tau_m, tau_em):
    """Rovelli 2022 eq. (4): energy dropped into the memory and not yet thermalised."""
    return Cm * (Te - Tm) * (1.0 - exp(-tau_m / tau_em))


def rovelli_ceiling(Cm, Te, Tm, tau_m, tau_em):
    """Rovelli 2022 eq. (6), k = 1."""
    return Cm * (Te - Tm) ** 2 / (Te * Tm) * (1.0 - exp(-tau_m / tau_em))


def two_level_fading(p_up0, eps, Tm, g, t):
    """Two-level memory (gap eps) relaxing at Tm with total rate g: upper population and information held at time t."""
    peq = 1.0 / (1.0 + exp(eps / Tm))
    pu = peq + (p_up0 - peq) * np.exp(-g * np.asarray(t, float))
    D = np.array([relative_entropy([1 - x, x], [1 - peq, peq]) for x in np.atleast_1d(pu)])
    return pu, D


def trace_bits_per_joule(Te, Tm):
    """SI: most bits one joule from Te can leave as a trace at Tm."""
    return (1.0 - Tm / Te) / (K_B * Tm) / log(2.0)
