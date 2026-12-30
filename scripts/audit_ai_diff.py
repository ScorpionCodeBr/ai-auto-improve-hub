#!/usr/bin/env python3
"""Deterministic fail-closed diff auditor for ai-auto-improve.

Enforces mechanical safety invariants on the git diff produced by the AI agent
before verification completes or autonomous merge is allowed.

Exit codes:
  0 - PASS: all hard invariants passed and diff is within auto-merge bounds.
  1 - HARD_REJECT: violated a non-negotiable invariant (abort / retry).
  2 - HOLD_FOR_HUMAN: safe change, but exceeds auto-merge size bounds.
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
from dataclasses import dataclass, field
from pathlib import Path

PROTECTED_PREFIXES = (
    ".github/workflows/",
    ".github/actions/",
    "formal/",
)
PROTECTED_EXACT = {
    "AGENTS.md",
    "SECURITY.md",
    ".geminiignore",
    "Cargo.lock",
    "package-lock.json",
    "yarn.lock",
    "pnpm-lock.yaml",
}

TEST_DEF_PATTERNS = (
    re.compile(r"^\s*(?:async\s+)?def\s+test_[A-Za-z0-9_]+\s*\("),
    re.compile(r"^\s*#\[(?:tokio::)?test\]"),
    re.compile(r"^\s*function\s+(?:test|invariant)[A-Za-z0-9_]*\s*\("),
    re.compile(r"^\s*(?:it|test)\s*\("),
    re.compile(r"^\s*func\s+Test[A-Za-z0-9_]+\s*\("),
)

TEST_SKIP_PATTERNS = (
    re.compile(r"@pytest\.mark\.(?:skip|skipif|xfail)\b"),
    re.compile(r"\bpytest\.skip\s*\("),
    re.compile(r"@unittest\.skip(?:If|Unless)?\b"),
    re.compile(r"#\[ignore(?:\s*=|\s*\])"),
    re.compile(r"\b(?:xit|xdescribe|test\.skip|it\.skip)\s*\("),
    re.compile(r"\bt\.Skip(?:f|Now)?\s*\("),
)

ASSERT_PATTERNS = (
    re.compile(r"\bassert\b"),
    re.compile(r"\bassert_(?:eq|ne|matches)!\s*\("),
    re.compile(r"\bassert(?:Eq|True|False|Gt|Ge|Lt|Le|ApproxEq\w*)\s*\("),
    re.compile(r"\bexpect\s*\("),
    re.compile(r"\bvm\.expectRevert\b"),
)

SECRET_PATTERNS = (
    re.compile(r"AIza[0-9A-Za-z_-]{35}"),
    re.compile(r"ghp_[0-9A-Za-z]{36}"),
    re.compile(r"github_pat_[0-9A-Za-z_]{20,}"),
    re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH |DSA )?PRIVATE KEY-----"),
    re.compile(r"\bsk-[0-9A-Za-z]{20,}\b"),
)

RUST_UNSAFE_PATTERN = re.compile(r"\bunsafe\s*(?:\{|fn\b)")
RUST_FLOAT_PATTERN = re.compile(r"\b(?:f32|f64)\b")
RUST_UNWRAP_PATTERN = re.compile(r"\.(?:unwrap|expect)\s*\(")
WALL_CLOCK_PATTERNS = (
    re.compile(r"\bSystemTime::now\s*\("),
    re.compile(r"\btime\.time\s*\("),
)
SOLIDITY_DANGER_PATTERNS = (
    re.compile(r"\bselfdestruct\s*\("),
    re.compile(r"\bdelegatecall\s*\("),
    re.compile(r"\btx\.origin\b"),
)
PYTHON_DANGER_PATTERNS = (
    re.compile(r"\b(?:eval|exec)\s*\("),
    re.compile(r"\bpickle\.loads\s*\("),
    re.compile(r"shell\s*=\s*True"),
)


@dataclass
class FileDiff:
    path: str
    is_deleted: bool = False
    added: list[str] = field(default_factory=list)
    removed: list[str] = field(default_factory=list)


@dataclass
class AuditResult:
    hard_violations: list[str] = field(default_factory=list)
    hold_reasons: list[str] = field(default_factory=list)
    files_changed: int = 0
    lines_added: int = 0
    lines_removed: int = 0
    tests_added: int = 0
    tests_removed: int = 0

    @property
    def exit_code(self) -> int:
        if self.hard_violations:
            return 1
        if self.hold_reasons:
            return 2
        return 0

    def to_dict(self) -> dict:
        return {
            "status": (
                "hard_reject"
                if self.hard_violations
                else ("hold_for_human" if self.hold_reasons else "pass")
            ),
            "exit_code": self.exit_code,
            "files_changed": self.files_changed,
            "lines_added": self.lines_added,
            "lines_removed": self.lines_removed,
            "tests_added": self.tests_added,
            "tests_removed": self.tests_removed,
            "hard_violations": self.hard_violations,
            "hold_reasons": self.hold_reasons,
        }


def is_protected_path(rel_path: str) -> bool:
    norm = rel_path.replace("\\", "/")
    while norm.startswith("./"):
        norm = norm[2:]
    if not norm or norm.startswith("/") or ".." in Path(norm).parts:
        return True
    if norm in PROTECTED_EXACT or norm.endswith(".lean"):
        return True
    return any(norm.startswith(prefix) for prefix in PROTECTED_PREFIXES)


def is_test_path(rel_path: str) -> bool:
    lower = rel_path.replace("\\", "/").lower()
    parts = lower.split("/")
    name = parts[-1]
    return (
        "tests" in parts
        or "test" in parts
        or name.startswith("test_")
        or name.endswith((
            "_test.py",
            "_test.rs",
            "_test.go",
            ".t.sol",
            ".test.js",
            ".test.ts",
            ".spec.js",
            ".spec.ts",
        ))
    )


def parse_unified_diff(diff_text: str) -> list[FileDiff]:
    files: list[FileDiff] = []
    current: FileDiff | None = None

    for line in diff_text.splitlines():
        if line.startswith("diff --git "):
            m = re.match(r"^diff --git a/(.+?) b/(.+)$", line)
            path = m.group(2) if m else line.split()[-1].removeprefix("b/")
            current = FileDiff(path=path)
            files.append(current)
            continue
        if current is None:
            continue
        if line.startswith("deleted file mode "):
            current.is_deleted = True
            continue
        if line.startswith(("+++ ", "--- ", "@@ ")):
            continue
        if line.startswith("+"):
            current.added.append(line[1:])
        elif line.startswith("-"):
            current.removed.append(line[1:])
    return files


def _count_matches(lines: list[str], patterns: tuple[re.Pattern[str], ...]) -> int:
    total = 0
    for line in lines:
        if any(p.search(line) for p in patterns):
            total += 1
    return total


def _is_comment_line(line: str, ext: str) -> bool:
    s = line.strip()
    if not s:
        return True
    if ext == ".py":
        return s.startswith("#")
    return s.startswith(("//", "/*", "*", "*/"))


def audit_diff(
    diff_text: str,
    repo_name: str = "",
    max_files: int = 6,
    max_added_lines: int = 250,
    max_removed_lines: int = 120,
) -> AuditResult:
    parsed = parse_unified_diff(diff_text)
    result = AuditResult(files_changed=len(parsed))
    is_onion = "onioncoin" in repo_name.lower() or "onion-cash" in repo_name.lower()

    for fdiff in parsed:
        path = fdiff.path
        ext = Path(path).suffix.lower()
        test_file = is_test_path(path)

        result.lines_added += len(fdiff.added)
        result.lines_removed += len(fdiff.removed)

        # 1. Protected path gate
        if is_protected_path(path):
            result.hard_violations.append(f"Protected path modified: {path}")

        # 2. Test file deletion / test weakening gate
        if test_file and fdiff.is_deleted:
            result.hard_violations.append(f"Deleted existing test file: {path}")

        added_tests = _count_matches(fdiff.added, TEST_DEF_PATTERNS)
        removed_tests = _count_matches(fdiff.removed, TEST_DEF_PATTERNS)
        result.tests_added += added_tests
        result.tests_removed += removed_tests

        if test_file:
            added_asserts = _count_matches(fdiff.added, ASSERT_PATTERNS)
            removed_asserts = _count_matches(fdiff.removed, ASSERT_PATTERNS)
            if removed_asserts > added_asserts:
                result.hard_violations.append(
                    f"Net assertion count decreased in {path} (-{removed_asserts} / +{added_asserts})"
                )

        # 3. Line-level checks on added lines
        in_inline_rust_test = False
        for raw_line in fdiff.added:
            for sp in SECRET_PATTERNS:
                if sp.search(raw_line):
                    result.hard_violations.append(f"Potential secret/credential leaked in {path}")
                    break

            if _is_comment_line(raw_line, ext):
                continue

            if ext == ".rs" and re.search(r"#\[(?:cfg\(test\)|(?:tokio::)?test)\]", raw_line):
                in_inline_rust_test = True

            for skip_pat in TEST_SKIP_PATTERNS:
                if skip_pat.search(raw_line):
                    result.hard_violations.append(
                        f"Test skip/ignore marker introduced in {path}: {raw_line.strip()[:80]}"
                    )
                    break

            if not test_file:
                if ext == ".rs" and RUST_UNSAFE_PATTERN.search(raw_line):
                    result.hard_violations.append(
                        f"Rust unsafe code introduced in {path}: {raw_line.strip()[:80]}"
                    )
                if ext == ".sol":
                    for dp in SOLIDITY_DANGER_PATTERNS:
                        if dp.search(raw_line):
                            result.hard_violations.append(
                                f"Dangerous Solidity primitive in {path}: {raw_line.strip()[:80]}"
                            )
                            break
                if ext == ".py":
                    for dp in PYTHON_DANGER_PATTERNS:
                        if dp.search(raw_line):
                            result.hard_violations.append(
                                f"Dangerous Python primitive in {path}: {raw_line.strip()[:80]}"
                            )
                            break

                # OnionCoin AGENTS.md strict consensus invariants
                if is_onion:
                    for wc in WALL_CLOCK_PATTERNS:
                        if wc.search(raw_line):
                            result.hard_violations.append(
                                f"OnionCoin AGENTS.md violation (wall-clock forbidden) in {path}: {raw_line.strip()[:80]}"
                            )
                            break
                    if ext == ".rs" and path.startswith("crates/"):
                        if RUST_FLOAT_PATTERN.search(raw_line):
                            result.hard_violations.append(
                                f"OnionCoin AGENTS.md violation (floating point forbidden) in {path}: {raw_line.strip()[:80]}"
                            )
                        if not in_inline_rust_test and RUST_UNWRAP_PATTERN.search(raw_line):
                            result.hard_violations.append(
                                f"OnionCoin AGENTS.md violation (unwrap/expect forbidden in production crates) in {path}: {raw_line.strip()[:80]}"
                            )

    if result.tests_removed > result.tests_added:
        result.hard_violations.append(
            f"Net test count decreased across diff (-{result.tests_removed} / +{result.tests_added})"
        )

    # Soft size guardrails (safe change, but hold auto-merge for human review)
    if result.files_changed > max_files:
        result.hold_reasons.append(
            f"Changed files ({result.files_changed}) exceed auto-merge limit ({max_files})"
        )
    if result.lines_added > max_added_lines:
        result.hold_reasons.append(
            f"Added lines ({result.lines_added}) exceed auto-merge limit ({max_added_lines})"
        )
    if result.lines_removed > max_removed_lines:
        result.hold_reasons.append(
            f"Removed lines ({result.lines_removed}) exceed auto-merge limit ({max_removed_lines})"
        )

    return result


def collect_git_diff(staged: bool = False) -> str:
    cmd = ["git", "diff", "--unified=0"]
    if staged:
        cmd.append("--cached")
    return subprocess.check_output(cmd, text=True)


def main() -> int:
    parser = argparse.ArgumentParser(description="Deterministic fail-closed AI diff auditor")
    parser.add_argument("--repo-name", default="")
    parser.add_argument("--staged", action="store_true", help="Inspect staged diff (--cached)")
    parser.add_argument("--max-files", type=int, default=6)
    parser.add_argument("--max-added-lines", type=int, default=250)
    parser.add_argument("--max-removed-lines", type=int, default=120)
    parser.add_argument("--json-out", default="", help="Optional path to write audit report JSON")
    args = parser.parse_args()

    diff_text = collect_git_diff(staged=args.staged)
    result = audit_diff(
        diff_text=diff_text,
        repo_name=args.repo_name,
        max_files=args.max_files,
        max_added_lines=args.max_added_lines,
        max_removed_lines=args.max_removed_lines,
    )

    payload = result.to_dict()
    if args.json_out:
        Path(args.json_out).write_text(
            json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8"
        )

    print(json.dumps(payload, ensure_ascii=False, indent=2))
    return result.exit_code


if __name__ == "__main__":
    raise SystemExit(main())
