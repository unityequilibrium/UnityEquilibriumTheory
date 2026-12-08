"""What design would tell 'news expires by the stake' from 'the cue fades' (and what cannot be told apart). Sandbox, L0, no data.

Animals see a danger sign of age a. Response when the belief q1(a) = p + (1-p) e^(-L a) is above the break-even odds q = A/B.
Rival C: the cue itself fades and is answered while its strength e^(-kappa a) is above a threshold that does not depend on hunger.
Rival S: the same decision rule, known in the field (hide until the risk falls to the cost of hiding)."""
import numpy as np

rng = np.random.default_rng(0)


def expiry(q, p, L):
    return np.log((1 - p) / (q - p)) / L


def chance_of_response(age, star, spread=0.35):
    """Individuals differ: log-normal expiry."""
    from scipy.stats import norm
    return 1 - norm.cdf((np.log(age) - np.log(star)) / spread)


if __name__ == "__main__":
    p, L = 0.05, 1.0
    for q in (0.1, 0.2, 0.4):
        print(f"break-even odds {q}: expiry {expiry(q, p, L):.2f} in units of 1/L;  odds x1.5 -> {expiry(min(1.5*q, .99), p, L):.2f}, ratio {expiry(1.5*q,p,L)/expiry(q,p,L):.2f}")
    ages = np.array([0.4, 0.8, 1.6, 3.2])
    for n in (10, 20, 40, 80):
        hit = {"stake": 0, "fade": 0}
        for truth in hit:
            s1, s2 = expiry(0.2, p, L), expiry(0.3, p, L) if truth == "stake" else expiry(0.2, p, L)
            for _ in range(2000):
                k = [rng.binomial(n, chance_of_response(ages, s)) for s in (s1, s2)]
                d = (k[0] - k[1]).sum() / n
                v = sum((x / n * (1 - x / n) / n).sum() for x in k)
                hit[truth] += d / np.sqrt(v + 1e-9) > 1.64
        print(f"n per cell {n}: chance to see fed > hungry if the stake sets expiry {hit['stake']/2000:.2f}, false alarm if the cue only fades {hit['fade']/2000:.2f}")
