"""Sandbox (L0): one iced coffee in all the layers it sits in. Textbook constants, rounded; no claim.

Usable energy is counted against the room (30 C): m c [(T - T0) - T0 ln(T/T0)], and L (T0/Tm - 1) more for ice.
"""

from math import cos, log, radians, sin

G, AU, M_SUN, M_MOON, D_MOON = 6.674e-11, 1.496e11, 1.989e30, 7.342e22, 3.844e8
C, L, T0, TM, SPIN, LAT, KPC = 4186.0, 334e3, 303.15, 273.15, 7.292e-5, radians(13.75), 3.086e19


def usable(m, T):
    return m * C * ((T - T0) - T0 * log(T / T0))


electric = 0.2 * C * 63                                    # 200 g of water, 30 to 93 C
end = (0.2 * C * 85 - 0.2 * L) / (0.4 * C)                 # 200 g coffee at 85 C on 200 g ice at 0 C
ice = 0.2 * L * (T0 / TM - 1) + usable(0.2, TM)
out = {
    "chain, kJ usable": {"electricity": electric / 1e3, "hot water": usable(0.2, 366.15) / 1e3, "coffee 85 C + ice, apart": (usable(0.2, 358.15) + ice) / 1e3, "iced coffee": usable(0.4, TM + end) / 1e3},
    "iced coffee, C": end,
    "time to warm up, min (h = 15 W/m2K, 300 cm2)": 0.4 * C / (15 * 0.03) / 60,
}
for name, v in (("spin of the Earth", 465.1 * cos(LAT)), ("around the Sun", 29.78e3), ("around the Galaxy", 230e3)):
    out[name] = {"m/s": v, "energy of motion / electricity": 0.5 * 0.4 * v**2 / electric}
out["pull of the Sun, m/s2"] = {"common": G * M_SUN / AU**2, "difference across a 10 cm cup": 2 * G * M_SUN / AU**3 * 0.1}
out["pull of the Moon, m/s2"] = {"common": G * M_MOON / D_MOON**2, "difference across a 10 cm cup": 2 * G * M_MOON / D_MOON**3 * 0.1}
turn = 2 * SPIN * sin(LAT)
out["turning of the Earth against the flow's own rate"] = {"swirl in the cup (2 cm/s, 10 cm)": turn * 0.1 / 0.02, "storm (10 m/s, 500 km)": turn * 5e5 / 10}

if __name__ == "__main__":
    for k, v in out.items():
        print(k, {a: float(f"{b:.3g}") for a, b in v.items()} if isinstance(v, dict) else float(f"{v:.3g}"))
