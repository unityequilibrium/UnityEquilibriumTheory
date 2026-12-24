"""Method tests for the T059 script on made-up cells (no measured battery value is used)."""

import hashlib
import importlib
import json
from math import log

import numpy as np
import pytest
from scipy.io import savemat

pytestmark = pytest.mark.physics

t59 = importlib.import_module("core.03_lanes.persistence.t059_battery_windows")
wp = importlib.import_module("core.03_lanes.persistence.uet_wear_place")

DAYS = np.r_[0.0, np.linspace(26, 885, 34)]
NODES = [25, 50, 75]


def law_world(w, s, clock=0.14, top=9.0, rng=None, cell=0.02, noise=0.2):
    """Loss = top sqrt(h t + a N), a = <w> d^s: every level X is reached when the law of the script says so."""
    storage = {c: (DAYS, t59.field_loss(DAYS, c)) for c in t59.STORED}
    rate = np.array([(t59.field_loss(885.0, c) / top) ** 2 / 885 for c in t59.STORED])
    use = (1 - clock) / clock * (t59.CLOCK[t59.WIDE] @ rate) / t59.ROUNDS_PER_DAY
    points = {}
    for p in t59.POINTS:
        a = use * (t59.PLACE[p] @ np.asarray(w, float)) * (p[1] / 20) ** s
        loss = top * np.sqrt((t59.CLOCK[p] @ rate + a * t59.ROUNDS_PER_DAY) * DAYS)
        if rng is not None:
            loss = loss * (1 + rng.normal(0, cell / np.sqrt(3))) + np.r_[0, rng.normal(0, noise / np.sqrt(3), len(DAYS) - 1)]
        points[p] = (DAYS, loss)
    return storage, points


def field_world():
    return {c: (DAYS, t59.field_loss(DAYS, c)) for c in t59.STORED}, {p: (DAYS, t59.field_loss(DAYS, *p)) for p in t59.POINTS}


def spread(value=0.012):
    return dict.fromkeys(t59.POINTS, value)


@pytest.mark.parametrize("p", t59.POINTS)
@pytest.mark.parametrize("w", [(1, 1, 1), (4, 1, 2), (2, 1, 5)])
def test_window_average_is_the_place_average_of_wr1(p, w):
    lo, hi = p[0] - p[1] / 2, p[0] + p[1] / 2
    exact = wp.mean_place(lambda x: np.interp(x, NODES, w), lo, hi, NODES)
    assert t59.PLACE[p] @ np.array(w) == pytest.approx(exact, rel=1e-5)


@pytest.mark.parametrize("p", t59.POINTS)
def test_clock_weights(p):
    assert t59.CLOCK[p].sum() == pytest.approx(1)
    assert t59.CLOCK[p] @ np.array(t59.STORED) == pytest.approx(p[0], abs=1e-6)  # linear clock: value at the mean charge


@pytest.mark.parametrize("w", [(1, 1, 1), (3, 1, 1), (2, 1, 4)])
@pytest.mark.parametrize("s", [-0.2, 0.0, 0.3, 0.8])
def test_cells_that_obey_the_law_give_back_q_s_and_w(w, s):
    r = t59.compare(*law_world(w, s))
    assert np.abs(r[3:6]).max() < 4e-3
    assert r[0] == pytest.approx(s, abs=4e-3)
    assert r[1:3] == pytest.approx([w[0] / w[1], w[2] / w[1]], rel=1e-2)


@pytest.mark.parametrize("level", [2.0, 3.5, 5.0, 9.0])
def test_a_stored_cell_runs_on_as_the_square_root_of_time(level):
    loss = 4.0 * np.sqrt(DAYS / DAYS[-1])
    assert t59.stored_rate(level, DAYS, loss) == pytest.approx((4.0 / level) ** 2 / DAYS[-1])
    assert t59.stored_rate(level, DAYS, 0 * loss) == 0


def test_simpler_laws_miss_when_depth_is_remembered():
    r = t59.compare(*law_world((1, 1, 1), 0.4))
    wide, d40, d10, d5 = r[6:10]
    assert wide < d40 < 0 < d10 < d5  # place only: wide windows die sooner, narrow ones later
    r = t59.compare(*law_world((3, 1, 1), 0.0))
    assert np.abs(r[6:10]).max() < 4e-3 and r[10] < log(0.5)  # place only is right; one wear per round misses the low tile


