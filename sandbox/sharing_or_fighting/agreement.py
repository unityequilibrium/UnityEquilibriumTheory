"""When does an agreement to share hold? Sandbox, L0. Merged store kept at the agreed barrier a, draws free (M large): the whole is worth
n g / b at the barrier. A member that grabs G before the others notice, after which all take the rest, gets G + (a - G)/n. Holding to the
agreement is better if G <= (n g/b - a)/(n - 1). Grab speed M, seen delta late: G = min(M delta, a). Never seen: needs a <= g/b."""
from math import log
from sharing import rates, merged_var, solve
g, b = 1.0, 0.2
if __name__ == "__main__":
    print("value at the barrier, M = 1000, n=5 s=2:", 5 * (lambda a, V: V(a))(*solve(g, 2.0, b, 1000, 5, 0, True)), "ng/b", 25)
    for s in (1, 2):
        for n, rho in ((2, 0), (5, 0), (20, 0), (100, 0), (2, .5), (5, .5), (20, .5), (5, 1), (20, 1)):
            p, q = rates(n * g, merged_var(s, n, rho), b)
            a = 2 / (p + q) * log(q / p)
            G = (n * g / b - a) / (n - 1)
            print(f"s={s} n={n:3} rho={rho}: barrier {a:7.2f}, whole worth {n*g/b:6.1f}, largest unseen grab {G:6.2f} ({'holds even unseen' if a <= g/b else 'must be seen' if G > 0 else 'never'}), delta M < {G:.2f}; limit g/b {g/b}")
