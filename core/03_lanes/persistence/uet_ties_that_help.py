"""Wave HT1 (core): what changes when ties help each other, as in ice?

Question (left open by wave HF1, C_HELD_OR_FED: 'ties that do not help each other'; second on the list of what is missing in core/WHOLE_PICTURE_TH_2026-12-28.md). Ice does
not melt tie by tie. It is hard, and at one warmth all of it goes. What does the help of neighbours add to the birth, the lasting and the end of a held form, and is
the seed of ice the same thing as the push a flame needs?

Physics in words, written before the calculation. A part inside a lump has friends on all sides, one at its edge has fewer. A small lump is all edge and melts back, a large
one is mostly inside and grows. Guesses: the lump turns at one point and not bit by bit; it needs a seed because the edge has a price; it outlasts its own parts by
far with nothing fed to it; and parts in a row, which have no inside, get none of this. Extremes: no help, HF1 again; much warmth, help is of no use.

Field. All parts are known. Order and its warmth limit in two dimensions, none in a row: Ising, Peierls, Onsager. Storage time free of the size in a row and exponential in the
side in a square: Day and Barrett 2012 (1201.0390, passages read). Height of the hill at low warmth: Neves and Schonmann, reviewed by Jacquier 2025 (2501.06163, abstract); start from a corner:
Cirillo and Lebowitz 1997 (cond-mat/9705311, abstract); in d dimensions Cerf and Manzo 2011 (abstract). Seeds: classical nucleation theory; for ice Sanz and others 2013
(abstract: radius 4 nm at 15 K below melting, 1.7 nm at 35 K). A wall lowers the hill: Winter, Virnau and Binder 2010 (1001.3336, abstract). Seeds of driven matter: Cates and
Nardini 2023 (abstract). Gain if it only matches: held and fed forms are told apart by what they need after the start, not by whether they need one, and a form is told apart from its parts.

Model (AI choice). Parts on a square, in a row, or alone; each made or loose; a neighbour in the same state holds a part with energy J = 1; making one part gives G. Surroundings at T turn over one
part at a time. Every state is listed (up to 16 parts), so nothing is sampled.

Results [AI derivation; checked in core/05_tests/physics/test_ties_that_help.py]
1. One point, not bit by bit. Near G = 0 a block whose n parts help each other turns n times as sharply as parts alone (15.4 of 16 at T = 1). Without help ice would melt over some 450 K;
   a thousand molecules that turn together do it within half a degree.
2. A seed. The hill from all loose to all made is the price of the edge less what the inside gives: 2 J for each broken tie, so 8 J l for a clump of side l, against G l^2. It is highest near l = 4 J/G. The weaker the push, the larger
   the seed (l as 1/G). Parts alone need none; in a row one made part is enough at any push. A corner or a wall lowers the hill.
3. Ice. With rounded numbers for water the least ball that grows is 3.5 nm in radius at 15 K below freezing, and at 10 K the hill is 900 k T. Luck of all the atoms we can see for the whole age
   of the universe reaches 254 k T (C_LUCK_STARTS_ONLY_SMALL_THINGS): pure water less than about 19 K below freezing (15 to 23, for the spread of the edge energy) would never
   freeze without something that is there already.
4. The form outlasts its parts. At T = 1 a block of 16 keeps its state 4700 tries, a part alone 1; meanwhile each part comes loose and is made again some 78 times. The time grows exponentially with the side of
   the block, as exp(2 J side/T) and a little faster. In a row it stays below 1/(1 - tanh(2 J/T)), 28 tries, however long the row.
5. And nothing is fed: this is the rest, no power is used (HF1, TI1). A fed form's life also grows exponentially with its size (C_FED_FORM_ENDS_WITHOUT_AGEING), but only while it is fed.
6. The help has a limit in warmth, 2.27 J in the square. Above it a larger block gains next to nothing (3.2 tries for 16 parts at T = 4).
7. Below it, near G = 0, both states stay. The same surroundings then hold ice or water, and which one tells of the past, not of the present.

What it says for the core [AI reading]. Whatever is helped by itself needs a start: ice because its edge has a price, a flame because its burn has a floor. The difference comes after: ice needs only the seed and then
keeps itself; a flame needs the seed and then food without end. And a form is not its parts: parts may come and go while the form stays, in ice with nothing paid, in a body paid for.
Where it fails: 'loose' and 'made' are mirror images here, while water and ice are not (that ice melts from its face without a seed is not in it); at most 16 parts, flat, one kind of tie; melting proper changes
order and density and has no such simple model; 3 uses bulk numbers for a ball of a few nm and one edge energy for all warmths, good to some tens of percent. Not UET-distinct.
"""

