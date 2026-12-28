"""Wave WB1 (core): what does premise 1 stand on, when the laws underneath run equally well both ways?

Question (author: the region we cannot return to is a real position in the universe, and the Earth would have to come back too, 2026-12-24;
going forward in time, 2026-12-26). Premise 1 says that usable energy only falls when nothing comes in. The laws of motion have no
direction. So where does the fall come from, where does the usable energy go, and what would have to be turned back to get it back?

Field. Answered in its parts. For surroundings that start in their own Gibbs state and unrelated to the thing, the entropy produced is
exactly I + D, the correlation plus the displacement of the surroundings (Esposito, Lindenberg and Van den Broeck 2010, 0908.1125, passages
read). The usable energy of a part can only fall while the part moves by itself, and it rewinds when the whole is turned round (Ding and
Cates 2025, 2503.11334, passages read). From a state that is not at rest entropy rises both ways in time (Goldstein, Tumulka and Zanghi
2016, 1602.05601, passages read). Turning back with a small error is the Loschmidt echo (Goussev and others 2016, abstract); that a tiny
outside pull spoils a gas is Borel's remark [recall]; spins were really turned back by Hahn in 1950 [recall].
Gain if it only matches: premise 1 gets its exact condition in its own words, and the author's 'everything would have to come back too' gets
a number.

Model A (AI choice). One mode a (rate w0 = 1) touching N modes b_j spread evenly over a band, H = w0|a|^2 + sum w_j|b_j|^2 +
sum g (a* b_j + c.c.), classical, k = 1. H is real, so turning all motion round is taking the complex conjugate. States are Gaussian (mean m,
covariance C) and stay so. F is counted from rest: T times the relative entropy to the Gibbs state at T.
Model B (AI choice). Points moved by the cat map on a lattice of whole numbers, so that the way back is exact with no rounding; F is read on a
coarse grid.

Results [AI derivation; checked in core/05_tests/physics/test_way_back.py]
1. Ledger. F_S + T I(S:B) + F_B + <V> does not change at all: S_total and <H> are kept, and T D(rho || pi_S pi_B) = F_S + F_B + T I. So
   nothing usable is lost from the whole when everything is counted; it goes out of the thing into the surroundings and into what the two
   know of each other. P = d(T I + F_B + V)/dt: premise 1 holds exactly as long as that sum does not fall.
2. No direction in the law. From a start in which the surroundings are at rest and unrelated to the thing, F_S(-t) = F_S(t): it falls away from
   the start on both sides. The direction is away from the moment when thing and surroundings did not yet know each other.
3. The way back exists. Turn everything round at time t and F_S climbs back to its first value at 2t with nothing brought in. What pays is
   the T I + F_B that had gone out; F_S can never rise by more than that (and V).
4. Everything touched has to come. Turn the thing alone and 0.0 % returns. Turn a share f of what had gone out and about f^2 returns:
   a half gives a quarter, 90 % gives 81 %. The amplitude that returns is the sum over the parts turned, and the energy is its square.
5. How exactly. When near paths part by e^lam per step, an error eps at the turn grows back to the size s of the start after
   ln(s/eps)/lam steps, and longer ways back fail. Each further step asks for e^lam times more care. For air in a room, by classical
   mechanics, moving 1 kg by 1 m on the Moon is enough to spoil the way back after about 24 collisions of each molecule, 3.5 nanoseconds.
6. By waiting. An evenly spaced band brings 59 % back by itself a little after 2 pi/d_omega, so later in proportion to the number of modes
   (even spacing helps; an uneven band brings back less). In a bath, the share of time a thing at rest spends that far above rest is of order
   exp(-F/T): for one joule at 300 K the exponent is 2.4e20.

What it says for the core: 'used up' means out of reach, not gone. The second law is not an extra force; it is the laws of motion plus one fact
about the start, that thing and surroundings begin unrelated. That start is taken as given and is not explained here (as in
C_FIRST_DIFFERENCE_TWO_PARTS). That all things around us fall the same way follows if they share one such start; this is argued, not derived.
Where it fails: a linear model with loose touch for 1 to 4 and 6 (result 1 is general for any closed law that keeps S_total and <H>; the f^2 rule
is of the linear model); the cat map is not a gas; the air number is an estimate by classical mechanics, while quantum spreading of a molecule
sets in after a collision or two and is left out; no gravity, no horizon, no measurement. Mapping 'cannot return' = 'cannot turn back all that was
touched' is AI. Not UET-distinct.
"""

