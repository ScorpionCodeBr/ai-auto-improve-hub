#!/usr/bin/env python3
"""Low-token atomic code improver using the Gemini REST API (stdlib only).

Designed to operate reliably within Gemini API Free Tier limits (250k TPM)
by sending a compact, curated repository slice (~8k-15k tokens per call) in
a single structured-JSON request instead of multi-turn CLI loops.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

PROTECTED_PREFIXES = (
    ".github/",
    "formal/",
    "lib/",
    "node_modules/",
    "vendor/",
    "target/",
    "dist/",
    "build/",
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
CODE_EXTENSIONS = {
    ".py", ".rs", ".sol", ".js", ".ts", ".mjs", ".go", ".c", ".h", ".sh",
}
MAX_CONTEXT_CHARS = 42_000
MAX_FILE_CHARS = 12_000
MAX_SELECTED_FILES = 8


def is_protected_path(rel_path: str) -> bool:
    norm = rel_path.replace("\\", "/")
    while norm.startswith("./"):
        norm = norm[2:]
    if not norm or norm.startswith("/") or ".." in Path(norm).parts:
        return True
    if norm in PROTECTED_EXACT or norm.endswith(".lean"):
        return True
    return any(norm.startswith(prefix) for prefix in PROTECTED_PREFIXES)


def list_candidate_files(repo_root: Path) -> list[str]:
    out = subprocess.check_output(
        ["git", "ls-files"], cwd=str(repo_root), text=True
    )
    files: list[str] = []
    for line in out.splitlines():
        rel = line.strip()
        if not rel or is_protected_path(rel):
            continue
        p = repo_root / rel
        if not p.is_file():
            continue
        if p.suffix.lower() not in CODE_EXTENSIONS:
            continue
        try:
            size = p.stat().st_size
        except OSError:
            continue
        if 0 < size <= MAX_FILE_CHARS * 2:
            files.append(rel)
    return sorted(files)


def select_context_files(repo_root: Path, files: list[str], seed: str) -> list[tuple[str, str]]:
    """Select a deterministic, rotating mix of source and test files under MAX_CONTEXT_CHARS."""
    if not files:
        return []

    tests = [f for f in files if "test" in f.lower()]
    sources = [f for f in files if "test" not in f.lower()]

    def rotate(items: list[str], salt: str) -> list[str]:
        if not items:
            return []
        idx = int(hashlib.sha256(f"{seed}:{salt}".encode()).hexdigest(), 16) % len(items)
        return items[idx:] + items[:idx]

    ordered_sources = rotate(sources, "src")
    ordered_tests = rotate(tests, "tst")

    # Interleave sources and tests so the model always sees both implementation and tests.
    interleaved: list[str] = []
    for i in range(max(len(ordered_sources), len(ordered_tests))):
        if i < len(ordered_sources):
            interleaved.append(ordered_sources[i])
        if i < len(ordered_tests):
            interleaved.append(ordered_tests[i])

    selected: list[tuple[str, str]] = []
    total_chars = 0
    for rel in interleaved:
        if len(selected) >= MAX_SELECTED_FILES:
            break
        try:
            text = (repo_root / rel).read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            continue
        if len(text) > MAX_FILE_CHARS:
            continue
        if total_chars + len(text) > MAX_CONTEXT_CHARS and selected:
            continue
        selected.append((rel, text))
        total_chars += len(text)
    return selected


def call_gemini_json(
    api_key: str,
    model: str,
    prompt: str,
    timeout_sec: int = 120,
) -> dict:
    url = (
        f"https://generativelanguage.googleapis.com/v1beta/models/"
        f"{model}:generateContent?key={api_key}"
    )
    payload = {
        "contents": [{"role": "user", "parts": [{"text": prompt}]}],
        "generationConfig": {
            "temperature": 0.2,
            "responseMimeType": "application/json",
        },
    }
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=data,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=timeout_sec) as resp:
        body = json.loads(resp.read().decode("utf-8"))

    candidates = body.get("candidates") or []
    if not candidates:
        raise RuntimeError(f"Gemini returned no candidates: {body}")
    parts = candidates[0].get("content", {}).get("parts") or []
    raw_text = "".join(str(p.get("text", "")) for p in parts).strip()
    if raw_text.startswith("```"):
        raw_text = raw_text.split("\n", 1)[-1]
        if raw_text.endswith("```"):
            raw_text = raw_text[:-3].strip()
    parsed = json.loads(raw_text)
    if not isinstance(parsed, dict):
        raise TypeError("Gemini response JSON root must be an object")
    return parsed


def call_with_fallbacks(api_key: str, primary_model: str, prompt: str) -> dict:
    models = [primary_model]
    for fb in ("gemini-3.5-flash-lite", "gemini-3.8-flash", "gemini-4-hydrogen"):
        if fb not in models:
            models.append(fb)

    last_err: Exception | None = None
    for idx, model in enumerate(models):
        max_attempts = 4 if idx == 0 else 2
        for attempt in range(max_attempts):
            try:
                print(
                    f"Calling Gemini REST API with model: {model} (attempt {attempt + 1}/{max_attempts})",
                    file=sys.stderr,
                )
                return call_gemini_json(api_key, model, prompt, timeout_sec=60)
            except urllib.error.HTTPError as exc:
                err_body = exc.read().decode("utf-8", errors="replace")[:400]
                last_err = RuntimeError(f"HTTP {exc.code} on {model}: {err_body}")
                print(str(last_err), file=sys.stderr)
                if exc.code == 429 and attempt < max_attempts - 1 and idx == 0:
                    print("Rate limited (429); sleeping 65s for TPM reset...", file=sys.stderr)
                    time.sleep(65)
                    continue
                if exc.code in (500, 502, 503, 504) and attempt < max_attempts - 1:
                    delay = 10 * (attempt + 1)
                    print(f"Transient HTTP {exc.code}; retrying in {delay}s...", file=sys.stderr)
                    time.sleep(delay)
                    continue
                break
            except (urllib.error.URLError, TimeoutError, ValueError, TypeError, RuntimeError, OSError) as exc:
                last_err = exc
                print(f"Error on {model}: {exc}", file=sys.stderr)
                if attempt < max_attempts - 1 and idx == 0:
                    time.sleep(10)
                    continue
                break
    raise RuntimeError(f"All Gemini models failed: {last_err}")


def apply_edits(repo_root: Path, edits: list[dict]) -> list[str]:
    applied: list[str] = []
    if not isinstance(edits, list):
        raise TypeError("'edits' must be a list")

    root_resolved = repo_root.resolve()
    for edit in edits:
        if not isinstance(edit, dict):
            continue
        rel = str(edit.get("path") or "").strip()
        op = str(edit.get("op") or "replace").strip().lower()
        if is_protected_path(rel):
            raise ValueError(f"Refusing edit to protected path: {rel}")

        target = (repo_root / rel).resolve()
        try:
            target.relative_to(root_resolved)
        except ValueError as exc:
            raise ValueError(f"Path escapes repository root: {rel}") from exc

        if op == "replace":
            if not target.is_file():
                raise ValueError(f"Target file does not exist for replace: {rel}")
            old_text = str(edit.get("old_text") or "")
            new_text = str(edit.get("new_text") or "")
            if not old_text:
                raise ValueError(f"Empty old_text for replace in {rel}")
            content = target.read_text(encoding="utf-8")
            count = content.count(old_text)
            if count != 1:
                raise ValueError(f"old_text matched {count} times (expected 1) in {rel}")
            if old_text == new_text:
                continue
            target.write_text(content.replace(old_text, new_text, 1), encoding="utf-8")
            applied.append(rel)
        elif op == "append":
            if not target.is_file():
                raise ValueError(f"Target file does not exist for append: {rel}")
            new_text = str(edit.get("new_text") or "")
            if not new_text.strip():
                continue
            content = target.read_text(encoding="utf-8")
            sep = "" if content.endswith("\n") else "\n"
            target.write_text(content + sep + new_text, encoding="utf-8")
            applied.append(rel)
        else:
            raise ValueError(f"Unsupported edit op '{op}' for {rel}")
    return applied


def build_prompt(
    instructions: str,
    repo_name: str,
    lint_cmd: str,
    build_cmd: str,
    test_cmd: str,
    lean_file: str,
    selected_files: list[tuple[str, str]],
    recent_commits: str = "",
    retry_error: str = "",
) -> str:
    file_blocks = []
    for rel, text in selected_files:
        file_blocks.append(f"=== FILE: {rel} ===\n{text}\n=== END FILE: {rel} ===")
    files_section = "\n\n".join(file_blocks)

    commits_section = ""
    if recent_commits.strip():
        commits_section = (
            "\n### COMMITS RECENTES (NÃO REPITA MELHORIAS JÁ FEITAS)\n"
            f"{recent_commits.strip()}\n"
        )

    retry_section = ""
    if retry_error.strip():
        retry_section = (
            "\n\n### ERRO NA VERIFICAÇÃO ANTERIOR (CORRIJA AGORA)\n"
            "A tentativa anterior falhou na verificação automática. "
            "Produza novos `edits` corrigindo o problema (ou retorne `\"changed\": false` se não houver melhoria segura).\n"
            f"```\n{retry_error[-3000:]}\n```\n"
        )

    return f"""{instructions}

