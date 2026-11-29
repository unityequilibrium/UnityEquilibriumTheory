"""Regression tests for the shared result logger (docs/scripts/core/runners/uet_glass_box.py).

Until 2026-11-29 UETPathManager.get_root() took the first parent folder holding core/ and topics/.
docs/ still holds leftover docs/core/ and docs/topics/ folders from before the 2026-11-19 root move,
so the root resolved to docs/: topic results went under docs/topics/, and any topic other than 0.13
(the only one with a leftover folder there) failed with "Unknown or ambiguous topic". The logger also
printed emoji, which crashed scripts on a Windows console with a legacy code page.
"""

from __future__ import annotations

import io
import sys
from pathlib import Path

import pytest

from docs.scripts.core.runners.uet_glass_box import UETMetricLogger, UETPathManager

ROOT = Path(__file__).resolve().parents[2]


@pytest.fixture(autouse=True)
def _fresh_root_cache():
    UETPathManager._ROOT = None
    yield
    UETPathManager._ROOT = None


def test_root_is_the_repository_root_not_docs() -> None:
    root = UETPathManager.get_root()
    assert root == ROOT
    assert (root / "AGENTS.md").is_file()
    assert root != ROOT / "docs"


def test_topic_log_runs_land_under_root_topics(monkeypatch) -> None:
    created: list[Path] = []
    monkeypatch.setattr(UETPathManager, "new_run", staticmethod(lambda directory, name: created.append(directory) or directory / name))
    path = UETPathManager.get_result_dir("0.25", "probe", category="log")
    assert path == ROOT / "topics" / "0.25_Strategy_Power_Economics" / "Result" / "_Logs" / "probe"
    assert created and created[0].is_relative_to(ROOT / "topics")


def test_logger_messages_survive_a_legacy_windows_code_page(monkeypatch, tmp_path) -> None:
    console = io.TextIOWrapper(io.BytesIO(), encoding="cp1252", errors="strict")
    monkeypatch.setattr(sys, "stdout", console)
    logger = UETMetricLogger("probe", output_dir=str(tmp_path / "run"))
    console.flush()
    assert logger.run_dir == tmp_path / "run"
