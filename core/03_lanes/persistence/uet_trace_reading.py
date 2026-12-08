"""How a later system reads the trace: what one bit is worth (wave TR2)

Question (author, 2026-11-29: "find a reading model that fixes beta"). Wave TR1 (C_TRACE_IN_CLOSED_ACTION) fixed how
many readable bits a system writes per joule, w = r(x) / (k_B T ln 2), but not beta, what one bit does for a later
system in the layer-3 trace feedback a_i(E) = a_i0 (1 + beta_i E) (C_L3_TRACE_FEEDBACK). Can a reading model fix it?

Reading model [AI choice; the field's standard model of a cue]: the later type lives in an environment whose state e
(where or which resource) varies between generations with probability p(e); it splits its offspring (or effort)
over states as b(e), and the offspring that matched the state multiply by o(e). The trace is a cue c that the later
type reads, with joint distribution p(e, c). Long-run growth per generation is the Kelly rate
    G(b) = sum_{e,c} p(e, c) ln[ b(e | c) o(e) ].
Results [AI derivation; checked in core/05_tests/physics/test_trace_reading.py].
1. The best strategy is proportional, b(e | c) = p(e | c), and the most the cue can add is exactly the mutual
   information, G*(with cue) - G*(without) = I(E; C) nats per generation, whatever the payoffs o(e) (Kelly 1956;
   Bergstrom and Lachmann 2004; Donaldson-Matasci, Bergstrom and Lachmann 2010; Rivoire and Leibler 2011). Any
   other way of reading the cue gains less.
2. Beta. In layer 3 the growth rate is a R - d. At a resident's steady state a R* = d, one generation is 1 / d, so
   a cue that raises the growth per generation by Delta G raises a by a0 Delta G. With E counted in readable bits
   that are relevant to e, beta <= ln 2 per bit: the upper bound is fixed by information theory, and it is reached
   only by a type that reads the trace optimally and whose bits are all about what matters (relevance rho = I / H(C)).
3. Combining with TR1, the feedback strength per joule used by the writer is
       w beta <= r(x) rho / (k_B T)        (per generation of the later type),
   so the trace-helped takeover of C_L3_TRACE_FEEDBACK needs a supply of at least
       S_c >= delta R*_1 + kappa (R*_2(0) / R*_1 - 1) k_B T / (r rho).
4. Size of the energetic limit (AI estimate, illustrative inputs): the energy a writer must use for one generation's
   full ln 2 gain is k_B T ln 2 / r, about 3e-21 J at 300 K (r = 1); a bacterium spends roughly 1e-10 to 1e-9 J per
   division (Lynch and Marinov 2015, value from memory). Energy therefore limits the trace's help by about 10 to 11 orders
   of magnitude less than the information itself does: in practice the help is set by relevance rho and fading kappa,
   not by the reversed-Landauer cost.
Consequence for the author's item 8 (AI interpretation): "using energy writes information" is right as a count, but
the count is not what limits the trace feedback in living or macroscopic systems; what limits it is how much of the
trace is about what the later system needs (rho), how much survives the noise (r), and how fast it fades (kappa).
Nearest known theory: Kelly betting and the fitness value of information. Not UET-distinct.
Not done here: a measured system in which I(E; C), the growth gain and the energy written are all known (a Test Card
candidate), and costs of reading (sensing) on the later type's side.
"""

from __future__ import annotations

import math

import numpy as np

K_B = 1.380649e-23


def mutual_information(p_ec: np.ndarray) -> float:
    """I(E; C) in nats for a joint table p[e, c]."""
    pe, pc = p_ec.sum(axis=1, keepdims=True), p_ec.sum(axis=0, keepdims=True)
    mask = p_ec > 0
    return float(np.sum(p_ec[mask] * np.log(p_ec[mask] / (pe @ pc)[mask])))


def kelly_rate(p_ec: np.ndarray, b_e_given_c: np.ndarray, odds: np.ndarray) -> float:
    """G = sum p(e, c) ln[b(e | c) o(e)]; b has columns that sum to 1."""
    mask = p_ec > 0
    return float(np.sum(p_ec[mask] * np.log((b_e_given_c * odds[:, None])[mask])))


def proportional_strategy(p_ec: np.ndarray) -> np.ndarray:
    return p_ec / p_ec.sum(axis=0, keepdims=True)


def best_rate_numerical(p_ec: np.ndarray, odds: np.ndarray, use_cue: bool, seed: int = 0) -> float:
    """Independent route: maximise G over all strategies with a general optimiser (softmax columns, BFGS from a
    random start); no closed form is used."""
    from scipy.optimize import minimize

    E, C = p_ec.shape
    cols = C if use_cue else 1
    rng = np.random.default_rng(seed)

    def strategy(z):
        z = z.reshape(E, cols)
        z = z - z.max(axis=0, keepdims=True)
        b = np.exp(z)
        b = b / b.sum(axis=0, keepdims=True)
        return b if use_cue else np.repeat(b, C, axis=1)

    res = minimize(lambda z: -kelly_rate(p_ec, strategy(z), odds), rng.normal(size=E * cols), method="BFGS",
                   options={"gtol": 1e-11, "maxiter": 20000})
    return kelly_rate(p_ec, strategy(res.x), odds)


def simulate_growth(p_ec: np.ndarray, b_e_given_c: np.ndarray, odds: np.ndarray, generations: int, seed: int) -> float:
    """Second route: a population that bets b(e | c) each generation; returns its realised log growth per generation."""
    rng = np.random.default_rng(seed)
    flat = p_ec.ravel()
    idx = rng.choice(flat.size, size=generations, p=flat)
    e, c = np.unravel_index(idx, p_ec.shape)
    return float(np.mean(np.log(b_e_given_c[e, c] * odds[e])))


def beta_max_per_bit() -> float:
    """Result 2: at a resident steady state (a R* = d, one generation = 1 / d) beta <= ln 2 per relevant bit."""
    return math.log(2.0)


def feedback_per_joule_max(T: float, r: float = 1.0, rho: float = 1.0) -> float:
    """Result 3: w beta <= r rho / (k_B T) per joule used by the writer."""
    return r * rho / (K_B * T)


def energy_for_full_gain(T: float, r: float = 1.0) -> float:
    """Result 4: writer energy for one generation's ln 2 growth gain, k_B T ln 2 / r."""
    return K_B * T * math.log(2.0) / r


def switch_supply_lower_bound(delta: float, Rstar1: float, Rstar2_0: float, kappa: float, T: float,
                              r: float = 1.0, rho: float = 1.0) -> float:
    return delta * Rstar1 + kappa * (Rstar2_0 / Rstar1 - 1.0) / feedback_per_joule_max(T, r, rho)
