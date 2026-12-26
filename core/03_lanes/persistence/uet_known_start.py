"""Wave KS1 (topic 0.26, page R30): what does it cost to know how the film began?

Question (left open by LC1): a viewer who knows the start tells before from after with nothing used up in the film. Where does that
knowledge come from, and how much energy must stand behind it?

Physics in words, written before the calculation. A swing goes to and fro and uses nothing, so its film looks right either way. A note
"it began on the left" gives the direction. To write a note there must be a blank page, and a page that is left to itself does not stay
blank: someone emptied it, which takes usable energy. Guess: 'before or after' is one yes/no question, so at most k T ln 2 stands behind
the answer, less than the 4.50 k T that a thing in a steady state must use up. Extremes: a useless note costs nothing and tells nothing; a
perfect note about a stone that lies still tells nothing either. Not sure beforehand: whether 4.50 k returns when the maker of the note is
in the film.

Field. The mean information a film gives about its direction is the Jensen-Shannon divergence of the film and its reverse, at most ln 2
(Feng and Crooks 2008, 0809.0025, read in full). Measuring and wiping the memory together cost at least k T times the information
(Sagawa and Ueda 2009, 0809.4098). A state away from rest holds the free energy k T D(p || rest) (Esposito and Van den Broeck 2011, abstract).
A memory that tells of the past needs a ready state, and that state is made by a process that raises the entropy of the whole: the beach
that the waves have smoothed before the footprints (Wolpert and Kipper 2024, 2309.10927, read in part); a memory without friction also
points along the arrow of the heat (Mlodinow and Brun 2014, 1310.1095, read in part). Nobody was found, in one evening, who writes result 1 or 3 as
a floor for telling the direction; they follow from the above in a few lines, so this is weak evidence of nothing.
Gain if it only matches: the author's trace and 'opening the map' get one measure, the store.

Results [AI derivation; checked in core/05_tests/physics/test_known_start.py]
1. Let a thing use nothing when at rest (detailed balance with shares pi) and begin with the shares p0. The information its film gives about
   the direction is D(p0 || pi) - D(Q || film at rest), Q being the even mixture of the film and its reverse. So to tell the direction with an
   error e, a store of at least k T [ln 2 - h(e)] must be there at the start: 0.637 k T for one in a hundred, k T ln 2 for never wrong. A
   swing reaches it. For things in a steady state the least is k (1 - 2e) ln[(1 - e)/e], 4.50 k for one in a hundred, and grows without end.
2. Setting the thing or noting where it is comes to the same. A note adds the information it holds, I(note : start), to the store. Written on a
   blank page without friction, the store of the page becomes the store of the knowledge, nothing lost; emptying the page takes at least the
   same k T [ln 2 - h(e)]. It has to be there; it is used up only as far as the thing forgets its start, or the page is wiped unread.
3. A thing let go from a known start that ends by forgetting it needs more, about k [ln(1/e) - 1]: 3.61 k for one in a hundred, all used up on
   the way. Between the swing and the ink drop, only the first and the last picture count; the pictures between tell nothing more.
4. A note does not say which end of the film it is about. If that is not known, a perfect note leaves the guess at one half. In a world that
   uses nothing, a machine that empties its page, writes and swings has a perfect note in every film and still no direction. Once the machine
   that keeps the order is in the film and runs steadily, the floor of 4.50 k holds again for all of it together.
5. For a whole world whose law has no direction of its own: it must have begun away from rest by at least the same 0.64 k, or no film of
   anything in it could tell its direction. That is all a direction asks for. The largest entropy our universe could hold is about 1e122 k.

Where it fails: classical, separate states and even odds beforehand; k T is counted at one temperature; the floors are for the mean over many
films. Result 1 needs a thing that uses nothing when at rest. 'World at rest' in 5 assumes that the world has a state of rest, which with gravity
is not settled. That a direction needs so little does not say why the past had so much (R11): it makes the question sharper, and
that is an old point (Penrose). Reading knowledge of the start as a store, and the author's first kill (clearing a slot) as the emptied
page, is AI. Not UET-distinct.
"""

