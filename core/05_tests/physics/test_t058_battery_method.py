"""Method tests for the T058 script on made-up cells (no measured battery value is used)."""

import hashlib
import importlib
import json

import numpy as np
import pytest

pytestmark = pytest.mark.physics

t58 = importlib.import_module("core.03_lanes.persistence.t058_battery_rounds_nmc")
sr = importlib.import_module("core.03_lanes.persistence.uet_store_rounds")

PACES = [(1 / 3, 1 / 3), (1 / 3, 1.0), (1.0, 1.0), (5 / 3, 1.0)]
WINDOWS = {(10, 90): 0.8, (10, 100): 0.9, (0, 100): 1.0}
DAYS = np.r_[0, 7, np.arange(28, 590, 21)].astype(float)
CHECKS = 1 / 21  # rounds per day from check-ups
CLOCK = {10: 0.5, 50: 1.0, 90: 1.3, 100: 1.5}  # made-up clock wear against 50 % charge


def u(c, depth):
    return 0.93 * 24 * depth / (depth * (1 / c[0] + 1 / c[1]) + 1 / 6)


def world(kind, share=0.6, rng=None, noise=0.3, cell=0.03):
    """law: loss = 8 sqrt(h t + a N). root: loss = 8 (sqrt(h t) + m sqrt(N)). fast: law, but wear grows with the charging rate."""
    hs, uS = 1 / 560, u(PACES[0], 0.8)

    def loss(h, N, more):
        if kind == "root":
            return 8 * (np.sqrt(h * DAYS) + more * np.sqrt(hs) * share / (1 - share) * np.sqrt(N / uS))
        return 8 * np.sqrt(h * DAYS + more * hs * share / (1 - share) * N / uS)

    def three(N, clean):
        out = []
        for _ in range(3):
            y = clean if rng is None else clean * (1 + rng.normal(0, cell)) + rng.normal(0, noise, len(DAYS))
            out.append((DAYS, N, y - y[0]))
        return out

    storage = {s: three(CHECKS * DAYS, loss(hs * f, CHECKS * DAYS, 1.0)) for s, f in CLOCK.items()}
    windows = {}
    for w, depth in WINDOWS.items():
        h = hs * sum(t58.storage_weights(*w)[s] * f for s, f in CLOCK.items())
        windows[w] = {c: three((CHECKS + u(c, depth)) * DAYS, loss(h, (CHECKS + u(c, depth)) * DAYS, 1 + (0.8 * (c[0] - 1 / 3) if kind == "fast" else 0)))
                      for c in PACES}
    return storage, windows


def test_time_near_each_stored_charge():
    assert t58.storage_weights(10, 90) == pytest.approx({10: 0.25, 50: 0.5, 90: 0.25, 100: 0.0}, abs=1e-6)
    for w in WINDOWS:
        weight = t58.storage_weights(*w)
        assert sum(weight.values()) == pytest.approx(1)
        if w[0] == 10:  # weights keep the mean charge of the sweep
            assert sum(s * f for s, f in weight.items()) == pytest.approx(sum(w) / 2, rel=1e-6)


def test_law_time_is_the_store_round_life_at_a_constant_pace():
    rng = np.random.default_rng(58)
    for h, a, pace in zip(rng.uniform(1e-4, 5e-3, 30), rng.uniform(1e-4, 2e-3, 30), rng.uniform(1, 16, 30)):
        assert t58.time_law(h, a, DAYS, pace * DAYS) == pytest.approx(sr.life(pace, h, a), rel=1e-10)
        k, m = np.sqrt(h), np.sqrt(a)
        assert t58.time_root(k, m, DAYS, pace * DAYS) == pytest.approx((k + m * np.sqrt(pace)) ** -2, rel=1e-9)


@pytest.mark.parametrize("share", [0.3, 0.6, 0.85])
def test_cells_that_obey_the_law_give_q_one_at_every_level(share):
    r = t58.judge(*world("law", share), draws=1)
    assert r["verdict"] == "PASS" and all(q == pytest.approx(1, abs=2e-3) for q in r["q"].values())
    assert all(v == pytest.approx(1, abs=2e-3) for v in r["wear_per_round_relative"].values())


