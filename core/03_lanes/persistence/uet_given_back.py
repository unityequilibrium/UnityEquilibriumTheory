"""Wave GB1 (core): does a black hole give back what fell in?

Question (left open by waves WB1, HN1 and LM1; first on the list of what is missing in core/WHOLE_PICTURE_TH_2026-12-28.md). The core says that used
energy is out of reach, not gone, and that a hole is a step and not a rest. If a part of what was touched fell into a hole, is it out of reach or gone?

Physics in words, written before the calculation. Two things fall in: energy, and the record of what the thing was. The hole gives light, so the energy comes
back whoever is right. Only the record is in dispute. Guess: the dispute is worth a lot of usable energy. (Wrong, see 2.) Guess: even if the hole gives the
record back it does so late, and whoever has not kept the light from early on does not get it, since the early light is past its last mirror by then.
Extremes: a hole that has given nothing yet has told nothing; one that is gone has told all or nothing.

Field. Not settled, and not settled here. Returned with the light: Page 1993 (hep-th/9306083) and 2013 (1301.4995), Hayden and Preskill 2007 (0708.4025);
the island calculations give the entropy a returned record needs, not the state of the light (Almheiri and others 2020, 2006.06872). Lost:
Unruh and Wald 2017 (1703.02140), who hold that this breaks no law, energy included, and is like light that left through the window. Kept and given out
very late: Carlitz and Willey 1987, Bianchi and others 2026 (2605.03922). Passages read of the first five, abstracts of the last two. In our records:
C_BACK_NEEDS_ALL_IT_TOUCHED, C_LAST_TURN, C_HOLE_IS_A_STEP, C_L3_EVAPORATION_RECORD (light passes the edge ln2/H after leaving). Gain if it only matches: the
dispute is put in the words of premise 1, and one sees which sentence of the core hangs on it and which do not.

Results [AI derivation; checked in core/05_tests/physics/test_given_back.py]
1. The energy comes back under every answer. Losing the record need not cost any energy; what it costs is usable energy, exactly T0 times the entropy the
   light is left with. (Two states of the same energy differ in usable energy by T0 times their difference in entropy.)
2. Against the energy it is little. Beside the whole M c^2 it is beta T0/(2 T_H), beta = 1.48: at most 0.74 where a hole can shrink at all (T0 < T_H), and 3e-23
   for a hole of one sun once the sky has cooled as far as it can. So the dispute is hardly about joules. It is about whether there is a way back.
3. If the record is returned it comes late. In a hole that mixes well, a thing that fell in at the start shows in the light only after half the light's entropy
   is out, 54 % of the hole's life; 6e66 years for one sun. A hole already past half gives a thing back about as soon as as much again has come
   out, but only to one who holds the early light; without that the late light tells next to nothing until nearly all of it is out.
4. Before that nobody can tell the answers apart by the light. The best possible test beats a coin by at most exp((S_r - S_h)/2)/4 on average: for one sun with a hundredth of
   its life gone, 10 to the minus 2.2e76. And today's sky is warmer than a hole of one sun, so it does not even shrink yet.
5. The last mirror decides who gets it. This is for what was in the hole from the start. A hole may give all back, and still someone who starts to gather later than 65 % of its life plus 12 billion years has less
   than half of the light within reach and gets none of it. Without any gathering beforehand only holes that live less than 34 billion years could do, some
   3e11 kg at most. For every hole made by a star the record of that star is out of reach of one who merely waits, whichever answer is right.
6. Kept and given out late: with no more than the last Planck mass to carry it, the record takes of order S^2 Planck times (it grows as M^4),
   1e103 years for one sun.

What it says for the core. The equation dF/dt = -P, P >= 0, holds under all three answers, and so does 'out of reach from our side'. One sentence hangs on the
dispute: that what is used up is spread and not gone. Returned or kept: true as it stands. Lost: true of the energy; of the record only in the sense that
it is somewhere no later moment outside can reach. The sentence should not be read as an answer to this question.
Where it fails: 3 to 5 take the hole as a thorough mixer in an even spread of states (a model, not gravity), light and gravitons only (small, hot holes give
more kinds and live shorter, so 3e11 kg is rough), constant dark energy and the light's home at the place of the hole. Nobody has seen light from
a hole. 6 is an order of magnitude. Whether the hole returns the record is NOT answered. Not UET-distinct.
"""

