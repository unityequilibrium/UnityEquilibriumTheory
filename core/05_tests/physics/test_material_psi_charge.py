"""Physics tests for wave NP2 (03_lanes/scalar_tensor/uet_material_psi_charge.py)."""

from __future__ import annotations

import csv
import hashlib
import importlib
import json
from pathlib import Path

import numpy as np
import pytest

pytestmark = pytest.mark.physics
mq = importlib.import_module("core.03_lanes.scalar_tensor.uet_material_psi_charge")
ROOT = Path(__file__).resolve().parents[3]
DATA = ROOT / "docs/data/external/gravity/microscope/microscope2022_eta_and_composition.csv"
RNG = np.random.default_rng(5505)


def _v():
    entry = next(e for e in json.loads((ROOT / "docs/standard/data_manifest.json").read_text(encoding="utf-8"))["entries"]
                 if e["data_id"] == "MICROSCOPE22_ETA_COMPOSITION")
    assert hashlib.sha256(DATA.read_bytes()).hexdigest() == entry["sha256"]
    rows = [ln for ln in DATA.read_text(encoding="utf-8").splitlines() if ln and not ln.startswith("#")]
    return {r["quantity"]: float(r["value"]) for r in csv.DictReader(rows)}


V = _v()
ELS = [(mq.Z_OF[e], V[f"{e}_mean_A"], V[f"{e}_atomic_weight"]) for e in mq.Z_OF]


@pytest.mark.parametrize("k", list(RNG.uniform(-2.0, 2.0, size=20)))
def test_charge_linear_in_binding_sensitivity(k):
    """Derivation check: Q = a + b K_B for every element (Q is linear in the binding charge)."""
    for z, a, w in ELS:
        a0, b0 = mq.element_q_parts(z, a, w)
        assert mq.element_q(z, a, w, k) == pytest.approx(a0 + b0 * k, rel=1e-12)


@pytest.mark.parametrize("k", list(RNG.uniform(-2.0, 2.0, size=20)))
def test_hydrogen_limit_through_general_path(k):
    """Limit: an atom with no nuclear binding (one proton, one electron) has Q = (m_p Q_p + m_e)/(m_p + m_e), any K_B."""
    w = (mq.M_P + mq.M_E) / mq.U
    want = (mq.M_P * mq.nucleon_q("p") + mq.M_E) / (mq.M_P + mq.M_E)
    assert mq.element_q(1, 1.0, w, k) == pytest.approx(want, rel=1e-12)


def test_parts_add_up():
    """Identity: Q(K_B=0) = Q_p + electron + isospin + binding pieces."""
    for z, a, w in ELS:
        p = mq.element_parts(z, a, w)
        assert mq.element_q(z, a, w, 0.0) == pytest.approx(mq.nucleon_q("p") + sum(p.values()), rel=1e-12)


@pytest.mark.parametrize("f", list(RNG.uniform(0.0, 1.0, size=20)))
def test_alloy_is_mass_weighted(f):
    """Identity: dM/d ln s is additive, so an alloy's Q is the mass-fraction average (check against summed dM and M)."""
    (z1, a1, w1), (z2, a2, w2) = ELS[0], ELS[3]
    m1, m2 = f / (w1 * mq.U), (1 - f) / (w2 * mq.U)  # moles per unit mass
    dm = m1 * w1 * mq.U * mq.element_q(z1, a1, w1) + m2 * w2 * mq.U * mq.element_q(z2, a2, w2)
    assert mq.alloy([(f, mq.element_q(z1, a1, w1)), (1 - f, mq.element_q(z2, a2, w2))]) == pytest.approx(dm, rel=1e-12)


def test_binding_per_nucleon_is_physical():
    """Known values: binding per nucleon from atomic weights is 8.70 MeV (Ti) and 7.93 MeV (Pt), the nuclear-data values."""
    b = {e: mq.binding_energy(z, a, w) / a for e, (z, a, w) in zip(mq.Z_OF, ELS)}
    assert b["Ti"] == pytest.approx(8.70, abs=0.03) and b["Pt"] == pytest.approx(7.93, abs=0.03)