def test_the_two_forms_part_in_opposite_directions():
    """The square-root sum lets fast paces live longer than the law; wear that grows with the charging rate, shorter."""
    longer, shorter = t58.judge(*world("root", 0.4), draws=1)["q"], t58.judge(*world("fast"), draws=1)["q"]
    assert 1 < longer[PACES[1]] < longer[PACES[2]] < longer[PACES[3]] and longer[PACES[3]] > 1.3
    assert shorter[PACES[1]] > shorter[PACES[2]] > shorter[PACES[3]] and shorter[PACES[3]] < 1 / 1.35


@pytest.mark.parametrize("kind, wrong, right, at_least", [("law", "FAIL", "PASS", 14), ("fast", "PASS", "FAIL", 14)])
def test_verdict_under_check_up_noise(kind, wrong, right, at_least):
    """0.3 % per check-up and 3 % between cells: the opposite verdict must stay rare."""
    rng = np.random.default_rng(58)
    got = [t58.judge(*world(kind, 0.6, rng), draws=40)["verdict"] for _ in range(24)]
    assert got.count(wrong) <= 1 and got.count(right) >= at_least


def test_one_odd_cell_cannot_give_a_pass():
    """Means inside the limit, but the result hangs on one cell of the fastest pace: no PASS."""
    storage, windows = world("law")
    for w in windows:
        t, N, loss = windows[w][PACES[3]][0]
        windows[w][PACES[3]][0] = (t, N, 1.5 * loss)
        for i in (1, 2):
            windows[w][PACES[3]][i] = (t, N, 0.77 * loss)
    r = t58.judge(storage, windows, draws=100)
    assert max(abs(np.log(q)) for q in r["q"].values()) < np.log(1.2) and r["verdict"] == "INCONCLUSIVE"


def test_unusable_data_is_inconclusive_not_failed():
    storage, windows = world("law")
    faint = lambda cells: [(t, N, 0.4 * y) for t, N, y in cells]  # noqa: E731
    r = t58.judge({s: faint(v) for s, v in storage.items()}, {w: {c: faint(v) for c, v in p.items()} for w, p in windows.items()}, draws=1)
    assert r["verdict"] == "INCONCLUSIVE" and "4 %" in r["why"]
    r = t58.judge({s: v for s, v in storage.items()}, {w: {c: storage[50] for c in p} for w, p in windows.items()}, draws=1)
    assert r["verdict"] == "INCONCLUSIVE" and "not positive" in r["why"]


def test_script_refuses_without_approval(tmp_path, monkeypatch):
    card = tmp_path / "card.json"
    card.write_text('{"status": "DRAFT"}', encoding="utf-8")
    monkeypatch.setattr(t58, "CARD", card)
    with pytest.raises(SystemExit, match="not approved"):
        t58.main()


# --- the reader, on made-up files in the layout of the data -----------------------------------------------------------------------------

COLUMNS = ("timestamp_s", "cyc_condition", "cyc_charged", "cap_aged_est_Ah", "total_q_chg_sum_Ah", "total_q_dischg_sum_Ah")
START = 1665602000.0
SETS = {13: 10, 14: 50, 15: 90, 16: 100}
CYCLED = {53 + 4 * i + j: (w, c) for i, w in enumerate([(0, 100), (10, 100), (10, 90)]) for j, c in enumerate(PACES)}


