"""Unit tests for scripts/activity_watch.py (offline, deterministic)."""

from __future__ import annotations

from unittest import mock

from scripts import activity_watch as aw


def test_list_public_repos_single_page():
    with mock.patch.object(aw, "api", return_value=[{"name": "a"}, {"name": "b"}]) as api:
        assert aw.list_public_repos() == ["a", "b"]
        api.assert_called_once()
        assert "per_page=100&page=1" in api.call_args.args[0]


def test_list_public_repos_paginates_until_short_page():
    pages = {
        1: [{"name": f"r{i}"} for i in range(100)],
        2: [{"name": "last"}],
    }

    def fake_api(path):
        page = int(path.rsplit("page=", 1)[1].split("&")[0])
        return pages[page]

    with mock.patch.object(aw, "api", side_effect=fake_api):
        names = aw.list_public_repos()
    assert len(names) == 101
    assert names[-1] == "last"


def test_list_public_repos_unusable_listing_returns_none():
    with mock.patch.object(aw, "api", return_value={"unexpected": True}):
        assert aw.list_public_repos() is None
    with mock.patch.object(aw, "api", return_value=[]):
        assert aw.list_public_repos() is None
    with mock.patch.object(aw, "api", side_effect=OSError("offline")):
        assert aw.list_public_repos() is None


def test_list_public_repos_empty_page_after_full_page_ends_listing():
    pages = {1: [{"name": f"r{i}"} for i in range(100)], 2: []}

    def fake_api(path):
        return pages[int(path.rsplit("page=", 1)[1].split("&")[0])]

    with mock.patch.object(aw, "api", side_effect=fake_api):
        assert len(aw.list_public_repos()) == 100


def test_list_public_repos_skips_malformed_items():
    with mock.patch.object(
        aw, "api", return_value=[{"name": "ok"}, {"nope": 1}, "junk", {"name": ""}]
    ):
        assert aw.list_public_repos() == ["ok"]


def test_resolve_repos_falls_back_to_curated_list():
    with mock.patch.object(aw, "list_public_repos", return_value=None):
        assert aw.resolve_repos() == list(aw.REPOS)


def test_resolve_repos_live_listing_covers_new_repos_in_order():
    live = ["vigia-ai", "farol", "alerta-claro", "farol"]
    with mock.patch.object(aw, "list_public_repos", return_value=live):
        resolved = aw.resolve_repos()
    # Known repos keep the curated REPOS order; new public repos follow, sorted.
    assert resolved[0] == "farol"
    assert resolved[1:] == ["alerta-claro", "vigia-ai"]
    # Every live public repo is covered exactly once; nothing else is added.
    assert set(resolved) == set(live)