from __future__ import annotations

import sys
from math import log, pi, sqrt
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import uet_black_hole_divider as bh  # noqa: E402
from uet_black_hole_divider import C_LIGHT, G_NEWTON, HBAR, K_B, M_SUN, YEAR  # noqa: E402

M_P = sqrt(HBAR * C_LIGHT / G_NEWTON)
T_P = sqrt(HBAR * G_NEWTON / C_LIGHT**5)
BETA = 1.48472  # entropy of the light over entropy lost by the hole, photons and gravitons (Page 2013)
LIFE = 8895.0  # life of a hole in Planck times over (M/m_P)^3, photons and gravitons (Page 2013)


# ---- 1, 2. what the answer is worth -----------------------------------------------------------------------------------------------------

def usable(rho, h, temp):
    """T D(rho || Gibbs state of h); any h."""
    p = np.linalg.eigvalsh(rho)
    p = p[p > 1e-14]
    e = np.linalg.eigvalsh(h)
    return float(temp * np.sum(p * np.log(p)) + np.trace(rho @ h).real + temp * np.log(np.sum(np.exp(-e / temp))))


def record_lost(rho, h):
    """The state left when what is between different energies has gone to partners that carry no energy (Unruh and Wald's point)."""
    _, v = np.linalg.eigh(h)
    inside = v.conj().T @ rho @ v
    return v @ np.diag(np.diag(inside)) @ v.conj().T


def record_worth_share(mass, around):
    """Usable energy that hangs on the answer over M c^2, in surroundings at that temperature; meant for around < T_H."""
    return BETA * around * bh.entropy(mass) / (mass * C_LIGHT**2)


# ---- 3, 4. when it shows ----------------------------------------------------------------------------------------------------------------

def page_entropy(m, n):
    """Mean entropy (nats) of a part with m states when the whole of m n states is pure and picked blindly (Page 1993)."""
    m, n = min(m, n), max(m, n)
    return float(np.sum(1.0 / np.arange(n + 1, m * n + 1)) - (m - 1) / (2 * n))


def _entropy(t):
    p = np.linalg.svd(t, compute_uv=False) ** 2
    p = p[p > 1e-15]
    return float(-np.sum(p * np.log(p)))


class Mixer:
    """A hole of n qubits that holds a thing of k, tied to a note kept outside, and is tied to `early` qubits of light given before; then mixed blindly."""

    def __init__(self, n=8, k=1, early=0, seed=0):
        if early > n - k:
            raise ValueError("a hole cannot be tied to more early light than it has room for")
        rng = np.random.default_rng(seed)
        c = 2 ** (k + early)
        z = rng.normal(size=(2**n, c)) + 1j * rng.normal(size=(2**n, c))
        q, r = np.linalg.qr(z)
        q = q * (np.diag(r) / np.abs(np.diag(r)))
        self.n, self.k, self.early = n, k, early
        self.psi = (q / sqrt(c)).reshape(2**n, 2**k, 2**early)  # hole, note, early light

    def told(self, out, with_early=True):
        """Share of the thing's record readable in `out` qubits of new light: I(note : light) / (2 k ln 2)."""
        t = self.psi.reshape(2**out, 2 ** (self.n - out), 2**self.k, 2**self.early)  # light, hole left, note, early
        r, h, m, e = t.shape
        if with_early:
            light = _entropy(t.transpose(0, 3, 1, 2).reshape(r * e, h * m))
            both = _entropy(t.transpose(0, 3, 2, 1).reshape(r * e * m, h))
        else:
            light = _entropy(t.reshape(r, h * m * e))
            both = _entropy(t.transpose(0, 2, 1, 3).reshape(r * m, h * e))
        return (self.k * log(2.0) + light - both) / (2 * self.k * log(2.0))