from __future__ import annotations

from math import log, pi

import numpy as np

K_B, G = 1.380649e-23, 6.6743e-11
CAT_RATE = log((3.0 + 5.0**0.5) / 2.0)


# ---- model A: one mode and its surroundings ---------------------------------------------------------------------------------------

class Touch:
    """One mode (index 0) loosely touching n modes spread over a band around it; gamma is the rate at which its energy leaves."""

    def __init__(self, n=200, gamma=0.1, band=1.6, temp=1.0):
        self.n, self.gamma, self.temp = n, gamma, temp
        self.d_omega = band / n
        w = 1.0 - band / 2.0 + (np.arange(n) + 0.5) * self.d_omega
        self.w = np.concatenate([[1.0], w])
        self.g = (gamma * self.d_omega / (2.0 * pi)) ** 0.5
        h = np.diag(self.w)
        h[0, 1:] = h[1:, 0] = self.g
        self.h = h
        self._e, self._v = np.linalg.eigh(h)
        self.rest = temp / self.w  # mean |amplitude|^2 at rest, each mode by itself

    def u(self, t):
        return (self._v * np.exp(-1j * self._e * t)) @ self._v.T

    def spread(self, m, t):
        """Amplitudes m after time t."""
        return self._v @ (np.exp(-1j * self._e * t) * (self._v.T @ m))

    def stays(self, times):
        """Share of the thing's own pushed energy still (or again) in it at each time."""
        weight = self._v[0] ** 2
        return np.abs(np.exp(-1j * np.outer(times, self._e)) @ weight) ** 2

    def start(self, push=3.0, warm=1.0):
        """The thing pushed by an amplitude and at warm times the rest spread; surroundings at rest and unrelated to it."""
        m = np.zeros(self.n + 1, complex)
        m[0] = push
        c = np.diag(self.rest).astype(complex)
        c[0, 0] *= warm
        return m, c

    def run(self, state, t):
        m, c = state
        u = self.u(t)
        return u @ m, u @ c @ u.conj().T

    def turn(self, state, which=None):
        """Turn motion round for the modes in the mask which (all if None)."""
        m, c = state
        if which is None:
            return m.conj(), c.conj()
        # turning a part is not a rotation of amplitudes; for the mean it is exact, and only the mean is followed
        return np.where(which, m.conj(), m), None

    def usable(self, state, idx):
        """Usable energy above rest of the modes idx: T D(rho_idx || Gibbs of each mode by itself)."""
        m, c = state
        m, c, r = m[idx], c[np.ix_(idx, idx)], self.rest[idx]
        d = np.sum(np.diag(c).real / r) - len(r) + np.sum(np.log(r)) - np.linalg.slogdet(c)[1]
        return float(self.temp * (d + np.sum(np.abs(m) ** 2 / r)))

    def known(self, state):
        """Mutual information of thing and surroundings, nats."""
        c = state[1]
        return float(log(c[0, 0].real) + np.linalg.slogdet(c[1:, 1:])[1] - np.linalg.slogdet(c)[1])

    def tie(self, state):
        m, c = state
        return float(2.0 * self.g * np.sum(m[0].conj() * m[1:] + c[1:, 0]).real)

    def ledger(self, state):
        """F of the thing, F of the surroundings, T I, <V>."""
        b = np.arange(1, self.n + 1)
        return (self.usable(state, np.array([0])), self.usable(state, b), self.temp * self.known(state), self.tie(state))

    def returned(self, t, share, seed=0):
        """Share of the pushed energy back at 2t when the thing and a share of its surroundings (by energy, picked blindly) are turned."""
        one = np.zeros(self.n + 1, complex)
        one[0] = 1.0
        m = self.spread(one, t)
        order = np.random.default_rng(seed).permutation(self.n) + 1
        gone = np.cumsum(np.abs(m[order]) ** 2) / np.sum(np.abs(m[1:]) ** 2)
        which = np.zeros(self.n + 1, bool)
        which[0] = True
        which[order[: int(np.searchsorted(gone, share - 1e-12)) + 1] if share > 0.0 else []] = True
        turned = float(np.sum(np.abs(m[which]) ** 2))
        back = self.spread(np.where(which, m.conj(), m), t)
        return turned, float(abs(back[0]) ** 2)

    def own_return_time(self):
        return 2.0 * pi / self.d_omega


