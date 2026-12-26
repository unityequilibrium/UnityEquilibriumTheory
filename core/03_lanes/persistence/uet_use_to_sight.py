"""Wave US1 (paper 1): from using energy to being seen, and back to 'is it still there'.

Question (item 1 of core/RESEARCH_DESIGN_TH_2026-12-26.md, chosen by the AI, start allowed by the author): a thing uses energy, that use changes its
surroundings, light carries a part of the change away, someone sees it. How much of the answer to 'is it still there now' is left at the
end of that chain, and at which step is most of it lost?

Physics first. What decides whether a thing still stands is how much it had left and how fast that was going. Light tells how fast energy was
used. It does not tell how much was left, nor how old the thing was, nor whether something fed it. Guesses made before the calculation: (a)
most is lost on the way, because the news is old; (b) for fed things brightness tells next to nothing. (a) was wrong. (b) was half right.

Setting. Kinds are born at a steady rate with store F and burn P (both constant within a life, ln F and ln P spread normally and
independently), take in the share s of what they burn, and are hit at rate h. The thing is seen in news of age a, with weight P^kappa. The question has
one bit at most; `doubt` is how open it is, and each step is measured by the bits it still holds (mutual information).

Results [AI derivation; core/05_tests/physics/test_use_to_sight.py]
C1. The chance that a seen member of a kind is still there is (e^(-h a) - e^(-h T)) / (1 - e^(-h T)), T = F/(P (1 - s)); 1 - a/T without hits. With
    everything known when the news left (F, P, s and its own age) and no hits, the answer is certain: that is result 6 of the paper.
C2. The bits only fall along the chain: all there was to know >= its kind (P, F, s) >= its burn P >= its brightness.
C3. Where they go, in the example of equal spread of F and P (a factor e), no hits, news as old as 0.3 of the mean life: the question is open by
    0.92 bit; the kind holds 0.51, the burn alone 0.19, a brightness blurred by a factor e 0.09. The largest single loss is the member's own age
    (0.41), then the size of its store (0.32); the blurred brightness costs 0.10. A sharper telescope can win back the last part only. How much
    was left (its store and its age) is not in the light at all.
C4. The way there is not the narrow place. A star like the Sun at 10 parsec sends into an eye enough energy to fix some 4 million bits a second at
    body heat; the question needs one. Its brightness is known to 2 percent after a tenth of a second. Old news makes the question more open; it does not blur the answer.
C5. Feeding. A steady share s only makes the life longer, by 1/(1 - s): in units of the life nothing changes. Brightness, and everything else that
    could be known when the news left, tells nothing only when hits decide the end (h T >> 1). So 'fed' is not the point; 'what ends it' is.
C6. Being seen by brightness (kappa > 0) moves the group towards large P and short lives. With a normal spread of ln P this is a shift by
    kappa times the variance, so a reader who ignores it is wrong about the chance, not about how much brightness tells.
C7. The same weights give result 8 (life^(1 - kappa m)) and the rounds of result 7 (1/(1 - s)) without new assumptions. No premise is added.

Field. Data processing inequality and mutual information (Shannon); steady-state age of what is alive (renewal theory); thermodynamic inference (Seifert
2019; van der Meer, Ertel and Seifert 2022, summaries read) asks how much energy a system uses from a partial view, not how long it will last;
Landauer 1961. Each step is elementary. Searched for one evening: found nobody who puts the steps in one ledger; weak evidence. Gain if it only
matches: it says which measurement is worth most, and when no measurement helps. Not UET-distinct.

Left out: burn that changes during a life (then colour or a trend can tell the age, as in stars), F and P that go together (as in stars, where mass sets both), births that
are not steady, things seen by the light of others, hits that depend on the state. The numbers of C3 belong to the example; the order of C2 does not.
"""

from __future__ import annotations

import numpy as np

K_B, H_PLANCK, C_LIGHT = 1.380649e-23, 6.62607015e-34, 2.99792458e8
BIT = np.log(2)


def coin(p):
    """Bits needed to settle a yes-or-no with chance p."""
    p = np.clip(np.asarray(p, float), 0, 1)
    out = np.zeros_like(p)
    m = (p > 0) & (p < 1)
    out[m] = -(p[m] * np.log2(p[m]) + (1 - p[m]) * np.log2(1 - p[m]))
    return out


