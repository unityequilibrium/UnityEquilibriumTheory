"""Wave BR1: the layer-2 burn law for any piece of matter in any thermal bath (the layer 1 -> 2 link under Card v3).

Question
    Under Theory Card v3 (approved 2026-12-16) layer 1 is GR + Lambda + the Standard Model, and psi does not move.
    The psi-free links to layer 2 cover a horizon as the environment (C_HORIZON_LEDGER, C_LEDGER_ANY_MATTER) and a
    linear classical oscillator (C_B7). The note of C_HORIZON_LEDGER says they do not cover ordinary dissipative
    structures such as stars and cells, which burn into ordinary matter or radiation. Does the burn law
    dF/dt = -P, P = T sigma >= 0, hold for any quantum system made of layer-1 matter, with any spectrum, weakly
    coupled to any thermal bath?

Physics in words (written before the code)
    Any piece of ordinary matter has energy levels. It sits in a bath (air, water, the CMB) whose own state is
    thermal. When the bath is large and the coupling weak, the bath kicks the system up and down between levels.
    Kicks down are favoured over kicks up by exp(dE/T); that ratio is the bath being thermal (KMS), and nothing about
    what the matter is enters it. So energy runs from the system into the bath until the system looks like the bath
    (Gibbs). The free energy it still holds against the bath, F - F_eq, only falls, and the rate it falls is the
    power burnt, P = T sigma. Expected sign: P >= 0 always. Extreme cases: a system already at Gibbs burns nothing; a
    system much hotter than the bath burns fast; T -> 0 means only kicks down. Real situation: a cup of tea cooling
    in a room, or a star radiating into the 2.7 K CMB. Unsure: strong coupling and baths that are not thermal
    (sunlight on a leaf is not at the leaf's T), which this wave does not cover.
    AI guess before the code: holds exactly for every spectrum (it is Spohn's theorem), so the wave is a check.

Field (B1): the field has answered this. Davies 1974 (weak-coupling limit, generator with detailed balance),
Spohn 1978 (J. Math. Phys. 19, 1227: entropy production -d/dt S(rho || rho_eq) >= 0), Alicki 1979, and
F - F_eq = T S(rho || rho_eq) (e.g. Esposito, Lindenberg and Van den Broeck 2010) [memory, not re-read]. This wave
shows UET layer 2 is that theorem, so the link from v3's matter needs no psi. Not UET-distinct.

[AI derivation] steps (hbar = k_B = 1; H = sum_i E_i |i><i|, any real spectrum)
    1. Davies generator: jumps L_ij = sqrt(g_ij) |i><j| with g_ij / g_ji = exp(-(E_i - E_j)/T) (detailed balance).
       Rates g_ij >= 0 are otherwise free; they depend on what the bath and the coupling are.
    2. rho_eq = exp(-H/T)/Z is stationary.
    3. F(rho) - F_eq = T S(rho || rho_eq) exactly, with F = Tr(rho H) - T S(rho) and F_eq = -T ln Z.
    4. sigma = -d/dt S(rho || rho_eq) = -Tr(L(rho) (ln rho - ln rho_eq)) >= 0 (Spohn), so dF/dt = -T sigma = -P.
    5. Harmonic oscillator (a matter mode) with g_down = g (N + 1), g_up = g N: d<n>/dt = -g (<n> - N), the TB1 rate law.
What the action does not fix: the rates g_ij (they need the bath's spectral density). Covers weak coupling and
thermal baths only.
"""
from __future__ import annotations

import numpy as np


def gibbs(E, T):
    w = np.exp(-(E - E.min()) / T)
    return np.diag(w / w.sum())


def free_energy_eq(E, T):
    return -T * (np.log(np.exp(-(E - E.min()) / T).sum())) + E.min()


def logm_h(rho, floor=1e-300):
    w, v = np.linalg.eigh(rho)
    return (v * np.log(np.clip(w, floor, None))) @ v.conj().T


def von_neumann(rho):
    w = np.clip(np.linalg.eigvalsh(rho), 1e-300, None)
    return float(-(w * np.log(w)).sum())


def free_energy(rho, E, T):
    return float(np.real(np.trace(rho @ np.diag(E)))) - T * von_neumann(rho)


def relative_entropy(rho, sigma):
    return float(np.real(np.trace(rho @ (logm_h(rho) - logm_h(sigma)))))


def detailed_balance_rates(E, T, base):
    """g_ij (jump j -> i) from a symmetric non-negative base matrix: g_ij = base_ij exp(-(E_i - E_j)/(2T))."""
    g = base * np.exp(-(E[:, None] - E[None, :]) / (2.0 * T))
    np.fill_diagonal(g, 0.0)
    return g


def lindblad(rho, E, g):
    """Davies generator: -i[H, rho] + sum_ij g_ij (|i><j| rho |j><i| - {|j><j|, rho}/2)."""
    H = np.diag(E)
    out = -1j * (H @ rho - rho @ H)
    n = len(E)
    gain = np.zeros((n, n), dtype=complex)
    for i in range(n):
        for j in range(n):
            if g[i, j] > 0:
                gain[i, i] += g[i, j] * rho[j, j]
    out += gain
    out_rate = g.sum(axis=0)  # total rate out of each j
    out -= 0.5 * (np.diag(out_rate) @ rho + rho @ np.diag(out_rate))
    return out


def entropy_production(rho, E, T, g):
    """Spohn: sigma = -Tr(L(rho) (ln rho - ln rho_eq))."""
    L = lindblad(rho, E, g)
    return float(-np.real(np.trace(L @ (logm_h(rho) - logm_h(gibbs(E, T))))))


def evolve(rho, E, g, t, steps=2000):
    """RK4 integration of d rho/dt = L(rho)."""
    h = t / steps
    r = rho.astype(complex)
    for _ in range(steps):
        k1 = lindblad(r, E, g)
        k2 = lindblad(r + 0.5 * h * k1, E, g)
        k3 = lindblad(r + 0.5 * h * k2, E, g)
        k4 = lindblad(r + h * k3, E, g)
        r = r + h * (k1 + 2 * k2 + 2 * k3 + k4) / 6.0
    return r


def oscillator(nmax, omega, T, gamma):
    """Truncated matter mode: energies k omega, rates g_down = gamma (N + 1) k, g_up = gamma N (k + 1)."""
    E = omega * np.arange(nmax)
    N = 1.0 / np.expm1(omega / T)
    g = np.zeros((nmax, nmax))
    for k in range(1, nmax):
        g[k - 1, k] = gamma * (N + 1.0) * k
        g[k, k - 1] = gamma * N * k
    return E, g, N


def random_state(rng, n):
    a = rng.normal(size=(n, n)) + 1j * rng.normal(size=(n, n))
    rho = a @ a.conj().T + 1e-3 * np.eye(n)
    return rho / np.trace(rho)


if __name__ == "__main__":
    rng = np.random.default_rng(0)
    E = np.sort(rng.uniform(0, 3, 5)); T = 0.7
    base = rng.uniform(0, 1, (5, 5)); base = base + base.T
    g = detailed_balance_rates(E, T, base)
    rho = random_state(rng, 5)
    print("F - F_eq =", free_energy(rho, E, T) - free_energy_eq(E, T), " T D =", T * relative_entropy(rho, gibbs(E, T)))
    print("P = T sigma =", T * entropy_production(rho, E, T, g))