# ---- model B: near paths part, the way back is exact ------------------------------------------------------------------------------

BITS = 48
SIZE = 1 << BITS


def cat(x, p, steps):
    """The cat map on whole numbers, forward (steps > 0) or back (steps < 0); exact."""
    mask = np.int64(SIZE - 1)
    for _ in range(abs(steps)):
        if steps > 0:
            x = (x + p) & mask
            p = (x + p) & mask
        else:
            p = (p - x) & mask
            x = (x - p) & mask
    return x, p


def coarse_usable(x, p, bits=4):
    """F/T per point above rest, read on a grid of 2^bits by 2^bits cells."""
    s = BITS - bits
    cell = ((x >> s) << bits) + (p >> s)
    q = np.bincount(cell, minlength=1 << (2 * bits)) / len(x)
    q = q[q > 0]
    return float(np.sum(q * np.log(q)) + 2 * bits * log(2.0))


def echo(steps, eps_bits, points=20000, start_bits=4, seed=1):
    """Start in one cell, run, disturb every point by at most 2^-eps_bits (None: not at all), run back; F/T at start, turn, end."""
    rng = np.random.default_rng(seed)
    x, p = (rng.integers(0, 1 << (BITS - start_bits), points, dtype=np.int64) for _ in range(2))
    f0 = coarse_usable(x, p)
    x, p = cat(x, p, steps)
    f1 = coarse_usable(x, p)
    if eps_bits is not None:
        e = 1 << (BITS - eps_bits)
        x = (x + rng.integers(-e, e + 1, points)) & np.int64(SIZE - 1)
        p = (p + rng.integers(-e, e + 1, points)) & np.int64(SIZE - 1)
    x, p = cat(x, p, -steps)
    return f0, f1, coarse_usable(x, p)


def longest_way_back(start_size, eps, rate=CAT_RATE):
    """Steps after which an error eps has grown to the size of the start."""
    return log(start_size / eps) / rate


# ---- sizes ------------------------------------------------------------------------------------------------------------------------

def air_collisions(kg=1.0, moved=1.0, distance=3.844e8, path=6.8e-8, diameter=3.7e-10, speed=470.0):
    """Collisions until the change of a far weight's pull has turned the paths of air molecules; and the time, s. Classical estimate.

    The change of the tidal pull across one free path, 6 G m dx path / r^4, shifts neighbours during one flight; each collision
    multiplies the shift by about 2 path/diameter."""
    flight = path / speed
    shift = 0.5 * 6.0 * G * kg * moved * path / distance**4 * flight**2
    n = log(diameter / shift) / log(2.0 * path / diameter)
    return n, n * flight


def luck_exponent(joule, temp=300.0):
    """F/kT: the share of time at rest spent that far above rest is of order exp of minus this."""
    return joule / (K_B * temp)


if __name__ == "__main__":
    a = Touch()
    s0 = a.start(warm=4.0)
    for t in (-20, -10, -5, 0, 2, 5, 10, 20, 40):
        led = a.ledger(a.run(s0, t))
        print(t, [round(v, 4) for v in led], round(sum(led), 10))
    st = a.turn(a.run(s0, 20.0))
    print("turned", [round(a.ledger(a.run(st, t))[0], 4) for t in (0, 5, 10, 15, 20, 25)])
    for f in (0.0, 0.25, 0.5, 0.75, 0.9, 1.0):
        r = [a.returned(60.0, f, s) for s in range(20)]
        print(f, np.mean(r, 0), np.std(r, 0))
    print("own return", a.own_return_time())
    for n in (100, 200, 400):
        b = Touch(n=n)
        ts = np.linspace(0.5, 1.6, 400) * b.own_return_time()
        amp = b.stays(ts)
        print(n, b.own_return_time(), ts[int(np.argmax(amp))], max(amp))
    for eb in (12, 20, 28, 36):
        print(eb, round(longest_way_back(2.0**-4, 2.0**-eb), 1), [round(echo(k, eb)[2], 2) for k in range(2, 40, 3)])
    print(echo(30, None), echo(4, None))
    print(air_collisions(), luck_exponent(1.0))
