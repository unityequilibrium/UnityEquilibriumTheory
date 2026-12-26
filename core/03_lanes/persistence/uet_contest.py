"""Wave CT1 (paper 1): a contest where the answer is known. Which of two kinds of thing lasts longer, judged from what a viewer sees?

Question (item 3 of core/RESEARCH_DESIGN_TH_2026-12-26.md): does putting the premises together give anything that existing methods do not?
The rules below were written and committed before the contest was run; it is run once with the seed below. The AI built the field and the
contestants, so a win here would be internal (L1) at most.

Field. Two kinds from one world are drawn. The viewer gets, for each, the number seen N (at least 5) and the brightness L, and each of these with chance 1/2:
birth rate b, store F, intake S, share given off eps, rate of hits h. Everything reported is off by 20 percent (L by 10), as a normal error in the logarithm.
Both kinds have the same items reported. Who pays for the light, and how
deep the survey looks, are known to all.
Worlds, in equal numbers:
  one_store    own light, no intake, no hits
  fed_hit      own light, intake up to 95 percent of the burn, hits
  worn         own light, intake, hits in proportion to burn over store
  borrowed     seen by a far lamp; burn, store and intake exist but do not show
  brightening  one store, burn grows by up to a factor 10 as the store empties   (breaks 'constant burn')
  unsteady     as fed_hit, births growing or falling by up to a factor e in a mean life   (breaks 'steady births')
  wrong_share  as one_store, the reported eps is off by a factor e instead of 20 percent, untold    (breaks 'known errors')
Contestants. Each answers 'the first', 'the second' or 'cannot tell'.
  seen_more    more seen lasts longer. Never refuses.
  dim_lasts    the dimmer lasts longer (one equal store each, as in Kipping 2025). Never refuses.
  count        numbers corrected for brightness over births (1/V_max with Little's law). Refuses without b.
  expert       count if b is known; else store over net burn and hits, taking what is not reported as zero (Kelvin's way). Refuses without b and without F and eps.
  premises     every premise gives a range for the life, what is not reported is left open, the ranges are cut with one another:
               numbers over births; at least the life with no intake (S not known), at most the life without hits (h not known), at most 1/h.
               Answers when the two ranges do not overlap.
count and expert answer when their two values differ by more than twice the known error, premises uses ranges of twice the known error.
Balbi and Grimaldi 2024 give no rule for ranking two kinds by brightness and are not entered.
Score: right +1, wrong -1, cannot tell 0; mean over all worlds.
Verdict, fixed beforehand, premises against expert:
  WIN  if the score is higher by 0.01 or more;  TIE if within 0.01;  LOSS if lower by 0.01 or more.
Also reported whatever comes out: every world by itself, share answered, share wrong among the answers, and the price of a wrong answer (in right ones) at which the two are equal.
Expected by the AI before the run: premises wrong less often and silent more often than the expert; ahead in fed worlds, behind or level in one_store.
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np

SEED, PAIRS = 20261226, 40000
WORLDS = ("one_store", "fed_hit", "worn", "borrowed", "brightening", "unsteady", "wrong_share")
ERR, ERR_L = 0.2, 0.1
ITEMS = ("b", "F", "S", "eps", "h")


def life(F, net, h):
    """Mean life of a store F drained at `net` and hit at rate h."""
    with np.errstate(divide="ignore", invalid="ignore"):
        t = np.where(net > 0, F / np.where(net > 0, net, 1), np.inf)
        return np.where(h > 0, -np.expm1(-np.where(h > 0, h, 1) * t) / np.where(h > 0, h, 1), t)


def draw(world, n, rng):
    """n kinds: truth and what a perfect viewer would see."""
    N = lambda: rng.standard_normal(n)
    F, P, eps, b = np.exp(N()), np.exp(N()), 0.3 * np.exp(0.7 * N()), np.exp(N())
    S, h, zero = np.zeros(n), np.zeros(n), np.zeros(n)
    k = np.ones(n)
    if world in ("fed_hit", "worn", "unsteady", "borrowed"):
        S = P * rng.uniform(0, 0.95, n)
        h = P / F * np.exp(N()) * 0.5 if world != "worn" else rng.uniform(0.2, 1) * P / F
    bright = eps * P
    T = life(F, P - S, h)
    alive = T.copy()                                              # number present per birth
    room = 1.5
    if world == "borrowed":
        bright, room = np.exp(1.5 * N()), 0.75                       # size and whiteness, nothing to do with the burn
    if world == "brightening":
        k = rng.uniform(1, 10, n)
        x = (np.arange(200) + 0.5) / 200                            # share of the store spent; burn P k^x
        rate = P[:, None] * k[:, None] ** x
        dt = (F[:, None] / 200) / rate
        T = dt.sum(1)
        seen = dt * (eps[:, None] * rate) ** 1.5
        alive = seen.sum(1) / (bright := (seen * eps[:, None] * rate).sum(1) / seen.sum(1)) ** 1.5
    if world == "unsteady":
        g = rng.uniform(-1, 1) / T                                  # births ~ e^(g t); those alive were born earlier
        alive = _alive_growing(F / (P - S), h + g)
    return dict(T=T, b=b, F=F, S=S, eps=eps, h=h, L=bright, seen=b * alive * bright**room, room=np.full(n, room), own=np.full(n, world != "borrowed"))


def _alive_growing(t, r):
    """Integral of e^(-r u) from 0 to t for any sign of r."""
    small = np.abs(r * t) < 1e-9
    return np.where(small, t, -np.expm1(-r * t) / np.where(small, 1, r))


def report(kinds, world, known, depth, rng):
    """What the viewer is given. depth sets how many are seen."""
    n = len(kinds["T"])
    off = lambda s: np.exp(s * rng.standard_normal(n))
    out = {i: np.where(known[i], kinds[i] * off(1.0 if world == "wrong_share" and i == "eps" else ERR), np.nan) for i in ITEMS}
    out["L"], out["N"] = kinds["L"] * off(ERR_L), rng.poisson(depth * kinds["seen"])
    out["room"], out["own"] = kinds["room"], kinds["own"]
    return out


# --- contestants: +1 the first lasts longer, -1 the second, 0 cannot tell --------------------------------------------
def by_value(v1, v2, e1, e2):
    d, e = np.log(v1) - np.log(v2), 2 * np.sqrt(e1**2 + e2**2)
    return np.where(np.isfinite(d) & (np.abs(d) > e), np.sign(d), 0)


def seen_more(a, b):
    return np.sign(a["N"] - b["N"])


def dim_lasts(a, b):
    return np.sign(b["L"] - a["L"])


def _count(k):
    return k["N"] / k["L"] ** k["room"] / k["b"], np.sqrt(1 / k["N"] + (k["room"] * ERR_L) ** 2 + ERR**2)


def _burn(k):
    return np.where(k["own"], k["L"] / k["eps"], np.nan), np.hypot(ERR, ERR_L)


def count(a, b):
    (x, ex), (y, ey) = _count(a), _count(b)
    return by_value(x, y, ex, ey)


def expert(a, b):
    def energy(k):
        P, e = _burn(k)
        S, h = np.nan_to_num(k["S"]), np.nan_to_num(k["h"])
        return life(k["F"], np.maximum(P - S, 0.02 * P), h), np.hypot(ERR, e)
    (x, ex), (y, ey) = energy(a), energy(b)
    return np.where(np.isfinite(a["b"]), count(a, b), by_value(x, y, ex, ey))


def ranges(k, unit):
    """Lowest and highest life each premise allows, times `unit` for numbers over births (known only up to the size of the survey)."""
    n = len(k["N"])
    low, high = np.zeros(n), np.full(n, np.inf)
    P, eP = _burn(k)
    F, S, h = k["F"], k["S"], k["h"]
    up, down = np.exp(2 * ERR), np.exp(-2 * ERR)
    wide = np.exp(2 * eP)
    ok = np.isfinite(F) & np.isfinite(P)
    knows_S, knows_h = np.isfinite(S), np.isfinite(h)
    net_most = np.where(knows_S, P * wide - np.nan_to_num(S) * down, P * wide)
    net_least = np.where(knows_S, P / wide - np.nan_to_num(S) * up, 0)
    lo = np.where(ok & knows_h, life(np.nan_to_num(F) * down, np.maximum(np.nan_to_num(net_most), 1e-12), np.nan_to_num(h) * up), 0)
    hi = np.where(ok, life(np.nan_to_num(F) * up, np.nan_to_num(net_least), np.nan_to_num(h) * down), np.inf)
    with np.errstate(divide="ignore"):
        hi = np.minimum(hi, np.where(knows_h & (np.nan_to_num(h) > 0), 1 / (np.nan_to_num(h) * down), np.inf))
    v, e = _count(k)
    has = np.isfinite(v)
    c_lo, c_hi = np.where(has, v * np.exp(-2 * e) * unit, 0), np.where(has, v * np.exp(2 * e) * unit, np.inf)
    return np.maximum(low, lo), np.minimum(high, hi), c_lo, c_hi


def premises(a, b, unit):
    la, ha, ca, da = ranges(a, unit)
    lb, hb, cb, db = ranges(b, unit)
    la, ha, lb, hb = np.maximum(la, ca), np.minimum(ha, da), np.maximum(lb, cb), np.minimum(hb, db)
    clash = (la > ha) | (lb > hb)                                    # premises contradict one another: say nothing
    return np.where(clash, 0, np.where(la > hb, 1, np.where(lb > ha, -1, 0)))


def play(world, pairs, rng, all_known=False, depth=None):
    n = 6 * pairs
    kinds = [draw(world, n, rng) for _ in range(2)]
    known = {i: np.ones(n, bool) if all_known else rng.random(n) < 0.5 for i in ITEMS}
    depth = np.exp(rng.uniform(np.log(3), np.log(3000), n)) if depth is None else np.full(n, float(depth))
    a, b = (report(k, world, known, depth, rng) for k in kinds)
    keep = np.flatnonzero((a["N"] >= 5) & (b["N"] >= 5))[:pairs]
    if len(keep) < pairs:
        raise RuntimeError("too few pairs seen")
    cut = lambda d: {k: v[keep] for k, v in d.items()}
    a, b, truth = cut(a), cut(b), np.sign(kinds[0]["T"][keep] - kinds[1]["T"][keep])
    said = dict(seen_more=seen_more(a, b), dim_lasts=dim_lasts(a, b), count=count(a, b), expert=expert(a, b), premises=premises(a, b, 1 / depth[keep]))
    return {k: (float(((v == truth) & (v != 0)).mean()), float(((v == -truth) & (v != 0)).mean())) for k, v in said.items()}, (a, b, truth, kinds, keep, depth[keep])


def main():
    rng = np.random.default_rng(SEED)
    table = {w: play(w, PAIRS, rng)[0] for w in WORLDS}
    names = list(table[WORLDS[0]])
    mean = {k: tuple(float(np.mean([table[w][k][i] for w in WORLDS])) for i in (0, 1)) for k in names}
    score = {k: r - f for k, (r, f) in mean.items()}
    d = score["premises"] - score["expert"]
    (pr, pw), (er, ew) = mean["premises"], mean["expert"]
    out = dict(seed=SEED, pairs_per_world=PAIRS, right_wrong_by_world=table, mean=mean, score=score, difference=d,
               price_of_a_wrong_answer_at_which_equal=(er - pr) / (ew - pw) if ew != pw else None,
               verdict="WIN" if d >= 0.01 else "LOSS" if d <= -0.01 else "TIE")
    path = Path(__file__).resolve().parents[2] / "07_artifacts" / "persistence" / "ct1_contest.json"
    if path.exists():
        raise SystemExit("already run; the contest is run once")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(out, indent=2) + "\n", encoding="utf8", newline="\n")
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