def test_published_fit_fails_the_card_on_the_side_of_long_life():
    r = t59.judge(*field_world(), spread(), draws=200)
    assert r["verdict"] == "FAIL"
    assert r["q"][(50, 5)] == pytest.approx(1.42, abs=0.02) and r["q"][(50, 10)] > 1.2
    assert r["q"][(50, 40)] == pytest.approx(0.89, abs=0.02)
    assert r["s"] == pytest.approx(0.31, abs=0.02)


def test_published_fit_constants():
    """Storage at 50 %: 100 k 0.60225 sqrt(t); the depth term is 1.0923 at 60 % depth and the mean charge does not enter the wear."""
    assert t59.field_loss(1.0, 50, 60) - t59.field_loss(1.0, 50) == pytest.approx(0.1601 * 1.0923 * np.sqrt(12))
    assert t59.field_loss(9.0, 50, 20) == pytest.approx(3 * t59.field_loss(1.0, 50, 20))
    assert t59.field_loss(5.0, 25, 20) - t59.field_loss(5.0, 25) == pytest.approx(t59.field_loss(5.0, 75, 20) - t59.field_loss(5.0, 75))


def test_true_law_passes_with_quiet_cells_and_never_fails():
    got = [t59.judge(*law_world((1, 1, 1), 0.3, rng=np.random.default_rng(i)), spread(), draws=60)["verdict"] for i in range(20)]
    assert got.count("FAIL") == 0 and got.count("PASS") >= 15


def test_noisy_cells_cannot_give_a_pass():
    r = t59.judge(*law_world((1, 1, 1), 0.3), spread(0.08), draws=200)
    assert r["worst_factor"] < 1.01 and r["draws_inside"] < t59.FIRM and r["verdict"] == "INCONCLUSIVE"


@pytest.mark.parametrize("stretch, verdict", [(1.1, "PASS"), (1.28, "INCONCLUSIVE"), (1.45, "FAIL"), (1 / 1.45, "FAIL")])
def test_the_three_outcomes_sit_at_the_limits_of_the_card(stretch, verdict):
    storage, points = law_world((1, 1, 1), 0.3)
    t, loss = points[(50, 10)]
    points[(50, 10)] = (t, loss / np.sqrt(stretch))  # square-root curve: every level is reached 'stretch' times later
    r = t59.judge(storage, points, spread(0.002), draws=60)
    assert r["worst_factor"] == pytest.approx(max(stretch, 1 / stretch), rel=5e-3) and r["verdict"] == verdict


def test_unusable_data_is_inconclusive_not_failed():
    storage, points = law_world((1, 1, 1), 0.3)
    small = {p: (t, loss / 10) for p, (t, loss) in points.items()}
    assert "below" in t59.judge(storage, small, spread(), draws=5)["why"]
    points[(25, 20)] = (DAYS, t59.field_loss(DAYS, 50) * 0.75)  # lives longer than a stored cell
    assert t59.levels(storage[50.0], points)[1] >= t59.MIN_LEVEL
    assert "not positive" in t59.judge(storage, points, spread(), draws=5)["why"]


def test_levels_run_from_half_the_common_level():
    storage, points = law_world((1, 1, 1), 0.0)
    xs, top = t59.levels(storage[50.0], points)
    lowest = min(np.max(loss) for _, loss in [storage[50.0], *points.values()])
    assert top <= lowest < top + 0.5 and xs[-1] == top and top / 2 <= xs[0] < top / 2 + 0.5


def test_script_refuses_without_approval(tmp_path, monkeypatch):
    card = tmp_path / "card.json"
    card.write_text('{"status": "DRAFT"}', encoding="utf-8")
    monkeypatch.setattr(t59, "CARD", card)
    with pytest.raises(SystemExit, match="not approved"):
        t59.main()


# --- the reader, on made-up files in the layout of the data -----------------------------------------------------------------------------


