"""Net blue-energy power after pumping: which channel gap gives the most?

Question (one sentence): once the work of pumping river and sea water through the narrow channels is paid, which
channel gap gives the most net power per square metre of membrane, and how much is left?

Physics in words, before the numbers:
- A thinner river channel has less electrical resistance, so the gross power rises as the gap shrinks
  (previous wave). But water is viscous: pushing it through a slit costs a pressure drop that grows as 1/h^2
  at a given speed, and pumping power per unit area grows as v^2/h.
- The water cannot move arbitrarily slowly. Each cubic metre of river water carries only 0.756 kWh of mixing
  energy, and a channel that takes out too large a share of it turns the river water salty and kills the
  voltage. So the flow must deliver energy faster than the membrane draws it: P_gross <= u G q, where q is the
  river flow per square metre of membrane and u the share of the mixing energy used (AI choice: u = 0.3, with
  0.6 as a check of sensitivity).
- These pull in opposite directions, so there is a best gap. Expected size (AI guess, before the run): the best
  gap is a few tens of micrometres and pumping takes a modest share, of order 10-30 %, of the gross power.

Nearest field model: laminar slit flow (Hagen-Poiseuille between plates, dp = 12 mu L v / h^2) and the
reverse-electrodialysis gross power of the previous wave; Veerman et al. 2009 discuss the same trade-off with
spacers. Not UET-distinct.

Values: viscosity 1.0e-3 Pa s [recall], flow path length L = 0.10 m (AI choice, a lab-scale stack), spacer-free
channels (an upper bound on net power); a spacer pressure factor of 4 is shown as a sensitivity (AI choice).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from blue_energy_membrane_limit import max_power_per_membrane_area, mixing_energy_per_m3  # noqa: E402

MU = 1.0e-3   # Pa s [recall]
L = 0.10      # m, flow path length (AI choice)
G = mixing_energy_per_m3()


def min_speed(p_gross, h, u):
    """Smallest mean speed such that the river flow supplies p_gross with a share u of its mixing energy.

    One cell pair has one river channel serving two membranes, so the river flow per m^2 of membrane is
    q = v h / (2 L).
    """
    return p_gross * 2 * L / (u * G * h)


def pumping_per_membrane_area(v, h, spacer=1.0):
    """Both channels (river and sea, same gap and speed) pumped through a slit, per m^2 of membrane.

    Per channel per m^2 of footprint: dp * Q / A = (12 mu L v / h^2) (v h) / L = 12 mu v^2 / h.
    Two channels serve two membranes, so the total per m^2 of membrane is the same expression.
    """
    return spacer * 12 * MU * v ** 2 / h


def net_power(h, u=0.3, spacer=1.0):
    gross = max_power_per_membrane_area(h)
    v = min_speed(gross, h, u)
    pump = pumping_per_membrane_area(v, h, spacer)
    return gross, v, pump, gross - pump


def best_gap(u=0.3, spacer=1.0):
    best = None
    for i in range(1, 2001):
        h = i * 0.5e-6  # 0.5 um to 1000 um
        n = net_power(h, u, spacer)[3]
        if best is None or n > best[1]:
            best = (h, n)
    return best


def main():
    print(f"Mixing energy {G / 3.6e6:.3f} kWh/m^3, path length {L} m, viscosity {MU} Pa s")
    print("\nu = 0.3, no spacer:")
    for h_um in (5, 10, 20, 50, 100, 200):
        gross, v, pump, net = net_power(h_um * 1e-6)
        print(f"  gap {h_um:3d} um: gross {gross:6.2f}, speed {v * 100:6.2f} cm/s, pumping {pump:6.2f}, "
              f"net {net:6.2f} W/m^2 ({pump / gross:.0%} of gross)")

    print("\nBest gap:")
    for u in (0.3, 0.6):
        for spacer in (1.0, 4.0):
            h, n = best_gap(u, spacer)
            gross = max_power_per_membrane_area(h)
            print(f"  u {u}, spacer factor {spacer:.0f}: best gap {h * 1e6:5.1f} um, net {n:5.2f} W/m^2, "
                  f"gross there {gross:5.2f}, pumping share {(gross - n) / gross:.0%}")

    print("\nChecks:")
    # 1. Slit-flow pumping from first principles at one point: dp from Poiseuille, power = dp Q.
    h, v = 100e-6, 0.01
    dp = 12 * MU * L * v / h ** 2
    q_per_width = v * h
    direct = dp * q_per_width / L  # per channel per m^2 of footprint
    print(f"  pumping formula {pumping_per_membrane_area(v, h):.10f} vs direct dp*Q/A {direct:.10f} W/m^2")
    # 2. Energy budget: at the minimum speed the membrane uses exactly u of the river's mixing energy.
    gross, v, _, _ = net_power(50e-6)
    q = v * 50e-6 / (2 * L)
    print(f"  used share at minimum speed: {gross / (G * q):.12f} (u = 0.3)")
    # 3. Scaling: at fixed gross, doubling u halves the speed and quarters the pumping.
    p1 = pumping_per_membrane_area(min_speed(5.0, 50e-6, 0.3), 50e-6)
    p2 = pumping_per_membrane_area(min_speed(5.0, 50e-6, 0.6), 50e-6)
    print(f"  pumping ratio u 0.3 / u 0.6: {p1 / p2:.12f} (expected 4)")


if __name__ == "__main__":
    main()
