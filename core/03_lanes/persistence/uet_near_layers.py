"""Wave NY1 (topic 0.14, page R17): layers whose speeds are close. What holds one thing to a layer around it, and when does a joint beat arise?

Question (author, 2026-12-23: everything sits in many systems at once; 'what time do I wake up'). Page R16 found that a layer much slower than a
thing is its background and a much faster one only an average. What happens in between, when several layers of nearly one speed pull at once,
and can the small ones move the large one?

Physics first. Each thing goes round at its own rate w. A layer pulls it forward when it lags and back when it leads, with at most K. If the
pull can make up the difference of rates, the thing is held and keeps a steady lag; if not, it slips past again and again, only slowed near
the layer's beat. Two pulls of one rate add like arrows, so two layers that pull at opposite times let go.

Field (it has answered this): phase locking (Adler 1946), adding forces as arrows, mean field of coupled oscillators (Kuramoto), noise in a
tilted wave (Stratonovich); near-24 h body clocks held or not by weak light (Wright et al. 2001). All from general knowledge except the last, read
in full. A sine pull is the first term of any weak pull. Mapping layer = periodic surroundings: AI. Gain if it only matches: the third
question of R16 gets a number, K/|difference of rates|.

Results [AI derivation; checked in core/05_tests/physics/test_near_layers.py]. phi: lead of the thing over the layer, d = w - w_layer.
1. dphi/dt = d - K sin(phi). Held if and only if |d| <= K, then sin(phi) = d/K. Not held: mean slip sign(d) sqrt(d^2 - K^2).
2. How near is near: a layer that does not hold shifts the mean rate by d - sqrt(d^2 - K^2), about K^2/(2 d): it fades as one over the distance
   of rates. So far layers, fast or slow, leave next to nothing of their beat.
3. Several layers of one rate at phases a_j: one pull K = |sum K_j e^{i a_j}| at the angle of the sum. Near agreement each phase counts with
   the weight K_j/sum K. Two equal pulls half a turn apart hold nothing.
4. The small moves the large. Two that pull each other (k1 on the first, k2 on the second) join if and only if |w1 - w2| <= k1 + k2, and beat at
   (k2 w1 + k1 w2)/(k1 + k2): a rate of neither, nearer to the one that is pulled less. n small ones on one large: weight of theirs n k/(n k + K),
   so together they carry it once n k passes K.
5. Levels. A joined pair answers a third as one thing with its joint rate: held if and only if |W - w3| <= K3 when both are pulled alike and
   their own bond is tight.
6. Order between a held thing and its layer under noise D: phases spread as e^{(K/D) cos phi} for d = 0, order r = I1/I0, shared information
   I = (K/D) r - ln I0(K/D). T I is the store of that boundary (C_PAIR_STORE): 0 without pull, growing as ln(K/D)/2.

Where it fails: strong pulls (the thing's size or shape changes), pulls that are not sine-like (several beats, 2:1 holding), pulls that depend on
history, more than a pair with unequal pulls. What sets K is not given. Not UET-distinct; T018, T027, T030, T036, T061 stay FAILED.
"""

from __future__ import annotations

import numpy as np
from scipy.special import i0e, i1e


def held(d, K):
    return np.abs(d) <= K


def lead(d, K):
    """Steady lead over the layer while held (radians)."""
    return np.arcsin(np.asarray(d, float) / K)


def slip(d, K):
    """Mean rate of slipping past the layer; zero while held."""
    d = np.asarray(d, float)
    return np.sign(d) * np.sqrt(np.maximum(d * d - K * K, 0.0))


def joint_pull(K, a):
    """Size and phase of several pulls of one rate."""
    z = np.sum(np.asarray(K, float) * np.exp(1j * np.asarray(a, float)))
    return abs(z), float(np.angle(z))


def join(w1, w2, k1, k2):
    """(joined?, common rate) of two that pull each other, k1 on the first, k2 on the second."""
    return bool(abs(w1 - w2) <= k1 + k2), (k2 * w1 + k1 * w2) / (k1 + k2)


def order(K, D):
    """Order r and shared information (nats) between a thing and the layer that holds it, equal rates, noise D."""
    x = K / D
    r = i1e(x) / i0e(x)
    return r, x * r - (np.log(i0e(x)) + x)


def run(w, pull, phi0, t, dt=0.01):
    """RK4 for phases: dphi_i/dt = w_i + sum_j pull[i, j] sin(phi_j - phi_i). Returns times and phases."""
    w, pull = np.asarray(w, float), np.asarray(pull, float)

    def f(p):
        return w + (pull * np.sin(p[None, :] - p[:, None])).sum(1)

    p = np.asarray(phi0, float)
    out = [p]
    for _ in range(int(round(t / dt))):
        a = f(p)
        b = f(p + dt / 2 * a)
        c = f(p + dt / 2 * b)
        p = p + dt / 6 * (a + 2 * b + 2 * c + f(p + dt * c))
        out.append(p)
    return dt * np.arange(len(out)), np.array(out)
