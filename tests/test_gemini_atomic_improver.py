"""Unit tests for scripts/gemini_atomic_improver.py."""

from __future__ import annotations

from pathlib import Path

import pytest

from scripts import gemini_atomic_improver as gai


def test_is_protected_path_blocks_sensitive_locations() -> None:
    assert gai.is_protected_path(".github/workflows/ci.yml")
    assert gai.is_protected_path("formal/OnionCoinInvariants.lean")
    assert gai.is_protected_path("foo/bar.lean")
    assert gai.is_protected_path("AGENTS.md")
    assert gai.is_protected_path("SECURITY.md")
    assert gai.is_protected_path("../escape.py")
    assert gai.is_protected_path("/etc/passwd")
    assert not gai.is_protected_path("src/app.py")
    assert not gai.is_protected_path("tests/test_app.py")


def test_apply_edits_replace_and_append(tmp_path: Path) -> None:
    src = tmp_path / "src.py"
    src.write_text("def add(a, b):\n    return a + b\n", encoding="utf-8")

    applied = gai.apply_edits(
        tmp_path,
        [
            {
                "path": "src.py",
                "op": "replace",
                "old_text": "return a + b",
                "new_text": "return int(a) + int(b)",
            },
            {
                "path": "src.py",
                "op": "append",
                "new_text": "\ndef zero():\n    return 0\n",
            },
        ],
    )
    assert applied == ["src.py", "src.py"]
    final = src.read_text(encoding="utf-8")
    assert "return int(a) + int(b)" in final
    assert "def zero():" in final


def test_apply_edits_rejects_protected_and_ambiguous(tmp_path: Path) -> None:
    wf = tmp_path / ".github" / "workflows" / "ci.yml"
    wf.parent.mkdir(parents=True)
    wf.write_text("name: CI\n", encoding="utf-8")

    with pytest.raises(ValueError, match="protected"):
        gai.apply_edits(
            tmp_path,
            [{"path": ".github/workflows/ci.yml", "op": "replace", "old_text": "CI", "new_text": "X"}],
        )

    dup = tmp_path / "dup.py"
    dup.write_text("x = 1\nx = 1\n", encoding="utf-8")
    with pytest.raises(ValueError, match="matched 2 times"):
        gai.apply_edits(
            tmp_path,
            [{"path": "dup.py", "op": "replace", "old_text": "x = 1", "new_text": "x = 2"}],
        )


def test_select_context_files_interleaves_sources_and_tests(tmp_path: Path) -> None:
    for name in ("a.py", "b.py", "test_a.py", "test_b.py"):
        (tmp_path / name).write_text(f"# {name}\n", encoding="utf-8")

    selected = gai.select_context_files(
        tmp_path, ["a.py", "b.py", "test_a.py", "test_b.py"], seed="seed-1"
    )
    names = [n for n, _ in selected]
    assert len(names) == 4
    assert any("test" in n for n in names)
    assert any("test" not in n for n in names)