# --- one member ---------------------------------------------------------------------------------------------------
def span(F, P, s):
    """Time from full store to empty when the share s of the burn is taken in."""
    return F / (P * (1 - s))


def mean_life(F, P, s, h):
    T = span(F, P, s)
    return T if h == 0 else -np.expm1(-h * T) / h


def still_there(F, P, s, h, a):
    """Chance that a member seen in news of age a is still there; its own age when the news left is not known."""
    T = span(F, P, s)
    if h == 0:
        return np.maximum(0, 1 - a / T)
    return np.maximum(0, (np.exp(-h * a) - np.exp(-h * T)) / -np.expm1(-h * T))


def store_lasts(F, P, s, h, a):
    """Chance that what was left in the store when the news left covers the age a of the news."""
    return still_there(F, P, s, h, a) * np.exp(h * a)


# --- a population ---------------------------------------------------------------------------------------------------
class Population:
    """Kinds on a grid: ln P and ln F spread normally at birth, intake share s from a list with given shares of the births."""

    def __init__(self, spread_P=1.0, spread_F=1.0, s=(0.0,), births=(1.0,), h=0.0, kappa=0.0, n=81):
        x = np.linspace(-6, 6, n)
        g = np.exp(-x * x / 2)
        self.lnP, self.lnF = spread_P * x, spread_F * x
        if spread_F == 0:
            self.lnF, gF = np.zeros(1), np.ones(1)
        else:
            gF = g
        self.s, self.h = np.asarray(s, float), h
        P, F, S = np.exp(self.lnP)[:, None, None], np.exp(self.lnF)[None, :, None], self.s[None, None, :]
        self.P, self.F, self.S = np.broadcast_arrays(P, F, S)
        w = g[:, None, None] * gF[None, :, None] * np.asarray(births, float)[None, None, :] * mean_life(self.F, self.P, self.S, h) * self.P**kappa
        self.w = w / w.sum()

    def typical_life(self):
        return float((self.w * mean_life(self.F, self.P, self.S, self.h)).sum())

    def answer(self, a):
        return still_there(self.F, self.P, self.S, self.h, a)

    def _known(self, a, keep):
        """Bits about 'still there now' in the listed features (P, F, s = axes 0, 1, 2)."""
        q = self.answer(a)
        drop = tuple(i for i in range(3) if i not in keep)
        w = self.w.sum(axis=drop)
        p = (self.w * q).sum(axis=drop) / np.where(w > 0, w, 1)
        return self.doubt(a) - float((w * coin(p)).sum())

    def doubt(self, a):
        """Bits missing at the start: how open the question is."""
        return float(coin((self.w * self.answer(a)).sum()))

    def known_by_burn(self, a):
        return self._known(a, (0,))

    def known_by_kind(self, a, *names):
        return self._known(a, tuple("PFs".index(k) for k in names))

    def known_by_all(self, a):
        """Everything there was to know when the news left, the member's own age included; only later hits stay unknown."""
        lasts = float((self.w * store_lasts(self.F, self.P, self.S, self.h, a)).sum())
        return self.doubt(a) - lasts * float(coin(np.exp(-self.h * a)))

    def known_by_brightness(self, a, blur):
        """The burn read through a brightness whose logarithm is off by `blur` (unknown distance, unknown share given off, few photons)."""
        if blur == 0:
            return self.known_by_burn(a)
        w = self.w.sum(axis=(1, 2))
        q = (self.w * self.answer(a)).sum(axis=(1, 2)) / np.where(w > 0, w, 1)
        y = np.linspace(self.lnP[0] - 6 * blur, self.lnP[-1] + 6 * blur, 1601)
        k = np.exp(-((y[:, None] - self.lnP[None, :]) ** 2) / (2 * blur**2))
        k /= k.sum(axis=0)
        wy = k @ w
        return self.doubt(a) - float((wy * coin(k @ (w * q) / np.where(wy > 0, wy, 1))).sum())


# --- what the carrier allows -----------------------------------------------------------------------------------------
def received(power, distance, area):
    return power * area / (4 * np.pi * distance**2)


def most_bits_per_second(power, T):
    """Landauer: at most this many bits can be fixed in a memory at T by this power."""
    return power / (K_B * T * BIT)


def photon_blur(power, seconds, wavelength):
    """Least relative error of the brightness from counting photons."""
    return 1 / np.sqrt(power * seconds * wavelength / (H_PLANCK * C_LIGHT))
