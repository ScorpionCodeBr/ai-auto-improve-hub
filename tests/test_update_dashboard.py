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
        if "/pulls?state=open" in path:
            return [{"labels": [{"name": "ai-auto-improve"}]}]
        if "/pulls?state=closed" in path:
            return [
                {
                    "number": 9,
                    "title": "test(core): add edge case",
                    "merged_at": "2026-12-30T19:03:00Z",
                    "html_url": "https://example.com/pr/9",
                    "labels": [{"name": "ai-auto-improve"}],
                }
            ]
        return None

    with mock.patch.object(ud, "_api_get", side_effect=fake_api_get):
        md = ud.build_dashboard("fake-token")

    assert "BTC-2140" in md
    assert "CI verde:** 1/1" in md
    assert "PRs `ai-auto-improve` abertos:** 1" in md
    assert "Melhorias IA mergeadas (recentes):** 1" in md
    assert "BTC-2140#9" in md
    assert "Alertas ativos:** nenhum" in md
    assert "https://example.com/ai-run" in md
    assert "https://example.com/ci-run" in md


def test_build_dashboard_consecutive_failure_alert(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    ctrl = tmp_path / "control.json"
    ctrl.write_text(json.dumps({"paused": False}), encoding="utf-8")
    monkeypatch.setattr(ud, "CONTROL_PATH", ctrl)
    monkeypatch.setattr(ud, "REPOS", [("OnionCoin", "Rust", "Diário 04:10 UTC")])

    def fake_api_get(path: str, token: str):
        if "ai-auto-improve.yml/runs" in path:
            return {
                "workflow_runs": [
                    {"status": "completed", "conclusion": "failure", "created_at": "2026-12-30T04:10:00Z", "html_url": "https://example.com/r2"},
                    {"status": "completed", "conclusion": "failure", "created_at": "2026-12-29T04:10:00Z", "html_url": "https://example.com/r1"},
                ]
            }
        if "/actions/runs" in path:
            return {"workflow_runs": []}
        return []

    with mock.patch.object(ud, "_api_get", side_effect=fake_api_get):
        md = ud.build_dashboard("fake-token")

    assert "Alerta de Observabilidade" in md
    assert "OnionCoin" in md


def test_fmt_conclusion_pending():
    assert ud._fmt_conclusion("pending", None) == "⏳ em execução"


def test_list_public_repos_and_fallback(monkeypatch: pytest.MonkeyPatch):
    def ok_api(path: str, token: str):
        assert "/users/" in path and "type=public" in path
        return [{"name": "repo-a"}, {"name": "repo-b"}]

    with mock.patch.object(ud, "_api_get", side_effect=ok_api):
        assert ud._list_public_repos("t") == ["repo-a", "repo-b"]

    with mock.patch.object(ud, "_api_get", return_value=None):
        assert ud._list_public_repos("t") is None

    with mock.patch.object(ud, "_api_get", return_value=[]):
        assert ud._list_public_repos("t") is None

    def paged_api(path: str, token: str):
        page = int(path.rsplit("page=", 1)[1].split("&")[0])
        if page == 1:
            return [{"name": f"r{i}"} for i in range(100)]
        return []

    with mock.patch.object(ud, "_api_get", side_effect=paged_api):
        assert len(ud._list_public_repos("t")) == 100


def test_build_dashboard_covers_all_public_repos(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
):
    ctrl = tmp_path / "control.json"
    ctrl.write_text(json.dumps({"paused": False}), encoding="utf-8")
    monkeypatch.setattr(ud, "CONTROL_PATH", ctrl)
    monkeypatch.setattr(ud, "REPOS", [("BTC-2140", "Rust", "Diário 03:10 UTC")])
    monkeypatch.setattr(ud, "EXTRA_METADATA", {"quantum-monetario": "HTML / CSS"})

    def fake_api_get(path: str, token: str):
        if "/users/" in path and "/repos" in path:
            return [
                {"name": "BTC-2140"},
                {"name": "quantum-monetario"},
                {"name": "brand-new-repo"},
            ]
        if "ai-auto-improve.yml/runs" in path:
            assert "BTC-2140" in path  # only fleet repos are queried for AI runs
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
        if "/languages" in path:
            assert "brand-new-repo" in path
            return {"Python": 300, "HTML": 100}
        if "/actions/runs" in path or "workflows/ci.yml/runs" in path:
            return {"workflow_runs": []}
        return []

    with mock.patch.object(ud, "_api_get", side_effect=fake_api_get):
        md = ud.build_dashboard("fake-token")

    assert "Repositórios monitorados:** 3" in md
    assert "1 no loop diário" in md
    assert "BTC-2140" in md
    assert "quantum-monetario" in md
    assert "brand-new-repo" in md
    assert "Python / HTML" in md  # stack derived from the languages API
    assert md.count(ud.OUTSIDE_LOOP_CELL) == 2  # both non-fleet repos marked


def test_build_dashboard_falls_back_to_repos_table(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
):
    ctrl = tmp_path / "control.json"
    ctrl.write_text(json.dumps({"paused": False}), encoding="utf-8")
    monkeypatch.setattr(ud, "CONTROL_PATH", ctrl)
    monkeypatch.setattr(ud, "REPOS", [("BTC-2140", "Rust", "Diário 03:10 UTC")])

    def fake_api_get(path: str, token: str):
        if "/users/" in path:
            return None  # listing unavailable -> curated table fallback
        if "ai-auto-improve.yml/runs" in path:
            return {"workflow_runs": []}
        if "/actions/runs" in path or "workflows/ci.yml/runs" in path:
            return {"workflow_runs": []}
        return []

    with mock.patch.object(ud, "_api_get", side_effect=fake_api_get):
        md = ud.build_dashboard("fake-token")

    assert "Repositórios monitorados:** 1" in md
    assert "BTC-2140" in md


def test_inspect_repo_ignores_pr_branches_dynamic_and_scheduled_jobs(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
):
    ctrl = tmp_path / "control.json"
    ctrl.write_text(json.dumps({"paused": False}), encoding="utf-8")
    monkeypatch.setattr(ud, "CONTROL_PATH", ctrl)
    monkeypatch.setattr(ud, "REPOS", [("satoshi-bench", "Python", "Diário 20:10 UTC")])

    def fake_api_get(path: str, token: str):
        if "ai-auto-improve.yml/runs" in path:
            return {"workflow_runs": []}
        if "workflows/ci.yml/runs" in path:
            return None
        if "/actions/runs" in path:
            return {
                "workflow_runs": [
                    {
                        "name": "CI",
                        "head_branch": "ai-improve/ephemeral-branch",
                        "event": "pull_request",
                        "status": "completed",
                        "conclusion": "failure",
                        "html_url": "https://example.com/pr-fail",
                    },
                    {
                        "name": "github_actions in / - Update #1",
                        "head_branch": "main",
                        "event": "dynamic",
                        "path": "dynamic/dependabot/dependabot-updates",
                        "status": "completed",
                        "conclusion": "failure",
                        "html_url": "https://example.com/dep-dynamic",
                    },
                    {
                        "name": "Scheduled simulator",
                        "head_branch": "main",
                        "event": "schedule",
                        "status": "pending",
                        "conclusion": None,
                        "html_url": "https://example.com/sched",
                    },
                    {
                        "name": "CI",
                        "head_branch": "main",
                        "event": "push",
                        "status": "completed",
                        "conclusion": "success",
                        "html_url": "https://example.com/main-ci-green",
                    },
                ]
            }
        return []

    with mock.patch.object(ud, "_api_get", side_effect=fake_api_get):
        md = ud.build_dashboard("fake-token")

    assert "CI verde:** 1/1" in md
    assert "https://example.com/main-ci-green" in md
    assert "pr-fail" not in md
    assert "dep-dynamic" not in md
    assert "sched" not in md