def made_up_files(tmp_path, monkeypatch, damage=None):
    storage, points = law_world((2, 1, 3), 0.3)
    sheet = {}
    for i in range(35):
        sheet[f"A{i + 3}"] = DAYS[i] * 24
        for col, c in zip("GHIJKLMNO", t59.STORED):
            sheet[f"{col}2"] = f"TP_40°C,{c:g}%SOC"
            sheet[f"{col}{i + 3}"] = 3.0 * (1 - storage[c][1][i] / 100)
    if damage == "heading":
        sheet["K2"] = "TP_25°C,50%SOC"
    monkeypatch.setattr(t59, "_sheet", lambda path: sheet)
    stretch = 0.8 if damage == "time" else 1.0
    layout = {"depths": [((50, 100), "CC+CV"), ((50, 100), "CC"), *(((50, d), "CC") for d in (80, 40, 20, 10, 5))],
              "windows": [((m, 20), "CC") for m in (50, 75, 25)]}
    if damage == "missing":
        layout["windows"].pop()
    files = {"storage": tmp_path / "s.xlsx"}
    files["storage"].write_bytes(b"made up")
    for role, cols in layout.items():
        names, mid = np.empty((1, len(cols)), object), np.empty((35, len(cols)))
        for j, (p, how) in enumerate(cols):
            names[0, j] = f"Testpoint Cyclization_40°C_{p[0]}%SOC_{p[1]}%DOD_1C_1C_{how}"
            mid[:, j] = 1 - points.get(p, (None, DAYS * 0.02))[1] / 100
        lost = 1 - mid
        files[role] = tmp_path / f"{role}.mat"
        savemat(files[role], {"Legend_Vec": names, "Y_Axis_Data_Mat": 1.03 * mid, "Y_Axis_Data_Min_Mat": 1.01 * (1 - 1.02 * lost),
                              "Y_Axis_Data_Max_Mat": 1.05 * (1 - 0.98 * lost),  # new cells are not exactly 1
                              "X_Axis_Data_Mat": np.tile((DAYS * 12 * stretch)[:, None], (1, len(cols)))})
    return files, storage, points


def test_reader_puts_every_point_in_its_place(tmp_path, monkeypatch):
    files, storage, points = made_up_files(tmp_path, monkeypatch)
    got_storage, got_points, got_spread = t59.load(files)
    assert set(got_storage) == set(t59.STORED) and set(got_points) == set(t59.POINTS)
    for c in t59.STORED:
        assert got_storage[c][0] == pytest.approx(DAYS) and got_storage[c][1] == pytest.approx(storage[c][1], abs=1e-9)
    for p in t59.POINTS:
        assert got_points[p][0] == pytest.approx(DAYS) and got_points[p][1] == pytest.approx(points[p][1], abs=1e-9)
        assert got_spread[p] == pytest.approx(0.04 / 1.693 / np.sqrt(3), rel=1e-6)


@pytest.mark.parametrize("damage, message", [("heading", "headings"), ("time", "new decision"), ("missing", "missing")])
def test_reader_stops_when_the_files_are_not_as_planned(tmp_path, monkeypatch, damage, message):
    files, *_ = made_up_files(tmp_path, monkeypatch, damage)
    with pytest.raises(SystemExit, match=message):
        t59.load(files)


@pytest.mark.parametrize("wrong", ["record", "file"])
def test_changed_files_are_refused(tmp_path, monkeypatch, wrong):
    (tmp_path / "a.mat").write_bytes(b"data")
    sha = hashlib.sha256(b"other" if wrong == "file" else b"data").hexdigest()
    record = json.dumps({"files": [{"role": "depths", "path": "a.mat", "sha256": sha}]}).encode()
    (tmp_path / "r.json").write_bytes(record)
    entry = {"data_id": t59.DATA_ID, "path": "r.json", "sha256": hashlib.sha256(b"x" if wrong == "record" else record).hexdigest()}
    (tmp_path / "m.json").write_text(json.dumps({"entries": [entry]}), encoding="utf-8")
    monkeypatch.setattr(t59, "ROOT", tmp_path)
    monkeypatch.setattr(t59, "MANIFEST", tmp_path / "m.json")
    with pytest.raises(SystemExit, match="differs"):
        t59._files()
