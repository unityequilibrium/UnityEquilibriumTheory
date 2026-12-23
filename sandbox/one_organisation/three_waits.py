"""Sandbox (topic 0.14, no claim): three organisations with the same mean wait, three different causes.

Question: work waits. Are there too few people, or enough people whom the work does not reach?
Can a count made from the outside (who waits, who is free, who can do what) tell the causes apart,
and does it say which remedy helps?

At any instant, q pieces of work wait and f people are free. Let m be the largest number of waiting
pieces that could start now with a free person able to do them (a matching). Then
    q = m                      not passed on: someone able is free
      + [min(q, f) - m]        wrong skill: someone is free, but nobody free is able
      + [q - min(q, f)]        too few people
is an identity. Integrated over time and divided by the arrival rate it splits the mean wait (Little).

Result: this count at each instant misleads. An hour in which an able person was idle cannot be kept
for later, so the line it leaves behind is met by busy people and is counted as "too few people".
The second ruler compares organisations instead of instants, with the same work and the same people:
    W = [W - W_shared]           not passed on
      + [W_shared - W_all]       wrong skill
      + W_all                    too few people
where W_shared gives work to anyone able and W_all also lets everyone do everything. The order of the
two steps is a convention.

Field models used (nothing here is new): M/M/n and Erlang's formula, separate M/M/1 lines, and
skill-based service. That every kind of work needs enough people able to do it, not only the sum,
is the capacity region of flexible service systems (Tsitsiklis and Xu, arXiv 1505.07648, sec. 2)
and statement 4 of core/UET_THEORY.md. All sizes below are AI choices, not data.
"""
import heapq
import random
import sys
from collections import deque
from concurrent.futures import ProcessPoolExecutor

MEAN = 30.0      # minutes for one piece of work
N = 10           # people
TARGET = 60.0    # the same mean wait in all three organisations, minutes


def erlang_wait(n, rho, mean=MEAN):
    """Mean wait of M/M/n (Erlang C), through the stable recursion for Erlang B."""
    a, b = n * rho, 1.0
    for k in range(1, n + 1):
        b = a * b / (k + a * b)
    c = b / (1 - rho * (1 - b))
    return c * mean / (n * (1 - rho))


def solve(fun, lo, hi):
    for _ in range(100):
        mid = 0.5 * (lo + hi)
        lo, hi = (mid, hi) if fun(mid) < TARGET else (lo, mid)
    return 0.5 * (lo + hi)


def simulate(rate_a, rate_b, able, named, jobs, seed):
    """able: list of (can do A, can do B) per person. named: work is given to one person on arrival.

    Returns mean wait and its three parts, in minutes per piece of work.
    """
    rng = random.Random(seed)
    n, total = len(able), rate_a + rate_b
    who = [[i for i in range(n) if able[i][k]] for k in (0, 1)]
    lines = [deque() for _ in range(n)] if named else [deque(), deque()]
    free, ends = [True] * n, []
    waiting, wait_kind = 0, [0, 0]
    t, nxt, came, warm = 0.0, rng.expovariate(total), 0, jobs // 10
    parts, t0 = [0.0, 0.0, 0.0], None

    while came < jobs:
        now = min(nxt, ends[0][0]) if ends else nxt
        if t0 is not None and waiting:
            fa = sum(1 for i in range(n) if free[i] and able[i][0] and not able[i][1])
            fb = sum(1 for i in range(n) if free[i] and able[i][1] and not able[i][0])
            f = sum(free)
            fab = f - fa - fb
            qa, qb = wait_kind
            only = min(qa, fa) + min(qb, fb)
            m = only + min(fab, qa - min(qa, fa) + qb - min(qb, fb))
            top = min(waiting, f)
            for j, v in enumerate((m, top - m, waiting - top)):
                parts[j] += v * (now - t)
        t = now
        if ends and ends[0][0] <= nxt:
            _, i = heapq.heappop(ends)
            free[i] = True
            if named:
                line = lines[i] if lines[i] else None
            else:
                heads = [lines[k] for k in (0, 1) if able[i][k] and lines[k]]
                line = min(heads, key=lambda d: d[0][0]) if heads else None
            if line:
                _, k = line.popleft()
                waiting -= 1
                wait_kind[k] -= 1
                free[i] = False
                heapq.heappush(ends, (t + rng.expovariate(1 / MEAN), i))
        else:
            came += 1
            if came == warm:
                t0 = t
            k = 0 if rng.random() * total < rate_a else 1
            if named:
                i = rng.choice(who[k])
                target = i if free[i] else None
            else:
                able_free = [i for i in who[k] if free[i]]
                target = rng.choice(able_free) if able_free else None
            if target is not None:
                free[target] = False
                heapq.heappush(ends, (t + rng.expovariate(1 / MEAN), target))
            else:
                (lines[i] if named else lines[k]).append((t, k))
                waiting += 1
                wait_kind[k] += 1
            nxt = t + rng.expovariate(total)
    span = (t - t0) * total
    return [p / span for p in parts]


