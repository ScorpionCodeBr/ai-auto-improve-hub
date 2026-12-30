#!/usr/bin/env python3
"""Generate the live Portfolio Health Dashboard table in README.md.

Uses only the Python standard library and the GitHub REST API (public read
access; authenticated via GITHUB_TOKEN or `gh auth token` for 5,000 req/hr).
"""

from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import urllib.error
import urllib.request
from datetime import UTC, datetime
from pathlib import Path

OWNER = os.environ.get("GH_OWNER", "ScorpionCodeBr")
ROOT = Path(__file__).resolve().parent.parent
README_PATH = ROOT / "README.md"
CONTROL_PATH = ROOT / "control.json"

START_MARKER = "<!-- PORTFOLIO-DASHBOARD:START -->"
END_MARKER = "<!-- PORTFOLIO-DASHBOARD:END -->"

REPOS: list[tuple[str, str, str]] = [
    ("BTC-2140", "Rust", "Seg/Qui 01:00 UTC"),
    ("OnionCoin", "Rust / Python / Lean 4", "Seg/Qui 03:00 UTC"),
    ("bank-proof", "Python / Go / C / JS / Lean 4", "Seg/Qui 05:00 UTC"),
    ("bitchem-niv", "Python", "Ter/Sex 01:00 UTC"),
    ("btcdown-inverse-token", "Solidity (Foundry) / Python / Lean 4", "Ter/Sex 03:00 UTC"),
    ("crono-campo", "Python", "Ter/Sex 05:00 UTC"),
    ("cronohash", "Python / Web Crypto", "Qua/Sáb 07:00 UTC"),
    ("crypto-trading-robot-simulator", "Python", "Qua/Sáb 09:00 UTC"),
    ("cypheraudio", "Python / NSIS", "Qua/Sáb 11:00 UTC"),
    ("cypherlibrary", "Python / NSIS", "Qui/Dom 07:00 UTC"),
    ("cypherstack", "Python / TS / NSIS", "Qui/Dom 09:00 UTC"),
    ("cypherverify", "Python / Rust / C", "Qui/Dom 11:00 UTC"),
    ("farol", "Python", "Sex/Seg 07:00 UTC"),
    ("forensic-email", "Python / NSIS / SLSA", "Sex/Seg 09:00 UTC"),
    ("multilateral-clearing-economy", "Python / JS", "Sex/Seg 11:00 UTC"),
    ("pix-mesh", "Python / ESP32-S3", "Sáb/Ter 13:00 UTC"),
    ("resilientmesh-protocol", "Python / Rust / ESP32-S3", "Sáb/Ter 15:00 UTC"),
    ("satoshi-bench", "Python", "Sáb/Ter 17:00 UTC"),
    ("satoshi-dollar", "Python / Rust / Lean 4", "Dom/Qua 01:00 UTC"),
    ("satoshi-forex-dex", "Python / Rust / Lean 4", "Dom/Qua 03:00 UTC"),
    ("satoshi-mirror", "Python / Rust / Lean 4", "Dom/Qua 05:00 UTC"),
]


def _resolve_token() -> str:
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN") or ""
    if token.strip():
        return token.strip()
    try:
        out = subprocess.check_output(
            ["gh", "auth", "token"], text=True, stderr=subprocess.DEVNULL, timeout=5
        )
        return out.strip()
    except (OSError, subprocess.SubprocessError):
        return ""