def test_microscope_pair_cancellation_and_slope():
    """Report: at K_B = 0 the TA6V-PtRh10 charge difference is about 1e-5 (pieces cancel), 100 times below the old lane's
    7.8e-4; the slope in K_B is about -5.7e-4."""
    t0, p0 = mq.microscope_pair(V, 0.0)
    t1, p1 = mq.microscope_pair(V, 1.0)
    assert abs(t0 - p0) < 2e-5
    assert (t1 - p1) - (t0 - p0) == pytest.approx(-5.7e-4, rel=0.03)


@pytest.mark.parametrize("sc", list(RNG.uniform(0.5, 1.5, size=20)))
def test_dd_equals_k_b_route(sc):
    """Second route: the Damour-Donoghue charge equals the a + b K_B charge at the element's effective K_B = -D_A/B
    (scaled), plus the alpha term E_C dln(alpha)/M."""
    for z, a, w in ELS:
        k = sc * mq.effective_k_b(z, a, w)
        want = mq.element_q(z, a, w, k) + mq.coulomb_energy(z, a) * mq.DLN_ALPHA / (w * mq.U)
        assert mq.element_q_dd(z, a, w, sc) == pytest.approx(want, rel=1e-12)


def test_alpha_threshold_running_numeric():
    """Derivation check: alpha^-1(low) = alpha^-1(high) + (2/3pi) sum N_c Q^2 ln(mu/m_f); scaling all m_f by s gives
    d ln alpha/d ln s = +(2 alpha/3 pi) * 8 (numeric derivative)."""
    import math
    ferm = [(1, 1, 0.511), (1, 1, 105.7), (1, 1, 1777.0), (3, 4 / 9, 2.2), (3, 4 / 9, 1270.0), (3, 4 / 9, 172e3),
            (3, 1 / 9, 4.7), (3, 1 / 9, 93.0), (3, 1 / 9, 4180.0)]
    mu, a_hi = 1e7, 1.0 / 127.0
    def a_low(f):
        return 1.0 / (1.0 / a_hi + sum(2 / (3 * math.pi) * n * q * math.log(mu / (m * f)) for n, q, m in ferm))
    e = 1e-6
    d = (math.log(a_low(1 + e)) - math.log(a_low(1 - e))) / (2 * e)
    assert d == pytest.approx(2 * a_low(1.0) / (3 * math.pi) * 8, rel=1e-6)


def test_dd_binding_sensitivity_is_strong():
    """Report: the published binding sensitivity is K_B about -3.7 (Ti) to -4.4 (Pt)."""
    kb = {e: mq.effective_k_b(z, a, w) for e, (z, a, w) in zip(mq.Z_OF, ELS)}
    assert -3.8 < kb["Ti"] < -3.6 and -4.5 < kb["Pt"] < -4.2


def test_microscope_pair_with_published_binding():
    """Report: with Damour-Donoghue binding, Q(TA6V) - Q(PtRh10) = -2.1e-3 (range -1.5e-3 to -2.7e-3 over their error),
    opposite in sign to the old lane's +7.8e-4 and 2.6 times larger; alpha running changes it by about 1 percent."""
    t, p = mq.microscope_pair_dd(V)
    assert -2.15e-3 < t - p < -2.05e-3
    lo = mq.microscope_pair_dd(V, 1 - mq.DD_REL_ERR)
    hi = mq.microscope_pair_dd(V, 1 + mq.DD_REL_ERR)
    assert -1.55e-3 < lo[0] - lo[1] < -1.45e-3 and -2.75e-3 < hi[0] - hi[1] < -2.65e-3
    na = mq.microscope_pair_dd(V, alpha_running=False)
    assert abs((na[0] - na[1]) / (t - p) - 1) < 0.02
