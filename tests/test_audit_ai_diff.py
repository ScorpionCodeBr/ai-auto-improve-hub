"""Unit tests for scripts/audit_ai_diff.py."""

from __future__ import annotations

from scripts import audit_ai_diff as aud


def test_clean_test_addition_passes() -> None:
    diff = """diff --git a/tests/test_notebook.py b/tests/test_notebook.py
--- a/tests/test_notebook.py
+++ b/tests/test_notebook.py
@@ -40,0 +41,5 @@
+def test_empty_files_list():
+    result = seal_bundle([])
+    assert result["count"] == 0
"""
    res = aud.audit_diff(diff, repo_name="ScorpionCodeBr/crono-campo")
    assert res.exit_code == 0
    assert res.hard_violations == []
    assert res.hold_reasons == []
    assert res.tests_added == 1


def test_rejects_deleted_tests_and_skip_markers() -> None:
    diff = """diff --git a/tests/test_core.py b/tests/test_core.py
--- a/tests/test_core.py
+++ b/tests/test_core.py
@@ -1,4 +1,2 @@
-def test_critical_invariant():
-    assert 1 + 1 == 2
+@pytest.mark.skip(reason="flaky")
+def test_other():
"""
    res = aud.audit_diff(diff)
    assert res.exit_code == 1
    assert any("skip/ignore" in v for v in res.hard_violations)
    assert any("assertion count decreased" in v for v in res.hard_violations)


def test_rejects_protected_paths_and_secrets() -> None:
    diff = """diff --git a/formal/OnionCoinInvariants.lean b/formal/OnionCoinInvariants.lean
--- a/formal/OnionCoinInvariants.lean
+++ b/formal/OnionCoinInvariants.lean
@@ -1,0 +2,1 @@
+sorry
diff --git a/src/config.py b/src/config.py
--- a/src/config.py
+++ b/src/config.py
@@ -1,0 +2,1 @@
+KEY = "AIzaSyD123456789012345678901234567890123"
"""
    res = aud.audit_diff(diff)
    assert res.exit_code == 1
    assert any("Protected path" in v for v in res.hard_violations)
    assert any("secret" in v.lower() for v in res.hard_violations)


def test_enforces_onioncoin_agents_md_invariants() -> None:
    diff = """diff --git a/crates/onion-core/src/stream.rs b/crates/onion-core/src/stream.rs
--- a/crates/onion-core/src/stream.rs
+++ b/crates/onion-core/src/stream.rs
@@ -10,0 +11,4 @@
+pub fn bad_fn(x: f64) -> u64 {
+    let _now = SystemTime::now();
+    unsafe { std::mem::transmute(x) }
+}
"""
    res = aud.audit_diff(diff, repo_name="ScorpionCodeBr/OnionCoin")
    assert res.exit_code == 1
    joined = " ".join(res.hard_violations)
    assert "unsafe" in joined
    assert "wall-clock" in joined
    assert "floating point" in joined


def test_onioncoin_allows_unwrap_in_new_inline_unit_test() -> None:
    diff = """diff --git a/crates/onion-core/src/stream.rs b/crates/onion-core/src/stream.rs
--- a/crates/onion-core/src/stream.rs
+++ b/crates/onion-core/src/stream.rs
@@ -120,0 +121,5 @@
+#[test]
+fn test_edge_case() {
+    let val = parse_step(0).unwrap();
+    assert_eq!(val, 0);
+}
"""
    res = aud.audit_diff(diff, repo_name="ScorpionCodeBr/OnionCoin")
    assert res.exit_code == 0
    assert res.hard_violations == []


def test_rejects_dangerous_solidity_and_python_primitives() -> None:
    diff = """diff --git a/src/Vault.sol b/src/Vault.sol
--- a/src/Vault.sol
+++ b/src/Vault.sol
@@ -10,0 +11,1 @@
+require(tx.origin == owner);
diff --git a/app/runner.py b/app/runner.py
--- a/app/runner.py
+++ b/app/runner.py
@@ -5,0 +6,1 @@
+subprocess.run(cmd, shell=True)
"""
    res = aud.audit_diff(diff)
    assert res.exit_code == 1
    assert any("Solidity" in v for v in res.hard_violations)
    assert any("Python" in v for v in res.hard_violations)


def test_holds_for_human_when_size_bounds_exceeded() -> None:
    lines = "\n".join(f"+x_{i} = {i}" for i in range(15))
    diff = f"""diff --git a/src/a.py b/src/a.py
--- a/src/a.py
+++ b/src/a.py
@@ -1,0 +2,15 @@
{lines}
"""
    res = aud.audit_diff(diff, max_added_lines=10)
    assert res.exit_code == 2
    assert res.hard_violations == []
    assert any("Added lines" in h for h in res.hold_reasons)