from __future__ import annotations

import importlib
from math import exp, log, pi, sqrt

import numpy as np

lc = importlib.import_module("core.03_lanes.persistence.uet_layer_cost")


def open_question(err):
    """How open a yes/no question is, in k, when the answer given is wrong with the chance err."""
    return -sum(p * log(p) for p in (err, 1.0 - err) if p > 0.0)


def least_store(err):
    """Least store at the start, in k T, for which some guess of the direction has the error err, for a thing that uses nothing at rest."""
    return log(2.0) - open_question(err)


def away_from(p, q):
    """D(p || q) in k: the store, over k T, of a thing with the shares p whose rest is q."""
    return float(sum(a * log(a / b) for a, b in zip(np.ravel(p), np.ravel(q)) if a > 0.0))


# ---- films ------------------------------------------------------------------------------------------------------------------------

def films(w, steps, start):
    """Every film with its probability, following only steps that can happen (the same films as in LC1, faster when most cannot)."""
    now = {(i,): float(p) for i, p in enumerate(start) if p > 0.0}
    ways = [[(j, w[i, j]) for j in range(len(w)) if w[i, j] > 0.0] for i in range(len(w))]
    for _ in range(steps):
        now = {path + (j,): p * q for path, p in now.items() for j, q in ways[path[-1]]}
    return now


def told(films_):
    """Mean information a film gives about its direction, in k, when both are equally likely beforehand; ln 2 at most."""
    out = 0.0
    for path, p in films_.items():
        out += p * log(2.0 * p / (p + films_.get(path[::-1], 0.0)))
    return out


def lost_in_the_mixture(films_, at_rest):
    """How far the even mixture of the film and its reverse is from the film at rest, in k."""
    out = 0.0
    for path in set(films_) | {f[::-1] for f in films_}:
        q = 0.5 * (films_.get(path, 0.0) + films_.get(path[::-1], 0.0))
        out += q * log(q / at_rest[path])
    return out


def error_from_the_ends(w, steps, start):
    """Error of the best guess from the first and the last picture alone."""
    ends = np.asarray(start, float)[:, None] * np.linalg.matrix_power(w, steps)
    return 0.5 * float(np.minimum(ends, ends.T).sum())


def at_rest_with(weights, links):
    """Chain that uses nothing: the flow between i and j is links[i, j] = links[j, i] both ways, the shares at rest go as weights."""
    pi_ = np.asarray(weights, float) / np.sum(weights)
    w = np.asarray(links, float) / pi_[:, None]
    w = w / (1.05 * w.sum(axis=1).max())
    return w + np.diag(1.0 - w.sum(axis=1)), pi_


def swing(miss=0.0):
    """A thing that changes side at every picture, except with the chance miss."""
    return np.array([[miss, 1.0 - miss], [1.0 - miss, miss]])


# ---- a note -----------------------------------------------------------------------------------------------------------------------

def noisy_note(places, err):
    """Chance that the note says m when the thing is at x: right but for err, the wrong ones equally likely; note[m, x]."""
    return np.eye(places) * (1.0 - err) + (1.0 - np.eye(places)) * err / (places - 1)


def held_by(note, shares):
    """Information, in k, that the note holds about where the thing is."""
    both = note * np.asarray(shares, float)[None, :]
    return away_from(both, np.outer(both.sum(axis=1), both.sum(axis=0)))


def error_with_note(w, steps, shares, note, about="first"):
    """Error of the best guess of the direction from the film and a note about the first picture, or about 'either' end, not known which."""
    f = films(w, steps, shares)
    total = 0.0
    for m in range(len(note)):
        joint = {}
        for path, p in f.items():
            right = note[m, path[0]] if about == "first" else 0.5 * (note[m, path[0]] + note[m, path[-1]])
            joint[path] = p * right
        total += lc.best_error(joint)
    return total


# ---- emptying a page, or setting a thing ------------------------------------------------------------------------------------------