def made_up_files(root, monkeypatch):
    """48 files; each cell has its own fade and pace (from its set and cell number), regular rows in between, and a last check-up after the
    temperature control failed. Returns {(set, cell): (fade Ah/day, charge Ah/day)}."""
    cells, record = root / "cells", {"cells_path": "cells/", "cells": []}
    cells.mkdir()
    truth = {}
    for s in [*SETS, *CYCLED]:
        for n in (1, 2, 3):
            fade, per_day = truth[s, n] = 1e-4 * s + 1e-5 * n, float(s + n)
            rows = []
            for d in [*DAYS, 595.0]:
                out = per_day * d + 3.0
                rows.append((START + 86400 * d, 2, 0, 2.9 - fade * d, out + 1.0, -out))  # full discharge of a check-up: the one to read
                rows.append((START + 86400 * d + 9e3, 2, 1, 9.9, out + 4.0, -out))  # its charge
                rows.append((START + 86400 * d + 9e4, 1, 0, 1.1, out + 5.0, -out - 5.0))  # ordinary cycling
                rows.append((START + 86400 * d + 9e4, 0, 0, "nan", out + 5.0, -out - 5.0))
            text = ";".join(COLUMNS) + "\n" + "".join(";".join(map(str, r)) + "\n" for r in rows)
            f = cells / f"cell_eocv2_P{s:03d}_{n}_S00_C00.csv"
            f.write_bytes(text.encode())
            record["cells"].append({"name": f.name, "sha256": hashlib.sha256(f.read_bytes()).hexdigest()})
    (root / "record.json").write_text(json.dumps(record), encoding="utf-8")
    digest = hashlib.sha256((root / "record.json").read_bytes()).hexdigest()
    (root / "manifest.json").write_text(json.dumps({"entries": [{"data_id": t58.DATA_ID, "path": "record.json", "sha256": digest}]}), encoding="utf-8")
    monkeypatch.setattr(t58, "ROOT", root)
    monkeypatch.setattr(t58, "MANIFEST", root / "manifest.json")
    return truth


def test_reader_takes_the_check_ups_and_puts_every_cell_in_its_place(tmp_path, monkeypatch):
    truth = made_up_files(tmp_path, monkeypatch)
    storage, windows = t58.load()
    assert tuple(storage) == t58.STORED and set(windows) == set(WINDOWS)
    got = {s: storage[q] for s, q in SETS.items()} | {s: windows[w][c] for s, (w, c) in CYCLED.items()}
    for (s, n), (fade, per_day) in truth.items():
        days, rounds, loss = got[s][n - 1]
        assert days == pytest.approx(DAYS, abs=1e-6)  # the check-up on day 595 is left out
        assert rounds == pytest.approx(per_day * DAYS / 2.9, rel=1e-9)
        assert loss == pytest.approx(100 * fade * DAYS / 2.9, abs=1e-9)


@pytest.mark.parametrize("damage, message", [("cells/cell_eocv2_P056_2_S00_C00.csv", "differs"), ("record.json", "mismatch")])
def test_reader_refuses_changed_files(tmp_path, monkeypatch, damage, message):
    made_up_files(tmp_path, monkeypatch)
    f = tmp_path / damage
    f.write_bytes(f.read_bytes() + b" ")
    with pytest.raises(SystemExit, match=message):
        t58.load()


def check_measured_cells():
    """The same reader on the measured files, which are too large for the repository and stay local: days and round counts only.
    Not a test of the suite (it cannot run on GitHub). Run from the repository root with the files in place:
    python -m core.05_tests.physics.test_t058_battery_method"""
    storage, windows = t58.load()
    assert tuple(storage) == t58.STORED and set(windows) == set(WINDOWS)
    for cells in [*storage.values(), *(c for w in windows.values() for c in w.values())]:
        assert len(cells) == 3
        for days, rounds, loss in cells:
            assert days[0] == rounds[0] == loss[0] == 0 and days[1] == pytest.approx(7, abs=0.5) and days[-1] < 560
            assert np.all(np.diff(days) > 0) and np.all(np.diff(rounds) > 0)
    for w, depth in WINDOWS.items():  # measured paces rank as the plan says and lie near the nominal ones with pauses
        per_day = [np.mean([r[3] / d[3] for d, r, _ in windows[w][c]]) for c in PACES]
        assert np.all(np.diff(per_day) > 0) and per_day[0] == pytest.approx(u(PACES[0], depth), rel=0.15)
    print("measured cells: 48 read, days and round counts as planned")


if __name__ == "__main__":
    check_measured_cells()
