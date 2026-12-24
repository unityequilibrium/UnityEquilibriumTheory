"""Can a storm use the heat of its own friction again? Two sides of a dispute, and whether data can judge (sandbox, L0, no claim)

A gas goes round a Carnot cycle between Ts and To; all its work is rubbed away at the warm side. The heat taken in on the warm side is then
partly from the sea (Qsea), partly from the rubbing (A). Worked out by summing p dV along the cycle, no efficiency formula used.
    Bister & Emanuel 1998 (as quoted by Makarieva et al., arXiv 1010.5753):  A = (Ts - To)/To  Qsea
    Makarieva & Gorshkov (0910.0543, 1010.5753):                             A <= (Ts - To)/Ts Qsea, and Qsea + A = const
    row law (C_ENERGY_PASSED_ON, room for disorder):                         A/Ts <= Qsea (1/To - 1/Ts)
Run: python sandbox/return_to_place/friction_reused.py
"""
import numpy as np


def cycle(Ts, To, ratio, rub, n=20000, cv=2.5):
    """Net work, heat from the sea, per turn (R = 1). `rub`: share of the net work given back as heat on the warm side."""
    g = cv + 1.0
    k = (Ts / To) ** cv                                    # volume ratio of the two adiabats
    v = [np.linspace(1, ratio, n), None, None, None]
    v[1] = np.linspace(ratio, ratio * k, n)
    v[2] = np.linspace(ratio * k, k, n)
    v[3] = np.linspace(k, 1, n)
    T = [np.full(n, Ts), Ts * (ratio / v[1]) ** (1 / cv), np.full(n, To), Ts * (1 / v[3]) ** (1 / cv)]
    W = [np.trapezoid(t / x, x) for t, x in zip(T, v)]     # work done on each leg
    net, warm = sum(W), W[0]                               # on the warm leg heat taken in = work done
    return net * rub, warm - net * rub


def main():
    Ts, To = 300.0, 200.0
    for r in (1.5, 3.0):
        A, sea = cycle(Ts, To, r, 1.0)
        A0, sea0 = cycle(Ts, To, r, 0.0)
        work0 = cycle(Ts, To, r, 1.0)[0]
        print(f"same turn (expansion x{r}): rubbed away {A:.4f}, from the sea {sea:.4f}; without rubbing the sea gives {sea0:.4f} for work {work0:.4f}")
        print(f"   used / sea: {A / sea:.4f};  (Ts-To)/To = {(Ts - To) / To:.4f};  (Ts-To)/Ts = {(Ts - To) / Ts:.4f};"
              f"  room law: A/Ts = {A / Ts:.6f}, room = {sea * (1 / To - 1 / Ts):.6f}")

    print("\ncan measurements of storms tell the two bounds apart?")
    gap = np.log(Ts / To)
    for name, sk, sd in (("published for major hurricanes (Bell et al. 2012)", 0.40, 0.46), ("both known to 15 %", 0.15, 0.15)):
        s = np.hypot(sk, sd)
        print(f"   {name}: gap ln(Ts/To) = {gap:.2f}, uncertainty of ln(used/sea) = {s:.2f}: {gap / s:.1f} sigma")


if __name__ == "__main__":
    main()