def work_to_empty(err, stages):
    """Work, in k T, to leave a page of two places in the empty one but for err: the other place is lifted in equal stages, the page settles
    after each, and at the end the place is let down at once."""
    top = log((1.0 - err) / err)
    lift = np.linspace(0.0, top, stages + 1)
    return float((top / stages) * np.sum(1.0 / (1.0 + np.exp(lift[:-1])))) - err * top


def write_note(page, shares):
    """Joint shares [page, thing] after the thing's place has been added to a page of two places, a step that can be undone."""
    before = np.outer(page, shares)
    return np.array([[before[(m - x) % 2, x] for x in range(2)] for m in range(2)])


def left_after(both, w, steps):
    """What is left of the store, in k T, when the note lies still and the thing goes on for some steps; both sides have two equal places."""
    return away_from(both @ np.linalg.matrix_power(w, steps), np.full((2, 2), 0.25))


# ---- a thing that forgets its start -----------------------------------------------------------------------------------------------

def error_forgotten(p0, rest):
    """Error of the best guess when the last picture owes nothing to the first."""
    ends = np.outer(p0, rest)
    return 0.5 * float(np.minimum(ends, ends.T).sum())


def _range(s):
    """Lowest and highest p0/rest of the best start of width s."""
    low = s / float(np.expm1(s)) if s < 700.0 else 0.0
    return low, low + s


def width_for(err):
    """Width s of the best start of a thing that forgets: ln(p0/rest) lies evenly over a range s, and the error is (1 - lowest)/s."""
    lo, hi = 1e-6, 2.0 / err
    for _ in range(200):
        s = 0.5 * (lo + hi)
        lo, hi = (s, hi) if (1.0 - _range(s)[0]) / s > err else (lo, s)
    return 0.5 * (lo + hi)


def least_store_forgotten(err):
    """Least store at the start, in k T, for a thing whose last picture owes nothing to the first; about ln(1/err) - 1."""
    low, high = _range(width_for(err))
    return log(high) - 1.0 + low


def floor_line(s):
    """(a, s): the store of any start of a thing that forgets is at least a - s * error; it touches the least store at the width s."""
    return log(_range(s)[1]), s


# ---- a machine that empties its page, writes and swings ---------------------------------------------------------------------------

STAGES, PLACES = 4, 2


def machine(drive, stay=0.2):
    """Chain over (stage, page, thing), four stages in a ring: write, swing, clear the page by the thing's new place, swing back. Every step
    can be undone; the odds to go on rather than back are exp(drive)."""
    n = STAGES * PLACES * PLACES
    w = np.eye(n) * stay
    on = (1.0 - stay) / (1.0 + exp(-drive))
    for s in range(STAGES):
        for m in range(2):
            for x in range(2):
                here = state(s, m, x)
                there = state((s + 1) % STAGES, *_act(s, m, x))
                w[here, there] += on
                w[there, here] += (1.0 - stay) - on
    return w


def _act(stage, m, x):
    if stage == 0:
        return m ^ x, x
    if stage == 2:
        return m ^ x ^ 1, x
    return m, x ^ 1


def state(stage, m, x):
    return 4 * stage + 2 * m + x


def going_round():
    """The machine at any stage, its page always empty when it comes to write: the shares when it runs steadily, whatever the drive."""
    p = np.zeros(STAGES * PLACES * PLACES)
    for x in range(2):
        m, y = 0, x
        for s in range(STAGES):
            p[state(s, m, y)] = 1.0 / (2 * STAGES)
            m, y = _act(s, m, y)
    return p


def at_the_first_stage():
    """The machine known to be about to write on an empty page, the thing on either side."""
    p = np.zeros(STAGES * PLACES * PLACES)
    p[[state(0, 0, 0), state(0, 0, 1)]] = 0.5
    return p


# ---- the whole world --------------------------------------------------------------------------------------------------------------

def most_entropy_of_the_universe(hubble=67.36, share=0.6847):
    """Entropy, in k, of the last horizon in flat Lambda-CDM (Planck 2018): the most our part of the universe could hold."""
    rate = hubble * 1e3 / 3.0856775814913673e22 * sqrt(share)
    return 4.0 * pi * (lc.C / rate) ** 2 / lc.area_per_k()
