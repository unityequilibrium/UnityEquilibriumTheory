"""Method tests for the T060 script on made-up cells (no value of the judged figure is used)."""

import hashlib
import importlib
import json

import numpy as np
import pytest

pytestmark = pytest.mark.physics

t60 = importlib.import_module("core.03_lanes.persistence.t060_battery_stuck")
sk = importlib.import_module("core.03_lanes.persistence.uet_stuck_store")

DAYS = np.linspace(0, 885, 60)


def mu(x):
    return 3300 + 60 * np.tanh((np.asarray(x, float) - 0.2) / 0.1) + 25 * np.tanh((np.asarray(x, float) - 0.78) / 0.04)


def stored(rate=0.02):
    return {c: (DAYS, rate * (1 + c / 50) * DAYS) for c in t60.t59.STORED}


def law(p, top, heal, storage):
    """The loss written out by hand from the two-part equation, not through the script."""
    a, b = (p[0] - p[1] / 2) / 100, (p[0] + p[1] / 2) / 100
    z = heal * (mu(b) - mu(a)) / (b - a)
    return 0.02 * (1 + p[0] / 50) * 350 / 12 + top * (1 - np.exp(-z)) / z


@pytest.fixture
def world():
    storage = stored()
    return storage, {p: law(p, 9.0, 0.004, storage) for p in t60.SET}, {p: law(p, 9.0, 0.004, storage) for p in t60.JUDGED}


def test_windows_of_the_card():
    assert len(t60.SET) == 7 and len(t60.JUDGED) == 10 and not set(t60.SET) & set(t60.JUDGED)
    record = t60.registered(t60.REQUEST_ID)
    assert set(map(tuple, record["windows_mean_and_depth_percent"])) == set(t60.SET) | set(t60.JUDGED) | {(50, 100)}


@pytest.mark.parametrize("top, heal, s", [(9, 0.004, 50), (8, 0.0114, 353), (5, 0.02, 0.0), (7, 0.001, 200), (6, 0.01, -80)])
def test_stuck_store_is_the_end_of_the_two_part_equations(top, heal, s):
    """Run the two parts with a push for 350 rounds; the difference of fillings is the stuck store."""
    m = 0.25 / 350
    x = sk.run(lambda y: s * y, 0.5, 0.5, 0.5, heal * m, np.linspace(0, 350, 5), push=0.01 * top * m)
    assert t60.stuck(top, heal, s) == pytest.approx(100 * (x[0, -1] - x[1, -1]), rel=1e-6)


def test_law_gives_back_its_numbers_and_all_ten_windows(world):
    storage, loss, truth = world
    q, pred = t60.predictions(mu, storage, loss)
    assert q == pytest.approx([9.0, 0.004], rel=1e-4)
    assert [pred["law"][p] for p in t60.JUDGED] == pytest.approx([truth[p] for p in t60.JUDGED], abs=1e-4)


def test_storage_part_is_the_average_over_the_window():
    assert t60.broken(stored(), (60, 20)) == pytest.approx(0.02 * 2.2 * 350 / 12)
    bent = stored()
    bent[50.0] = (DAYS, 0.1 * DAYS)  # one stored charge worse than the others: felt more in a narrow window around it
    assert t60.broken(bent, (50, 5)) > t60.broken(bent, (50, 40)) > t60.broken(stored(), (50, 40))


def test_rivals_are_what_the_card_says(world):
    storage, loss, _ = world
    _, pred = t60.predictions(mu, storage, loss)
    assert set(pred["one_loss"].values()) == {float(np.mean(list(loss.values())))}
    line = pred["depth_line"]
    assert line[(40, 10)] == pytest.approx(line[(75, 10)]) and line[(40, 20)] - line[(40, 10)] == pytest.approx((line[(50, 60)] - line[(40, 20)]) / 4)
    assert np.mean([np.polyval(np.polyfit([10, 60], [line[(40, 10)], line[(50, 60)]], 1), p[1]) - loss[p] for p in t60.SET]) == pytest.approx(0, abs=1e-9)
    assert pred["published_fit"][(40, 20)] == pytest.approx(float(t60.t59.field_loss(350 / 12, 40, 20)))


def test_place_curve_repeats_the_windows_it_is_made_of(world):
    storage, loss, _ = world
    _, pred = t60.predictions(mu, storage, loss, t60.SET)
    for p in ((50, 80), (50, 40), (50, 20), (50, 10), (50, 5)):
        assert pred["place_curve"][p] == pytest.approx(loss[p])
    assert pred["place_curve"][(25, 20)] < pred["place_curve"][(50, 20)]


def test_true_law_passes_and_worlds_without_levels_fail(world):
    storage, loss, truth = world
    _, pred = t60.predictions(mu, storage, loss)
    r = t60.judge(pred, loss, {**loss, **truth})
    assert r["verdict"] == "PASS" and r["rms"]["law"] < 1e-4 and r["reading_check_rms"] == 0
    for name in t60.RIVALS:
        r = t60.judge(pred, loss, {**loss, **{p: v + 0.01 for p, v in pred[name].items()}})
        assert r["verdict"] == "FAIL" and r["best_rival"] == name


def flat(law_value, rival):
    """Predictions that are the same in every window, so that the miss can be set by hand."""
    same = lambda v: dict.fromkeys(t60.JUDGED, v)  # noqa: E731
    return {"law": same(law_value), "one_loss": same(rival), "depth_line": same(50.0), "published_fit": same(60.0)}