def organisations():
    few = solve(lambda r: erlang_wait(N, r), 0.5, 0.9999)
    named = solve(lambda r: erlang_wait(1, r), 0.1, 0.9999)
    # skill: 3 can do A only, 7 can do B only; B group at load 0.6; find A's load for the same mean wait
    rb = 7 * 0.6 / MEAN

    def mean_wait(r):
        ra = 3 * r / MEAN
        return (ra * erlang_wait(3, r) + rb * erlang_wait(7, 0.6)) / (ra + rb)

    skill = solve(mean_wait, 0.3, 0.9999)
    both, a, b = (True, True), (True, False), (False, True)
    return {
        "too few people": dict(ra=0.0, rb=N * few / MEAN, able=[both] * N, named=False, load=few),
        "not passed on": dict(ra=0.0, rb=N * named / MEAN, able=[both] * N, named=True, load=named),
        "wrong skill": dict(ra=3 * skill / MEAN, rb=rb, able=[a] * 3 + [b] * 7, named=False,
                            load=(3 * skill + 7 * 0.6) / N),
    }


def remedy(org, what):
    o = dict(org)
    if what == "one more person":          # with the commonest skill
        o["able"] = org["able"] + [org["able"][-1]]
    elif what == "share the line":
        o["named"] = False
    elif what == "teach one person":
        o["able"] = org["able"][:-1] + [(True, True)]
    elif what == "all share, all able":
        o["named"], o["able"] = False, [(True, True)] * len(org["able"])
    return o


REMEDIES = ("as it is", "one more person", "share the line", "teach one person", "all share, all able")


def job(arg):
    key, jobs, seed = arg
    return key, simulate(*key[:2], list(key[2]), key[3], jobs, seed)


def key_of(o):
    """Remedies that change nothing give the same key and are run once."""
    return o["ra"], o["rb"], tuple(o["able"]), o["named"]


def main(jobs=250_000, seeds=8):
    orgs = organisations()
    keys = {(n, w): key_of(remedy(o, w)) for n, o in orgs.items() for w in REMEDIES}
    tasks = [(k, jobs, s) for k in dict.fromkeys(keys.values()) for s in range(seeds)]
    out = {}
    with ProcessPoolExecutor(max_workers=6) as pool:
        for key, p in pool.map(job, tasks):
            out.setdefault(key, []).append(p)
    for name, o in orgs.items():
        print(f"\n{name}: load of all together {o['load']:.3f}, wait by formula {TARGET:.0f} min")
        for what in REMEDIES:
            runs = out[keys[name, what]]
            tot = [sum(r) for r in runs]
            mean = sum(tot) / seeds
            err = (sum((x - mean) ** 2 for x in tot) / (seeds - 1) / seeds) ** 0.5
            split = [sum(r[j] for r in runs) / seeds for j in range(3)]
            print(f"  {what:17s} wait {mean:6.1f} +- {err:4.1f} | not passed {split[0]:5.1f}"
                  f"  wrong skill {split[1]:5.1f}  too few {split[2]:5.1f}")
        w, ws, wa = (sum(sum(r) for r in out[keys[name, x]]) / seeds
                     for x in ("as it is", "share the line", "all share, all able"))
        print(f"  second ruler: not passed {w - ws:5.1f}  wrong skill {ws - wa:5.1f}  too few {wa:5.1f}"
              f"   (formula for the last: {erlang_wait(N, o['load']):.1f})")


if __name__ == "__main__":
    main(*(int(x) for x in sys.argv[1:]))
