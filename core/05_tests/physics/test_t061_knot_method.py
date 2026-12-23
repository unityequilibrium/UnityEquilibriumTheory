"""Method tests for the T061 script on made-up birds (no measured gizzard is used)."""

import hashlib
import importlib
import json

import numpy as np
import pytest

pytestmark = pytest.mark.physics

t61 = importlib.import_module("core.03_lanes.persistence.t061_knot_gizzard")
kept = importlib.import_module("core.03_lanes.persistence.uet_kept_paths")
T = np.arange(0, 15, 2.0)


@pytest.mark.parametrize("p", [-2.0, -1.0, -0.4, 0.0, 0.5])
def test_curve_is_the_law_of_kept_paths(p):
    lo, hi, k = 4.8, 7.1, 0.27
    B = k * (hi - lo) / hi**p
    fine = kept.run(lo, B, p, k, lo, 0.01, 1400)[::200]
    assert np.allclose(t61.curve("law", (k, p), lo, hi, True, T), fine, atol=1e-5)
    assert np.allclose(t61.curve("law", (k, p), lo, hi, False, T), kept.idle(T, hi, k, lo), atol=1e-12)
    assert kept.end_size(B, p, k, lo) == pytest.approx(hi, rel=1e-9)


@pytest.mark.parametrize("p", [-1.5, -0.5, 0.0, 0.5])
def test_other_form_solves_its_equation(p):
    """Nothing kept: dx/dt = B x^p - k x, use set by the end size, in both directions."""
    lo, hi, k = 4.8, 7.1, 0.2
    for up, start, end in ((True, lo, hi), (False, hi, lo)):
        fine = kept.run(start, k * end ** (1 - p), p, k, 0.0, 0.01, 1400)[::200]
        assert np.allclose(t61.curve("other_form", (k, p), lo, hi, up, T), fine, atol=1e-5)


def test_one_clock_two_clocks_and_ramp():
    for up in (True, False):
        one = t61.curve("one_clock", (0.3,), 5.0, 8.0, up, T)
        assert np.allclose(one, t61.curve("two_clocks", (0.3, 0.3), 5.0, 8.0, up, T), atol=1e-5)
    split = t61.curve("two_clocks", (0.2, 0.5), 5.0, 8.0, False, T), t61.curve("two_clocks", (0.2, 0.5), 5.0, 8.0, True, T)
    assert split[0][1] == pytest.approx(5 + 3 * np.exp(-0.4)) and split[1][1] == pytest.approx(8 - 3 * np.exp(-1.0))
    down, up = (t61.curve("ramp", (8.0, 4.0), 5.0, 8.0, u, T) for u in (False, True))
    assert np.allclose(down, [8, 7.25, 6.5, 5.75, 5, 5, 5, 5]) and np.allclose(up, [5, 6.5, 8, 8, 8, 8, 8, 8])


def test_carrying_path_comes_back_faster_than_a_way_in():
    mid = [t61.curve("law", (0.3, p), 4.8, 7.1, True, T)[2] for p in (-1.0, 0.0, 0.8)]
    assert mid[0] > mid[1] > mid[2]


@pytest.mark.parametrize("model,q", [("law", (0.25, -1.0)), ("law", (0.35, 0.5)), ("ramp", (8.5, 6.2)), ("two_clocks", (0.2, 0.4)), ("other_form", (0.2, -0.7))])
def test_fit_finds_the_numbers_put_in(model, q):
    ss, got = t61.fit(model, t61.made_up(model, q, 0.0, np.random.default_rng(1)))
    assert ss < 1e-6 and np.allclose(got, q, atol=0.02)


@pytest.mark.parametrize("model,q,verdict", [("law", (0.25, -1.2), "PASS"), ("law", (0.35, 0.6), "FAIL"),
                                             ("ramp", (8.5, 6.2), "FAIL"), ("one_clock", (0.3,), "INCONCLUSIVE")])
def test_verdict_in_a_clear_world(model, q, verdict):
    out = t61.judge(t61.made_up(model, q, 0.05, np.random.default_rng(3)))
    assert out["verdict"] == verdict and out["points"] == 56


def test_score_is_n_log_ratio_of_squares():
    phases = t61.made_up("law", (0.25, -1.0), 0.2, np.random.default_rng(5))
    out = t61.judge(phases)
    r = out["rms_g"]
    for m, v in out["n_ln_ss_over_law"].items():
        assert v == pytest.approx(2 * 56 * np.log(r[m] / r["law"]))
    assert r["law"] <= r["one_clock"] + 1e-9


def record(shift=0.0, wrong=0, phases=7):
    made = t61.made_up("law", (0.25, -1.0), 0.0, np.random.default_rng(1), last=20)[:phases]
    return {"phases": [{"id": f["id"], "up": f["up"], "days": list(f["days"]), "grams": list(f["grams"]),
                        "printed_start_g": f["grams"][0] + (shift if i < wrong else 0.1)} for i, f in enumerate(made)]}


def test_reading_check():
    phases, good = t61.usable(record())
    assert good and all(f["days"][-1] == 14 and len(f["days"]) == 8 for f in phases)
    assert t61.usable(record(0.5, 2))[1] and not t61.usable(record(0.5, 3))[1]
    assert not t61.usable(record(phases=6))[1]
    short = record()
    short["phases"][0]["days"], short["phases"][0]["grams"] = short["phases"][0]["days"][:3], short["phases"][0]["grams"][:3]
    assert not t61.usable(short)[1]


def test_refuses_without_approval_and_checks_the_hash(monkeypatch, tmp_path):
    card = tmp_path / "docs/standard/tests/T061.json"
    card.parent.mkdir(parents=True)
    card.write_text('{"status": "DRAFT"}', encoding="utf-8")
    monkeypatch.setattr(t61, "CARD", card)
    monkeypatch.setattr(t61, "ROOT", tmp_path)
    monkeypatch.setattr(t61.sys, "argv", ["t061"])
    with pytest.raises(SystemExit, match="not approved"):
        t61.main()
    raw = b'{"phases": []}'
    (tmp_path / "r.json").write_bytes(raw)
    entry = {"data_id": "X", "path": "r.json", "sha256": hashlib.sha256(raw).hexdigest()}
    manifest = tmp_path / "docs/standard/data_manifest.json"
    manifest.write_text(json.dumps({"entries": [entry]}), encoding="utf-8")
    assert t61.registered("X") == {"phases": []}
    (tmp_path / "r.json").write_bytes(raw + b" ")
    with pytest.raises(SystemExit, match="sha256"):
        t61.registered("X")