### CONTEXTO DA EXECUÇÃO
- Repositório: {repo_name}
- Lint: {lint_cmd or "(nenhum)"}
- Build: {build_cmd or "(nenhum)"}
- Testes: {test_cmd}
- Prova Lean 4 protegida: {lean_file or "(nenhuma)"}
{commits_section}
### ARQUIVOS DISPONÍVEIS PARA INSPEÇÃO E EDIÇÃO
Edite APENAS arquivos listados abaixo. NUNCA toque em `.github/`, `formal/`, `AGENTS.md` ou `SECURITY.md`.
Priorize: (1) corrigir 1 bug real / edge case, (2) adicionar 1 teste unitário de regressão/borda ainda ausente, (3) melhorar clareza/validação com risco `"baixo"`.

{files_section}
{retry_section}

### FORMATO ESTRITO DE SAÍDA (JSON PURO)
Retorne EXATAMENTE um objeto JSON válido com esta estrutura:
{{
  "changed": true,
  "slug": "tema-curto-kebab-case",
  "title": "test(modulo): resumo conciso da melhoria",
  "what_changed": "Descrição objetiva da alteração feita.",
  "technical_gain": "Ganho concreto em robustez, cobertura ou correção de bug.",
  "risk_level": "baixo",
  "edits": [
    {{
      "path": "caminho/relativo/do/arquivo.py",
      "op": "replace",
      "old_text": "trecho EXATO e ÚNICO existente no arquivo",
      "new_text": "trecho substituto completo"
    }}
  ]
}}