def _api_get(path: str, token: str) -> dict | list | None:
    url = f"https://api.github.com{path}"
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "ai-auto-improve-hub-dashboard",
        "X-GitHub-Api-Version": "2022-11-28",
    }
    if token:
        headers["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request(url, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        if exc.code in (404, 422):
            return None
        print(f"Warning: GET {path} failed with HTTP {exc.code}", file=sys.stderr)
        return None
    except (urllib.error.URLError, TimeoutError, ValueError) as exc:
        print(f"Warning: GET {path} failed: {exc}", file=sys.stderr)
        return None


def _fmt_conclusion(status: str, conclusion: str | None) -> str:
    if status in ("queued", "in_progress", "waiting", "requested"):
        return "⏳ em execução"
    mapping = {
        "success": "✅ verde",
        "failure": "❌ falhou",
        "cancelled": "⚪ cancelado",
        "skipped": "⏭️ pulado",
        "timed_out": "⏱️ timeout",
    }
    return mapping.get(conclusion or "", f"❔ {conclusion or status}")


def _fmt_date(iso_ts: str | None) -> str:
    if not iso_ts:
        return "—"
    return iso_ts[:10]


def _inspect_repo(repo: str, stack: str, schedule: str, token: str) -> dict[str, str | int]:
    # 1. Latest AI Auto-Improve workflow run
    ai_data = _api_get(
        f"/repos/{OWNER}/{repo}/actions/workflows/ai-auto-improve.yml/runs?per_page=1",
        token,
    )
    ai_cell = "⏸️ aguardando 1ª execução"
    ai_ok = 0
    if isinstance(ai_data, dict) and ai_data.get("workflow_runs"):
        run = ai_data["workflow_runs"][0]
        label = _fmt_conclusion(run.get("status", ""), run.get("conclusion"))
        dt = _fmt_date(run.get("created_at"))
        url = run.get("html_url", "")
        ai_cell = f"[{label} ({dt})]({url})"
        if run.get("conclusion") == "success":
            ai_ok = 1

    # 2. Latest regular CI run on main/master (excluding AI Auto-Improve & Pages)
    ci_data = _api_get(f"/repos/{OWNER}/{repo}/actions/runs?per_page=10", token)
    ci_cell = "—"
    ci_ok = 0
    if isinstance(ci_data, dict) and ci_data.get("workflow_runs"):
        for run in ci_data["workflow_runs"]:
            wf_name = (run.get("name") or "").lower()
            if "ai auto-improve" in wf_name or "pages" in wf_name:
                continue
            label = _fmt_conclusion(run.get("status", ""), run.get("conclusion"))
            url = run.get("html_url", "")
            ci_cell = f"[{label}]({url})"
            if run.get("conclusion") == "success":
                ci_ok = 1
            break

    # 3. Open PRs labeled ai-auto-improve
    prs = _api_get(f"/repos/{OWNER}/{repo}/pulls?state=open&per_page=20", token)
    ai_prs = []
    if isinstance(prs, list):
        for pr in prs:
            labels = {lbl.get("name") for lbl in pr.get("labels", [])}
            if "ai-auto-improve" in labels:
                ai_prs.append(pr)

    if ai_prs:
        pr_cell = f"[**{len(ai_prs)} aberto(s)**](https://github.com/{OWNER}/{repo}/pulls?q=is%3Apr+is%3Aopen+label%3Aai-auto-improve)"
    else:
        pr_cell = "0"

    return {
        "repo": repo,
        "stack": stack,
        "schedule": schedule,
        "ci_cell": ci_cell,
        "ai_cell": ai_cell,
        "pr_cell": pr_cell,
        "pr_count": len(ai_prs),
        "ci_ok": ci_ok,
        "ai_ok": ai_ok,
    }


def _read_pause_status() -> str:
    if not CONTROL_PATH.is_file():
        return "ativo"
    try:
        data = json.loads(CONTROL_PATH.read_text(encoding="utf-8"))
        if data.get("paused"):
            reason = data.get("reason") or "pausado manualmente"
            return f"⏸️ PAUSADO ({reason})"
    except (OSError, ValueError) as exc:
        print(f"Warning: could not parse control.json: {exc}", file=sys.stderr)
    return "🟢 ATIVO"


def build_dashboard(token: str) -> str:
    rows = [_inspect_repo(repo, stack, sched, token) for repo, stack, sched in REPOS]
    now = datetime.now(UTC).strftime("%Y-%m-%d %H:%M UTC")
    pause_state = _read_pause_status()
    ci_green = sum(int(r["ci_ok"]) for r in rows)
    total_prs = sum(int(r["pr_count"]) for r in rows)

    lines = [
        f"- **Estado global (`control.json`):** {pause_state}",
        f"- **Repositórios monitorados:** {len(rows)} · **CI verde:** {ci_green}/{len(rows)} · **PRs `ai-auto-improve` abertos:** {total_prs}",
        f"- **Última atualização:** `{now}`",
        "",
        "| Repositório | Stack | Agenda (`cron`) | Último CI | Último AI Auto-Improve | PRs IA Abertos |",
        "| --- | --- | --- | --- | --- | :---: |",
    ]
    for r in rows:
        repo = r["repo"]
        lines.append(
            f"| [`{repo}`](https://github.com/{OWNER}/{repo}) | {r['stack']} | {r['schedule']} | {r['ci_cell']} | {r['ai_cell']} | {r['pr_cell']} |"
        )
    return "\n".join(lines)


def main() -> int:
    token = _resolve_token()
    block = build_dashboard(token)
    readme = README_PATH.read_text(encoding="utf-8")
    pattern = re.compile(
        rf"{re.escape(START_MARKER)}.*?{re.escape(END_MARKER)}", re.DOTALL
    )
    replacement = f"{START_MARKER}\n{block}\n{END_MARKER}"
    if pattern.search(readme):
        updated = pattern.sub(replacement, readme, count=1)
    else:
        updated = readme.rstrip() + f"\n\n## Painel de Saúde do Portfólio\n\n{replacement}\n"
    README_PATH.write_text(updated, encoding="utf-8")
    print(f"Dashboard updated in {README_PATH}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
