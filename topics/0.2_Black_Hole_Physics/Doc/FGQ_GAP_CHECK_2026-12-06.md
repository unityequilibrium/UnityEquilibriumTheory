# FGQ gap check: ZR1's code at Faucher-Giguere & Quataert's settings (2026-12-06)

Question (author chose "No, check FGQ gap", then "คำนวณเลย"): why is ZR1's burned zone (~25 pc) so much larger than
the "< 1 pc" two-temperature cooling radius quoted from FGQ 2012 (Tartenas et al. 2025)? Same physics or a different set-up?

Source read [passages]: FGQ 2012 (arXiv 1204.2547) sec. 2.2 (flow time t_flow = R_s / v_s) and eq. (17), effective proton
cooling time 1.4e9 yr (R/1 kpc)^2 (L/1e46)^-1 (v_s/1000 km/s)^(2/5) (v_in/30,000 km/s)^(8/5); their runs use
L = 1e46 erg/s, v_in = 30,000 km/s, tau_in = 1, outflow speed v_s ~ 1000 km/s.

Method: no new core code. ZR1's `proton_loss` (WC2 Coulomb + Compton equations, `uet_hole_wind_resonance.py`, commit
15da0c65e) and WC1's `t_cool_two_temp_closed` (FGQ eq. 17) at four settings, v_in = 30,000 km/s throughout, flow time r / v_s.
q is the electron share at the shock. Script below (run from the repo root with PYTHONPATH=.).

| setting | eq. 17 radius (pc) | 90%-burned r, q = 0 / 0.09 / 0.17 (pc) | 50%-burned r, same q (pc) |
|---|---|---|---|
| FGQ: L = 1e46, v_s = 1000 km/s | 0.75 | 0.65 / 0.69 / 0.73 | 1.6 / 1.9 / 2.2 |
| L = L(M_sigma) = 4.6e46, v_s = 1000 | 3.46 | 2.97 / 3.16 / 3.37 | 7.3 / 8.5 / 10.2 |
| L = 1e46, v_s = 200 | 7.16 | 5.93 / 6.26 / 6.61 | 15.9 / 18.5 / 21.9 |
| ZR1: L = L(M_sigma), v_s = sigma = 200 | 32.9 | 27.3 / 28.8 / 30.4 | 73 / 85 / 101 |

At FGQ's settings the burned share is 0.71-0.79 at 1 pc and 0.28-0.42 at 3 pc. The ratio of the two end rows, 43.8,
equals L ratio x 5^1.4 (R ~ L / v_s^1.4 from eq. 17) to the printed digits.

Reading:
- ZR1's code reproduces FGQ's own number: 90% of the shocked wind burned inside ~0.7 pc at their settings. No physics differs.
- The gap is the set-up: ZR1 takes a hole at M_sigma shining at Eddington (4.6x FGQ's L) and a shell moving at sigma
  (5x slower, so 5^1.4 = 9.5x larger radius). Together 44x, 0.75 pc -> 33 pc.
- ZR1's earlier 23-25 pc (`ZR1_BURNED_SHARE_PIC_Q_2026-12-05.md`) used the WH1 wind speed at r_h instead of 30,000 km/s;
  same order.
- Which set-up fits the moment that fixes M-sigma is a modelling question: FGQ's v_s ~ 1000 km/s is an escaping
  outflow; King's critical moment has the shell near sigma. The "< 1 pc" quote applies only to the fast case.

Limits: v_s held fixed (no shell dynamics here; TH1/LK1 carry them); q from perpendicular PIC (AI choice of band);
spherical, no mixing. Not UET-distinct: this is FGQ's two-temperature physics checked by a second route.

Big picture: closes the open "ZR1 vs FGQ" item in the uncooled-threshold note. The chain's burned zone near r_h is the
field's own result for a slow shell, so TH1/LK1's "King's gate inside ~10-30 pc" stands on FGQ's physics, not on an
AI set-up error. Gain over existing methods: none; one set of equations reproduces FGQ eq. 17 at their settings.

```python
import sys
sys.path.insert(0, "core/03_lanes/persistence")
from math import log, e
from scipy.optimize import brentq
import uet_hole_wind_cooling as wc
import uet_hole_wind_resonance as zr

KM = wc.KM; PC = wc.PC
v_in = 3.0e4 * KM
L_ms = wc.luminosity(wc.m_sigma(200.0 * KM))
print("L(M_sigma, 200 km/s) = %.3e erg/s, M_sigma = %.3e Msun" % (L_ms, wc.m_sigma(200*KM)/1.989e33))

def r_closed(lum, v_s):
    # t_cool(r) = A r^2, t_flow = r / v_s  ->  r = 1/(A v_s)
    A = wc.t_cool_two_temp_closed(lum, 1.0, v_s, v_in)
    return 1.0 / (A * v_s)

def burned(r, lum, v_s, q):
    return q + (1 - q) * zr.proton_loss(lum, r, v_s, v_in, v_in, q, r / v_s)

def r_share(target, lum, v_s, q):
    f = lambda lr: burned(10.0**lr, lum, v_s, q) - target
    return 10.0 ** brentq(f, log(1e-4 * PC, 10), log(1e5 * PC, 10), xtol=1e-10)

cases = [("FGQ: L=1e46, v_s=1000", 1e46, 1000*KM), ("L=L_Ms, v_s=1000", L_ms, 1000*KM),
         ("L=1e46, v_s=200", 1e46, 200*KM), ("ZR1: L=L_Ms, v_s=200", L_ms, 200*KM)]
for name, lum, vs in cases:
    rc = r_closed(lum, vs)
    row = [name, "closed eq17: %.3f pc" % (rc / PC)]
    for q in (0.0, 0.09, 0.17):
        row.append("q=%.2f r50=%.3f r(1-1/e)=%.3f r90=%.3f pc" % (q, r_share(0.5, lum, vs, q)/PC,
                   r_share(1-1/e, lum, vs, q)/PC, r_share(0.9, lum, vs, q)/PC))
    print(" | ".join(row))
r0 = r_closed(1e46, 1000*KM); r1 = r_closed(L_ms, 200*KM)
print("closed ratio ZR1/FGQ = %.3f ; scaling L * vs^-1.4 = %.3f" % (r1/r0, (L_ms/1e46) * 5**1.4))
# burned share at 1 pc for FGQ settings
for r in (0.3, 1, 3, 10):
    print("FGQ settings, r=%g pc: burned(q=0)=%.3f burned(q=0.17)=%.3f" % (r, burned(r*PC,1e46,1000*KM,0), burned(r*PC,1e46,1000*KM,0.17)))
```
