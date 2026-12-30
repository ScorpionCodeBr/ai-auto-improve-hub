"""Unit tests for scripts/update_dashboard.py (offline, deterministic)."""

from __future__ import annotations

import json
from pathlib import Path
from unittest import mock

import pytest

from scripts import update_dashboard as ud


def test_fmt_conclusion_mappings():
    assert ud._fmt_conclusion("in_progress", None) == "⏳ em execução"
    assert ud._fmt_conclusion("queued", None) == "⏳ em execução"
    assert ud._fmt_conclusion("completed", "success") == "✅ verde"
    assert ud._fmt_conclusion("completed", "failure") == "❌ falhou"
    assert ud._fmt_conclusion("completed", "cancelled") == "⚪ cancelado"
    assert ud._fmt_conclusion("completed", "timed_out") == "⏱️ timeout"


def test_fmt_date():
    assert ud._fmt_date("2026-12-30T06:38:00Z") == "2026-12-30"
    assert ud._fmt_date(None) == "—"
    assert ud._fmt_date("") == "—"


def test_read_pause_status_active_and_paused(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    ctrl = tmp_path / "control.json"
    monkeypatch.setattr(ud, "CONTROL_PATH", ctrl)

    ctrl.write_text(json.dumps({"paused": False}), encoding="utf-8")
    assert "ATIVO" in ud._read_pause_status()

    ctrl.write_text(json.dumps({"paused": True, "reason": "manutencao"}), encoding="utf-8")
    status = ud._read_pause_status()
    assert "PAUSADO" in status and "manutencao" in status


def test_build_dashboard_with_mocked_api(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    ctrl = tmp_path / "control.json"
    ctrl.write_text(json.dumps({"paused": False}), encoding="utf-8")
    monkeypatch.setattr(ud, "CONTROL_PATH", ctrl)
    monkeypatch.setattr(ud, "REPOS", [("BTC-2140", "Rust", "Seg 01:00 UTC")])

    def fake_api_get(path: str, token: str):
        if "ai-auto-improve.yml/runs" in path:
            return {
                "workflow_runs": [
                    {
                        "status": "completed",
                        "conclusion": "success",
                        "created_at": "2026-12-30T06:00:00Z",
                        "html_url": "https://example.com/ai-run",
                    }
                ]
            }
        if "/actions/runs" in path:
            return {
                "workflow_runs": [
                    {
                        "name": "CI",
                        "status": "completed",
                        "conclusion": "success",
                        "html_url": "https://example.com/ci-run",
                    }
                ]
            }
        if "/pulls?" in path:
            return [{"labels": [{"name": "ai-auto-improve"}]}]
        return None

    with mock.patch.object(ud, "_api_get", side_effect=fake_api_get):
        md = ud.build_dashboard("fake-token")

    assert "BTC-2140" in md
    assert "CI verde:** 1/1" in md
    assert "PRs `ai-auto-improve` abertos:** 1" in md
    assert "https://example.com/ai-run" in md
    assert "https://example.com/ci-run" in md