from __future__ import annotations

from math import cos, exp, log, pi

import numpy as np
from scipy.optimize import brentq
from scipy.sparse import coo_matrix, diags
from scipy.sparse.linalg import eigsh

K_SI = 1.380649e-23
TC_SQUARE = 2.0 / log(1.0 + 2.0**0.5)  # Onsager, in units of the help J


# ---- blocks small enough to list every state -----------------------------------------------------------------------------------------------

def square(side):
    """Neighbour pairs of a square block with free edges."""
    at = lambda i, j: i * side + j
    return side * side, [(at(i, j), at(i + 1, j)) for i in range(side - 1) for j in range(side)] + [(at(i, j), at(i, j + 1)) for i in range(side) for j in range(side - 1)]


def ring_square(side):
    """The same with opposite edges joined (side > 2): no corner to start from."""
    at = lambda i, j: (i % side) * side + j % side
    return side * side, [(at(i, j), at(i + 1, j)) for i in range(side) for j in range(side)] + [(at(i, j), at(i, j + 1)) for i in range(side) for j in range(side)]


def chain(n):
    return n, [(i, i + 1) for i in range(n - 1)]


def alone(n):
    return n, []


class Block:
    """n parts, each made (+1) or loose (-1). A neighbour in the same state holds a part with energy J = 1; making one part gives G = 2 h."""

    def __init__(self, shape, gives=0.0):
        self.n, pairs = shape
        self.states = np.arange(1 << self.n)
        s = np.array([2.0 * ((self.states >> i) & 1) - 1.0 for i in range(self.n)])
        self.made = s.sum(0)
        self.energy = -0.5 * gives * self.made
        for i, j in pairs:
            self.energy = self.energy - s[i] * s[j]

    def weights(self, temp):
        w = np.exp(-(self.energy - self.energy.min()) / temp)
        return w / w.sum()

    def share(self, temp):
        """Share of parts made at rest."""
        return float((1 + self.weights(temp) @ self.made / self.n) / 2)

    def sharpness(self, temp):
        """How many times faster the share turns with G than for a part alone, at the turning point."""
        p = self.weights(temp)
        return float((p @ self.made**2 - (p @ self.made) ** 2) / self.n)

    def flips(self, temp):
        """Rate at which each state turns over part i (rows) in contact with surroundings at that warmth; at most one try a unit of time."""
        return [1.0 / (1.0 + np.exp((self.energy[self.states ^ (1 << i)] - self.energy) / temp)) for i in range(self.n)]

    def lasts(self, temp):
        """Time after which the block has forgotten which way it was (slowest way back to rest)."""
        e, size = self.energy, len(self.states)
        rates = self.flips(temp)
        off = [np.sqrt(r * r[self.states ^ (1 << i)]) for i, r in enumerate(rates)]  # detailed balance makes this symmetric
        rows = np.tile(self.states, self.n)
        cols = np.concatenate([self.states ^ (1 << i) for i in range(self.n)])
        m = coo_matrix((np.concatenate(off), (rows, cols)), shape=(size, size)).tocsr() - diags(sum(rates))
        ground = np.exp(-(e - e.min()) / (2 * temp))
        ground /= np.linalg.norm(ground)
        if size <= 1024:
            return float(-1.0 / np.linalg.eigvalsh(m.toarray())[-2])
        guess = self.made * ground
        return float(-1.0 / eigsh(m, k=2, which="LA", v0=guess + ground, tol=1e-10, ncv=60, maxiter=20000)[0].min())

    def changes(self, temp):
        """How often one part comes loose or is made again while the block keeps its state."""
        return float(self.weights(temp) @ sum(self.flips(temp)) / self.n * self.lasts(temp))

    def hill(self):
        """Least height to be climbed from all loose to all made, over every possible way, one part at a time."""
        order = np.argsort(self.energy, kind="stable")
        root = np.arange(len(order))
        there = np.zeros(len(order), bool)

        def find(a):
            while root[a] != a:
                root[a] = root[root[a]]
                a = root[a]
            return a

        last = len(order) - 1
        for a in order:
            there[a] = True
            for i in range(self.n):
                b = a ^ (1 << i)
                if there[b]:
                    root[find(a)] = find(b)
            if there[0] and there[last] and find(0) == find(last):
                return float(self.energy[a] - self.energy[0])


