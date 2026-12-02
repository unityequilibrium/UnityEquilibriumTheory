"""Does the one store law give Rovelli's (2022, PMC9394364) ceiling on the information a trace can hold? Sandbox, L0.
Route: a memory at Tm receives energy dE from an environment at Te. The store law (OS1) keeps at most (1 - Tm/Te) dE as store.
A store F above equilibrium at Tm holds information F/(k Tm) (Esposito & Van den Broeck 2011: F_neq - F_eq = k T D(p||p_eq)).
So I_max = (1 - Tm/Te) dE/(k Tm) = dE (Te - Tm)/(k Te Tm) = Rovelli's dS/k. With his dE = Cm (Te - Tm)(1 - exp(-tau_m/tau_em)) it is his eq. (6)."""
import numpy as np

k = 1.380649e-23
rng = np.random.default_rng(3)


def store_route(dE, Te, Tm):
    return (1 - Tm / Te) * dE / (k * Tm)


def rovelli(Cm, Te, Tm, tm, tem):
    return Cm * (Te - Tm) ** 2 / (k * Te * Tm) * (1 - np.exp(-tm / tem))


def kl_check(n=6):
    """Store above equilibrium = k T x relative entropy, for a random n-level system kicked out of equilibrium."""
    E = rng.uniform(0, 5, n) * k * 300
    T = 300.0
    peq = np.exp(-E / (k * T)); Z = peq.sum(); peq /= Z
    p = rng.dirichlet(np.ones(n))
    F = lambda q: (q * E).sum() + k * T * (q * np.log(q)).sum()
    return F(p) - F(peq), k * T * (p * np.log(p / peq)).sum()


if __name__ == "__main__":
    worst = 0
    for _ in range(1000):
        Cm, Te, Tm, tm, tem = rng.uniform(.1, 10), rng.uniform(300, 6000), rng.uniform(3, 300), rng.uniform(1, 100), rng.uniform(1, 100)
        dE = Cm * (Te - Tm) * (1 - np.exp(-tm / tem))
        a, b = store_route(dE, Te, Tm), rovelli(Cm, Te, Tm, tm, tem)
        worst = max(worst, abs(a / b - 1))
    print("store route vs Rovelli eq.6, worst relative difference over 1000 random cases:", worst)
    print("store above equilibrium vs kT * relative entropy:", [tuple(f"{v:.6e}" for v in kl_check()) for _ in range(3)])
    print("1 J of sunlight (5800 K) kept by a 300 K memory: store at most", round(1 - 300 / 5800, 3), "J, information at most", f"{store_route(1, 5800, 300) / np.log(2):.2e}", "bits")
    print("same 1 J at Te = 310 K, Tm = 300 K:", f"{store_route(1, 310, 300) / np.log(2):.2e}", "bits")