@pytest.mark.parametrize("law_miss, rival_miss, verdict", [
    (1.45, 1.85, "PASS"), (1.55, 3.0, "INCONCLUSIVE"), (1.95, 3.0, "INCONCLUSIVE"), (2.05, 9.0, "FAIL"),
    (0.79, 1.0, "PASS"), (0.81, 1.0, "INCONCLUSIVE"), (0.99, 1.0, "INCONCLUSIVE"), (1.01, 1.0, "FAIL"), (0.2, 0.1, "FAIL")])
def test_limits_of_the_card(law_miss, rival_miss, verdict):
    loss = dict.fromkeys(t60.SET, 6.0)
    read = {**loss, **dict.fromkeys(t60.JUDGED, 6.0)}
    r = t60.judge(flat(6.0 + law_miss, 6.0 - rival_miss), loss, read)
    assert r["verdict"] == verdict and r["ratio"] == pytest.approx(law_miss / rival_miss)
    assert r["miss"][(40, 10)] == pytest.approx(-law_miss)


def test_the_best_rival_counts():
    loss = dict.fromkeys(t60.SET, 6.0)
    pred = flat(7.0, 3.0) | {"published_fit": dict.fromkeys(t60.JUDGED, 6.5)}
    r = t60.judge(pred, loss, {**loss, **dict.fromkeys(t60.JUDGED, 6.0)})
    assert r["best_rival"] == "published_fit" and r["verdict"] == "FAIL"


@pytest.mark.parametrize("shift, verdict", [(0.95, "PASS"), (1.05, "INCONCLUSIVE")])
def test_reading_check(shift, verdict):
    loss = dict.fromkeys(t60.SET, 6.0)
    read = {**dict.fromkeys(t60.SET, 6.0 + shift), **dict.fromkeys(t60.JUDGED, 6.0)}
    assert t60.judge(flat(6.0, 9.0), loss, read)["verdict"] == verdict


@pytest.mark.parametrize("shared, new, verdict", [(5, 8, "PASS"), (4, 10, "INCONCLUSIVE"), (7, 7, "INCONCLUSIVE")])
def test_windows_that_cannot_be_read(shared, new, verdict):
    loss = dict.fromkeys(t60.SET, 6.0)
    read = {**dict.fromkeys(t60.SET[:shared], 6.0), **dict.fromkeys(t60.JUDGED[:new], 6.0)}
    r = t60.judge(flat(6.0, 9.0), loss, read)
    assert (r["verdict"], r["shared"], r["new"]) == (verdict, shared, new)


def test_reading_file_from_pixels_and_printed_numbers():
    record = {"axis": [[0, 900], [5, 500], [10, 100]], "windows": {"50/60": {"pixel": 460}, "40/10": {"value": 5.2}, "50/100": {"pixel": 740}}}
    assert t60.read_figure(record) == pytest.approx({(50, 60): 5.5, (40, 10): 5.2, (50, 100): 2.0})
    with pytest.raises(SystemExit, match="straight line"):
        t60.read_figure(record | {"axis": [[0, 900], [5, 470], [10, 100]]})
    with pytest.raises(SystemExit, match="at least two axis ticks"):
        t60.read_figure(record | {"axis": [[0, 900]]})
    with pytest.raises(SystemExit, match="not a window"):
        t60.read_figure({"windows": {"30/10": {"value": 1.0}}})


def test_level_curve_is_in_millivolt_and_rises():
    curve = t60.level_curve(t60.registered(t60.REQUEST_ID))
    x = np.arange(0, 1.001, 0.025)
    assert np.all(np.diff(curve(x)) >= 0) and 2000 < curve(0.0) < 3200 < curve(0.5) < 3400
    assert t60.slope(lambda y: 200 * y, (40, 10)) == pytest.approx(200)
    assert t60.slope(lambda y: 200 * y**2, (40, 20)) == pytest.approx(160)


def test_predictions_written_in_the_card_are_those_of_the_script():
    q, pred = t60.predictions(*t60.inputs())
    assert [round(v, 2) for v in pred["law"].values()] == [5.01, 5.13, 5.10, 6.59, 7.69, 7.55, 7.36, 7.09, 6.30, 5.09]
    assert q == pytest.approx([7.89, 0.0114], rel=5e-3)


def test_changed_or_missing_data_is_refused(tmp_path, monkeypatch):
    f = tmp_path / "x.json"
    f.write_text("{}", encoding="utf-8")
    manifest = tmp_path / "m.json"
    entry = {"data_id": "X", "path": str(f), "sha256": hashlib.sha256(b"{}").hexdigest()}
    manifest.write_text(json.dumps({"entries": [entry]}), encoding="utf-8")
    monkeypatch.setattr(t60.t59, "MANIFEST", manifest)
    assert t60.registered("X") == {}
    with pytest.raises(SystemExit, match="not registered"):
        t60.registered("Y")
    f.write_text("{ }", encoding="utf-8")
    with pytest.raises(SystemExit, match="differs"):
        t60.registered("X")


def test_script_refuses_without_approval(tmp_path, monkeypatch):
    card = tmp_path / "card.json"
    card.write_text('{"status": "DRAFT"}', encoding="utf-8")
    monkeypatch.setattr(t60, "CARD", card)
    monkeypatch.setattr("sys.argv", ["t060"])
    with pytest.raises(SystemExit, match="not approved"):
        t60.main()