Regras dos edits:
- `op` pode ser `"replace"` (`old_text` deve aparecer EXATAMENTE UMA VEZ no arquivo) ou `"append"` (`new_text` anexado ao final do arquivo).
- Mantenha no máximo 1 a 2 arquivos alterados e diff enxuto.
- Se não houver melhoria genuína nos arquivos acima, retorne `{{"changed": false, "edits": []}}`.
"""


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--instructions-file", required=True)
    parser.add_argument("--meta-file", required=True)
    parser.add_argument("--model", default="gemini-3.5-flash-lite")
    parser.add_argument("--repo-name", default=os.environ.get("GITHUB_REPOSITORY", "repo"))
    parser.add_argument("--lint-cmd", default="")
    parser.add_argument("--build-cmd", default="")
    parser.add_argument("--test-cmd", default="")
    parser.add_argument("--lean-file", default="")
    parser.add_argument("--retry-error-file", default="")
    args = parser.parse_args()

    api_key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not api_key:
        print("GEMINI_API_KEY is not set.", file=sys.stderr)
        return 1

    repo_root = Path.cwd()
    instructions = Path(args.instructions_file).read_text(encoding="utf-8")[:16_000]
    head_sha = subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip()
    recent_commits = subprocess.check_output(
        ["git", "log", "-n", "8", "--oneline"], text=True
    ).strip()
    run_num = os.environ.get("GITHUB_RUN_NUMBER", "0")
    seed = f"{args.repo_name}:{head_sha}:{run_num}:{time.strftime('%Y-%m-%d', time.gmtime())}"

    candidates = list_candidate_files(repo_root)
    selected = select_context_files(repo_root, candidates, seed)
    if not selected:
        print("No eligible source/test files found.", file=sys.stderr)
        return 0

    retry_error = ""
    if args.retry_error_file and Path(args.retry_error_file).is_file():
        retry_error = Path(args.retry_error_file).read_text(encoding="utf-8", errors="replace")

    prompt = build_prompt(
        instructions=instructions,
        repo_name=args.repo_name,
        lint_cmd=args.lint_cmd,
        build_cmd=args.build_cmd,
        test_cmd=args.test_cmd,
        lean_file=args.lean_file,
        selected_files=selected,
        recent_commits=recent_commits,
        retry_error=retry_error,
    )
    print(
        f"Prepared compact prompt: {len(selected)} files, {len(prompt)} chars (~{len(prompt)//4} tokens).",
        file=sys.stderr,
    )

    response = call_with_fallbacks(api_key, args.model, prompt)
    if not response.get("changed"):
        print("Model reported no concrete improvement needed.", file=sys.stderr)
        return 0

    edits = response.get("edits") or []
    applied = apply_edits(repo_root, edits)
    if not applied:
        print("No edits were applied.", file=sys.stderr)
        return 0

    meta = {
        "changed": True,
        "slug": response.get("slug") or "atomic-improvement",
        "title": response.get("title") or "chore(ai): atomic improvement",
        "what_changed": response.get("what_changed") or "",
        "technical_gain": response.get("technical_gain") or "",
        "risk_level": response.get("risk_level") or "baixo",
    }
    Path(args.meta_file).write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Applied edits to: {', '.join(applied)}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
