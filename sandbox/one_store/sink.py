"""The place waste goes, put into the one store equation (R3F). Sandbox, L0.

Store relative to a sink at Tc: F = U - U0 - Tc (S - S0), so  dF = (1 - Tc/Th) dQ_in - P dt - (S - S0) dTc  (P = Tc sigma).
The sink is itself a system: C dTc/dt = heat dumped - G (Tc - Ts). Work that a structure makes for its own upkeep is burnt inside and
dumped in the same sink (not exported, as it was in waves D1, D2)."""
import numpy as np
from math import sqrt, log
from scipy.optimize import minimize_scalar, minimize


def best(f, hi):
    r = minimize_scalar(lambda x: -f(x), bounds=(1e-12, hi), method="bounded", options={"xatol": 1e-12})
    return -r.fun, r.x


def ceiling(Th, Tc, Kh, Kc, where):
    """Largest steady own use of work; heat J through both contacts (energy conserved); where the work is burnt."""
    K = 1 / (1 / Kh + 1 / Kc)
    dT = Th - Tc
    if where == "exported":
        return K * (sqrt(Th) - sqrt(Tc)) ** 2
    d = (lambda J: Tc + J / Kc) if where == "hot" else (lambda J: Th - J / Kh)
    return best(lambda J: J * (dT - J / K) / d(J), K * dT)[0]


def chain_use(J, N, T0, TN, k):
    """Sum of own use of N structures in a row with burnt work passed on; heat J through 2N contacts of conductance k (inf allowed).
    Stage k uses J (1 - b/a); equal ratio b/a is not exactly best with drops, so the b are optimised."""
    drop = J / k
    room = T0 - TN - 2 * N * drop
    if room <= 0:
        return 0.0

    def use(x):
        w = np.exp(x - x.max())
        w = w / w.sum() * room
        a, tot = T0 - drop, 0.0
        for d in w:
            tot += d / a
            a -= d + 2 * drop
        return tot

    r = minimize(lambda x: -use(x), np.linspace(0.3, 0, N) if N > 1 else np.zeros(1), method="Nelder-Mead" if N < 4 else "BFGS", options={"maxiter": 4000})
    return J * -r.fun


def crowd(q, P, n0, G, Th, Ts, C, b, T, dt=0.002):
    """n structures each taking heat q from a full table at Th; surplus work makes births at b per unit, deficit makes deaths."""
    n, Tc = n0, Ts
    for _ in range(int(T / dt)):
        s = (1 - Tc / Th) * q - P
        Tc += (n * q - G * (Tc - Ts)) / C * dt
        n *= 1 + b * s * dt
    return n, Tc


def two_types(c, P, S, delta, G, Th, Ts, C, T=6000.0, dt=0.01, b=0.05):
    """Two types on one pool R of heat at Th and one sink; store per head 1. Returns numbers, R, Tc."""
    n, R, Tc = np.array([0.1, 0.1]), S / delta / 2, Ts
    c, P = np.array(c), np.array(P)
    for _ in range(int(T / dt)):
        q = c * R
        Rn = R + (S - delta * R - (q * n).sum()) * dt
        Tc += ((q * n).sum() - G * (Tc - Ts)) / C * dt
        n = n * (1 + b * ((1 - Tc / Th) * q - P) * dt)
        R = Rn
    return n, R, Tc


if __name__ == "__main__":
    print("1. one structure, both contacts 1: largest own use, by where the work is burnt; ratio to the exported ceiling of D1")
    for Th, Tc in ((310, 300), (600, 300), (3000, 300), (6000, 3)):
        e = ceiling(Th, Tc, 1, 1, "exported")
        print(f"   Th {Th} Tc {Tc}: exported {e:9.3f}  burnt at the cold end {ceiling(Th,Tc,1,1,'cold')/e:.3f}  at the hot end {ceiling(Th,Tc,1,1,'hot')/e:.3f}")
    print("   good hot contact only (Kh = 1e9, Kc = 1): cold-end ratio against (1+sqrt(Tc/Th))^2/4:", [(round(ceiling(Th, Tc, 1e9, 1, "cold") / ceiling(Th, Tc, 1e9, 1, "exported"), 4), round((1 + sqrt(Tc / Th)) ** 2 / 4, 4)) for Th, Tc in ((310, 300), (600, 300), (6000, 3))])
    print("2. many structures in a row, burnt work handed on as heat, heat J = 1 fixed, T0 = 5800, TN = 250: sum of own use / J")
    for k in (np.inf, 1 / 100, 1 / 1000):
        print(f"   contact drop {1/k if np.isfinite(k) else 0:6.0f} K:", {N: round(chain_use(1.0, N, 5800, 250, k), 3) for N in (1, 2, 3, 5, 10, 20)}, "| limit ln(T0/TN)", round(log(5800 / 250), 3), "| exported total", round(1 - 250 / 5800, 3))
    print("   J free, contacts k = 1: best total, and the exported ceiling of wave D2")
    for T0, TN in ((600, 300), (6000, 300)):
        print(f"   {T0}->{TN}:", {N: (round(best(lambda J: chain_use(J, N, T0, TN, 1.0), (T0 - TN) / (2 * N))[0], 2), round((sqrt(T0) - sqrt(TN)) ** 2 / (2 * N), 2)) for N in (1, 2, 3, 5)})
    print("3. full table, sink limits the number: n* = G [Th (1 - P/q) - Ts]/q, most at q = 2 P Th/(Th - Ts), there G (Th-Ts)^2/(4 Th P)")
    Th, Ts, G, P = 600.0, 300.0, 1.0, 1.0
    for q in (2.5, 4.0, 8.0):
        n, Tc = crowd(q, P, 1.0, G, Th, Ts, 5.0, 0.2, 400)
        print(f"   q={q}: n {n:.2f} (formula {G*(Th*(1-P/q)-Ts)/q:.2f}), Tc {Tc:.1f} (formula {Th*(1-P/q):.1f})   ceiling {G*(Th-Ts)**2/(4*Th*P):.1f}")
    print("4. two types: threshold in R (1 - Tc/Th) = P/c for both limits. types: A c=1 P=1; B c=2 P=1.8; C c=0.5 P=0.45 (P/c = 1, 0.9, 0.9)")
    for name, S, G in (("food limits", 30.0, 1.0), ("sink limits", 20.0, 0.02)):
        for lab, c, P2 in (("A,B", (1, 2), (1, 1.8)), ("A,C", (1, .5), (1, .45))):
            n, R, Tc = two_types(c, P2, S, 1.0, G, 600.0, 300.0, 5.0)
            print(f"   {name} {lab}: n {np.round(n, 3)} R {R:.3f} Tc {Tc:.1f}  R(1-Tc/Th) = {R*(1-Tc/600):.3f}")
    print("5. a store that sits still while the sink warms: heat store C=1 at T=600, sink 300 -> 400")
    ex = lambda T, Tc: (T - Tc) - Tc * log(T / Tc)
    Tc = np.linspace(300, 400, 100001)
    lost = np.trapezoid(np.log(600 / Tc), Tc)
    print("   exergy lost", round(ex(600, 300) - ex(600, 400), 4), " integral of (S - S0) dTc", round(lost, 4), " share", round(lost / ex(600, 300), 3), "; against a fixed last sink at 300 nothing is lost; a work store (battery) loses nothing")