def lead_over_a_coin(n, out, seed=0):
    """How far the best test on `out` of n qubits beats a coin in telling returned (blind pure whole) from lost (even light)."""
    rng = np.random.default_rng(seed)
    z = rng.normal(size=(2**out, 2 ** (n - out))) + 1j * rng.normal(size=(2**out, 2 ** (n - out)))
    p = np.linalg.eigvalsh(z @ z.conj().T / np.sum(np.abs(z) ** 2))
    return float(np.sum(np.abs(p - 0.5**out)) / 4)


def lifetime(mass):
    """s, into empty cold space."""
    return LIFE * (mass / M_P) ** 3 * T_P


def half_way():
    """Share of the hole's life when its light has as much entropy as the hole has left."""
    return 1 - (BETA / (BETA + 1)) ** 1.5


def log10_lead(mass, life_share):
    """log10 of the bound exp((S_r - S_h)/2)/4 at that share of the life, before half."""
    s0 = bh.entropy(mass) / K_B
    left = (1 - life_share) ** (2 / 3)
    return ((BETA * (1 - left) - left) * s0 / 2 - log(4)) / log(10)


# ---- 5. who gets it ---------------------------------------------------------------------------------------------------------------------

def light_in_hand(start, life, window):
    """Share of the light's entropy one can still bring home who starts to gather at `start` and goes on to the end."""
    since = max(0.0, start - window)
    return max(0.0, 1 - since / life) ** (2 / 3)


def record_in_hand(share):
    """Once the hole is gone and all its light is one blind pure whole: how far a part of the light is from telling nothing, 1 - S(part)/S(even part), as a
    share of the whole record. Nothing up to a half."""
    return max(0.0, 2 * share - 1)


def latest_start(life, window):
    """After this moment less than half of the light can still be brought home."""
    return life * (1 - 2**-1.5) + window


def longest_life_without_keeping(window):
    """Life of a hole of which half the light is still within reach at its very end."""
    return 2**1.5 * window


def mass_of_life(life):
    return M_P * (life / (LIFE * T_P)) ** (1 / 3)


# ---- 6. kept and given out late ---------------------------------------------------------------------------------------------------------

def late_giving(mass):
    """s, order of magnitude: S quanta one after another share one Planck energy, each lasts at least hbar over its energy."""
    s = bh.entropy(mass) / K_B
    return s * s * HBAR / (M_P * C_LIGHT**2)


if __name__ == "__main__":
    import uet_cosmic_divider as cd

    t_h = bh.hawking_temperature(M_SUN)
    cold = cd.de_sitter_temperature()
    print("T_H sun", t_h, "coldest sky", cold, "worth share", record_worth_share(M_SUN, cold), "at T_H", record_worth_share(M_SUN, t_h))
    print("half way", half_way(), "sun life yr", lifetime(M_SUN) / YEAR, "half yr", half_way() * lifetime(M_SUN) / YEAR)
    for early in (0, 7):
        for with_early in (True, False):
            print("early", early, "held" if with_early else "not held",
                  [round(float(np.mean([Mixer(8, 1, early, s).told(o, with_early) for s in range(4)])), 3) for o in range(9)])
    print("lead", [(o, round(lead_over_a_coin(12, o), 5), round(2 ** ((2 * o - 12) / 2) / 4, 5)) for o in range(1, 8)])
    print("log10 lead, sun, 1 % of life", log10_lead(M_SUN, 0.01))
    w = log(2.0) / cd.H_L
    print("window Gyr", w / YEAR / 1e9, "longest life Gyr", longest_life_without_keeping(w) / YEAR / 1e9, "mass kg", mass_of_life(longest_life_without_keeping(w)))
    print("latest start / life", 1 - 2**-1.5, latest_start(lifetime(M_SUN), w) / YEAR)
    print("late yr", late_giving(M_SUN) / YEAR, (M_SUN / M_P) ** 4 * T_P / YEAR)
