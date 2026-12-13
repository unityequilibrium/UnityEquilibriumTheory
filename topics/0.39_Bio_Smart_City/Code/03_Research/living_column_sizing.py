"""How thick must living tree trunks be to carry the second floor of a house? Column sizing (topic 0.39, 2026-12-13).

The author's vision (Ref/USER_VISION_RAW.md): ground floor left as soil and garden, people live on the second
floor, trees used as columns instead of concrete.
1. Floor load: 100 m^2 times dead plus live load 2.5 + 2.0 kPa [recall], safety factor 3 (AI choice), on 4 trunks.
2. Crushing: d = sqrt(4 P / (pi sigma_c)) with green-wood compressive strength sigma_c = 10-20 MPa [recall,
   light woods such as the Sompong tree at the low end].
3. Buckling of a 3 m pinned column: P = pi^3 E d^4 / (64 L^2), with green-wood modulus E = 4-8 GPa [recall].
4. Years to reach that diameter at 1-2 cm of trunk diameter per year [recall].
Not UET-distinct: Euler buckling and compressive strength. Note: Doc/NOTE_LIVING_COLUMN_SIZING_2026-12-13.md.
"""
import numpy as np

AREA, Q_DEAD, Q_LIVE, SF, N_COL, L = 100.0, 2.5e3, 2.0e3, 3.0, 4, 3.0

def d_crush(p, sigma):
    return np.sqrt(4 * p / (np.pi * sigma))

def d_buckle(p, e, l):
    return (64 * p * l ** 2 / (np.pi ** 3 * e)) ** 0.25

if __name__ == "__main__":
    p = AREA * (Q_DEAD + Q_LIVE) * SF / N_COL
    print(f"design load per trunk {p/1e3:.0f} kN (100 m^2, 4.5 kPa, safety factor 3, 4 trunks)")
    for sigma, e in ((10e6, 4e9), (20e6, 8e9)):
        dc, db = d_crush(p, sigma), d_buckle(p, e, L)
        d = max(dc, db)
        print(f"sigma {sigma/1e6:.0f} MPa, E {e/1e9:.0f} GPa: crushing {dc*100:.1f} cm, buckling {db*100:.1f} cm; "
              f"need {d*100:.1f} cm, grown in {d*100/2:.0f}-{d*100/1:.0f} years")
