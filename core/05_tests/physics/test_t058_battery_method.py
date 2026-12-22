"""Method tests for the T058 script on made-up cells (no measured battery value is used)."""

import importlib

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


@pytest.mark.skipif(not (t58.ROOT / "docs/data/external/batteries/luh_nmc/private/cells").exists(), reason="raw cell files are kept local")
def test_reader_gives_the_cells_of_the_card():
    """Which cells, their days and round counts; nothing about how the capacity went."""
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