# ---- the seed ------------------------------------------------------------------------------------------------------------------------------

def seed_cost(made, gives):
    """Energy of the tightest flat clump of that many made parts among loose ones: edge 2 J a side, less what they give."""
    edge = 2 * int(np.ceil(2 * made**0.5 - 1e-12)) if made else 0
    return 2.0 * edge - gives * made


def least_seed(gives, most=2000):
    """(parts, height) of the clump that costs most on the cheapest way up."""
    c = [seed_cost(k, gives) for k in range(most)]
    k = int(np.argmax(c))
    return k, c[k]


# ---- how sharp a real melting is ---------------------------------------------------------------------------------------------------------

def smear(molar_heat, melting, parts=1):
    """Kelvin over which the share goes from 90 % to 10 % if `parts` molecules turn together and the rest do not help."""
    room = molar_heat / (8.314462618 * melting)
    return 2.0 * log(9.0) * melting / (room * parts)


# ---- ice in water; edge energy, heat per volume and melting point [recall, rounded] ------------------------------------------------------------

EDGE, HEAT, MELTS = 0.029, 3.06e8, 273.15


def ice_seed(below, edge=EDGE):
    """(radius m, height J) of the least ball of ice that grows in water that many degrees below freezing."""
    push = HEAT * below / MELTS
    return 2.0 * edge / push, 16.0 * pi * edge**3 / (3.0 * push**2)


def in_kt(below, edge=EDGE):
    return ice_seed(below, edge)[1] / (K_SI * (MELTS - below))


def luck_starts_ice(reach, edge=EDGE):
    """Degrees below freezing at which luck of `reach` (in k T) is enough."""
    return brentq(lambda d: in_kt(d, edge) - reach, 1.0, 100.0)


def wall_share(angle):
    """Height of the hill for a seed that sits on a wall, over that without one (contact angle, radians)."""
    c = cos(angle)
    return (2 + c) * (1 - c) ** 2 / 4


if __name__ == "__main__":
    for name, shp in (("alone16", alone(16)), ("chain16", chain(16)), ("2", square(2)), ("3", square(3)), ("4", square(4))):
        b = Block(shp)
        print(name, "hill", b.hill(), [(t, round(b.sharpness(t), 3), round(b.lasts(t), 2), round(b.changes(t), 2)) for t in (1.0, 1.5, 2.0, 4.0, 10.0)])
    for n in (4, 6, 8, 10):
        print("chain", n, [round(Block(chain(n)).lasts(t), 3) for t in (1.0, 2.0)], [round(1 / (1 - np.tanh(2 / t)), 3) for t in (1.0, 2.0)])
    for g in (1.2, 1.6, 2.2, 3.0, 4.5, 8.5):
        print("G", g, "seed", least_seed(g), "ring", Block(ring_square(4), g).hill(), "corner", Block(square(4), g).hill(), "chain", Block(chain(12), g).hill(), "alone", Block(alone(8), g).hill())
    print("smear", smear(6008, 273.15), smear(6008, 273.15, 1000))
    for d in (5, 10, 15, 20, 35, 38):
        print("ice", d, ice_seed(d)[0] * 1e9, in_kt(d))
    print("luck of all", luck_starts_ice(254), luck_starts_ice(60), luck_starts_ice(254, .033), luck_starts_ice(254, .025))
    print("wall", [wall_share(np.radians(a)) for a in (0, 30, 60, 90, 180)])
