# level: L0_SPECULATIVE (sandbox): finer barriers and two time steps for stale.py
import numpy as np, stale as m
np.set_printoptions(precision=3, suppress=True, linewidth=170)
for s, As in ((.2, np.arange(.12, .42, .02)), (.4, np.arange(.28, .72, .04))):
    a0, v0 = m.definetti(s, .5); cf, vf = m.fixed(s, .5); print(f"s {s}: closed form {a0:.3f} {v0:.4f}, fixed {vf:.4f}")
    for dt, N in ((2e-3, 8000), (1e-3, 8000)):
        taus = [0, .03, .1, .3, 1.]; K, e = m.knowing(s, .5, taus, As, dt=dt, N=N, T=6.)
        for i, t in enumerate(taus): j = K[i].argmax(); print(f"  dt {dt} tau {t:4}: barrier {As[j]:.2f} value {K[i, j]:.3f} +- {e[i, j]:.3f} ratio to tau 0 {K[i, j]/K[0].max():.3f}")
