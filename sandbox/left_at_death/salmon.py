"""Exploration, not a test: sockeye salmon in six creeks (Carlson et al. 2007, PMC3280632, Table 1, read in a search passage before any card).
The fish do not eat, so the store only runs down. Constant outside rate h and a fixed life tau foretell the mean time of the killed from the
share that dies of senescence: q = e^-x, mean time of the killed / tau = 1/x - q/(1 - q). Nothing is fitted."""
import numpy as np

rng = np.random.default_rng(1)
DATA = {  # creek: senescent (mean d, se, n), bear-killed (mean, se, n), other (n)
    "A": ((12.65, .23, 248), (4.36, .12, 828), 65), "Bear": ((13.43, .31, 164), (8.40, .19, 718), 28), "C": ((12.9, .24, 261), (7.36, .17, 889), 30),
    "Hansen": ((10.72, .19, 226), (3.47, .10, 753), 258), "Pick": ((18.46, .31, 276), (11.98, .42, 263), 31), "Yako": ((11.59, .23, 152), (7.16, .15, 771), 24)}


def killed_mean(q):
    x = -np.log(q)
    return 1 / x - q / (1 - q)


def spread_life(q, mean, sd, n=400000):
    """Same with lives spread as a normal: find h that leaves the share q senescent, with the mean of the senescent as seen."""
    from scipy.optimize import brentq

    def run(h, m):
        L = np.maximum(m + sd * z, 0.2)
        T = e / h
        s = L < T
        return s.mean(), L[s].mean(), T[~s].mean()

    z, e = rng.standard_normal(n), rng.exponential(1, n)
    m = mean
    for _ in range(12):
        h = brentq(lambda h: run(h, m)[0] - q, 1e-4, 3)
        m += mean - run(h, m)[1]
    return run(h, m)[2]


if __name__ == "__main__":
    print("creek   share senescent  killed/senescent life seen  constant h, fixed life  with spread lives  late kill index (seen - foretold)/se")
    for k, (s, b, o) in DATA.items():
        q = s[2] / (s[2] + b[2])  # bears and senescence only; stranding and gulls left out
        sd = s[1] * np.sqrt(s[2])
        f, g = killed_mean(q) * s[0], spread_life(q, s[0], sd)
        print(f"{k:7s} {q:.2f}   {b[0]:.2f} / {s[0]:.2f} = {b[0]/s[0]:.2f}   {f:.2f} d   {g:.2f} d   {(b[0]-g)/np.hypot(b[1], .37*s[1]):+.1f}")
