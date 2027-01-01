#!/usr/bin/env python3
"""Generate the live Portfolio Health Dashboard table in README.md.

Uses only the Python standard library and the GitHub REST API (public read
access; authenticated via GITHUB_TOKEN or `gh auth token` for 5,000 req/hr).

Coverage criterion (recorded 2026-12-31): the dashboard covers EVERY public
repository of the account, enumerated live from the GitHub API at generation
time — there is no fixed repo list acting as a coverage cap. The tables below
only carry display metadata (stack / schedule): ``REPOS`` lists the fleet
enrolled in the daily ``ai-auto-improve`` loop (repos that carry the caller
workflow), ``EXTRA_METADATA`` lists known public repos outside that loop.
A public repo missing from both tables still appears, with its stack derived
from the languages API and its AI column marked as outside the loop. If the
API listing is unavailable, generation falls back to the ``REPOS`` table so
the dashboard never goes blank.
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
    ("satoshi-dollar", "Python / Rust / Lean 4", "Diário 00:10 UTC"),
    ("satoshi-forex-dex", "Python / Rust / Lean 4", "Diário 01:10 UTC"),
    ("satoshi-mirror", "Python / Rust / Lean 4", "Diário 02:10 UTC"),
    ("BTC-2140", "Rust", "Diário 03:10 UTC"),
    ("OnionCoin", "Rust / Python / Lean 4", "Diário 04:10 UTC"),
    ("bank-proof", "Python / Go / C / JS / Lean 4", "Diário 05:10 UTC"),
    ("bitchem-niv", "Python", "Diário 06:10 UTC"),
    ("btcdown-inverse-token", "Solidity (Foundry) / Python / Lean 4", "Diário 07:10 UTC"),
    ("crono-campo", "Python", "Diário 08:10 UTC"),
    ("cronohash", "Python / Web Crypto", "Diário 09:10 UTC"),
    ("crypto-trading-robot-simulator", "Python", "Diário 10:10 UTC"),
    ("cypheraudio", "Python / NSIS", "Diário 11:10 UTC"),
    ("cypherlibrary", "Python / NSIS", "Diário 12:10 UTC"),
    ("cypherstack", "Python / TS / NSIS", "Diário 13:10 UTC"),
    ("cypherverify", "Python / Rust / C", "Diário 14:10 UTC"),
    ("farol", "Python", "Diário 15:10 UTC"),
    ("forensic-email", "Python / NSIS / SLSA", "Diário 16:10 UTC"),
    ("multilateral-clearing-economy", "Python / JS", "Diário 17:10 UTC"),
    ("pix-mesh", "Python / ESP32-S3", "Diário 18:10 UTC"),
    ("resilientmesh-protocol", "Python / Rust / ESP32-S3", "Diário 19:10 UTC"),
    ("satoshi-bench", "Python", "Diário 20:10 UTC"),
]

# Known public repos that do NOT carry the ai-auto-improve caller workflow
# (stack only; schedule is always "—"). Display metadata only — coverage is
# decided by the live API listing in _list_public_repos, never by this table.
EXTRA_METADATA: dict[str, str] = {
    "ScorpionCodeBr": "Markdown (perfil)",
    "ScorpionCodeBr.github.io": "HTML",
    "ai-auto-improve-hub": "Python / PowerShell / Shell",
    "alerta-claro": "Python / HTML / CSS",
    "beneficio-sem-erro": "Python / HTML / CSS",
    "brl-stablecoin-scorecard": "HTML / Python / CSS",
    "cadunico-no-prazo": "Python / HTML / CSS",
    "comprovantes-verificaveis": "HTML / Python / CSS",
    "confirma-e-repassa": "Python / HTML / CSS",
    "dores-do-brasil": "HTML / Python",
    "fila-da-creche": "HTML / Python / CSS",
    "mei-em-dia": "Python / HTML / CSS",
    "onibus-na-hora": "HTML / Python / CSS",
    "pausa-antes-do-pix": "HTML / Python / JavaScript",
    "preco-liquido-rural": "Python / HTML / JavaScript",
    "propostas-drex-pix": "HTML / Python / CSS",
    "prova-pronta": "Python / HTML / CSS",
    "quantum-monetario": "HTML / CSS / JavaScript",
    "sovereign-fx-clearing": "HTML / CSS / JavaScript",
    "vigia-ai": "HTML / Python / CSS",
}

OUTSIDE_LOOP_CELL = "— (fora do loop)"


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


def _list_public_repos(token: str) -> list[str] | None:
    """All public repo names of the account, via the API (paginated).

    Returns None when the listing is unavailable or unusable, so callers can
    fall back to the curated REPOS table instead of rendering an empty or
    partial dashboard.
    """
    names: list[str] = []
    page = 1
    while True:
        data = _api_get(
            f"/users/{OWNER}/repos?per_page=100&page={page}&type=public", token
        )
        if not isinstance(data, list):
            return None
        if not data:
            # An empty page after full pages is the normal end of the
            # listing (account size an exact multiple of the page size);
            # only an empty FIRST page means the listing is unusable.
            return names or None
        for item in data:
            if isinstance(item, dict) and item.get("name"):
                names.append(str(item["name"]))
        if len(data) < 100:
            break
        page += 1
    return names or None


def _languages_stack(repo: str, token: str) -> str:
    """Top-3 languages of a repo as a stack label, '—' when unknown."""
    data = _api_get(f"/repos/{OWNER}/{repo}/languages", token)
    if isinstance(data, dict) and data:
        top = sorted(data.items(), key=lambda kv: -int(kv[1]))[:3]
        if top:
            return " / ".join(str(name) for name, _ in top)
    return "—"


DEFAULT_BRANCHES = ("main", "master")
EXCLUDED_CI_WORKFLOW_TOKENS = (
    "ai auto-improve",
    "pages",
    "dependabot",
    "dependency graph",
    "scheduled simulator",
    "dead-man",
    "portfolio health dashboard",
)


def _fmt_conclusion(status: str, conclusion: str | None) -> str:
    if status in ("queued", "in_progress", "waiting", "requested", "pending"):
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


def _is_regular_main_ci_run(run: dict[str, object]) -> bool:
    head_branch = str(run.get("head_branch") or "")
    if head_branch and head_branch not in DEFAULT_BRANCHES:
        return False
    if str(run.get("event") or "").lower() == "dynamic":
        return False
    wf_path = str(run.get("path") or "").lower()
    if "dependabot" in wf_path:
        return False
    wf_name = str(run.get("name") or "").lower()
    return not any(tok in wf_name for tok in EXCLUDED_CI_WORKFLOW_TOKENS)


def _inspect_repo(
    repo: str, stack: str, schedule: str, token: str, in_fleet: bool = True
) -> dict[str, object]:
    # 1. Latest 2 AI Auto-Improve workflow runs (for status + consecutive
    # failure alert). Repos outside the loop have no caller workflow, so the
    # endpoint would 404 — mark the cell instead of querying.
    ai_data = None
    if in_fleet:
        ai_data = _api_get(
            f"/repos/{OWNER}/{repo}/actions/workflows/ai-auto-improve.yml/runs?per_page=2",
            token,
        )
    ai_cell = "⏸️ aguardando 1ª execução" if in_fleet else OUTSIDE_LOOP_CELL
    ai_ok = 0
    consecutive_ai_failures = False
    if isinstance(ai_data, dict) and ai_data.get("workflow_runs"):
        runs = ai_data["workflow_runs"]
        run = runs[0]
        label = _fmt_conclusion(run.get("status", ""), run.get("conclusion"))
        dt = _fmt_date(run.get("created_at"))
        url = run.get("html_url", "")
        ai_cell = f"[{label} ({dt})]({url})"
        if run.get("conclusion") == "success":
            ai_ok = 1
        completed = [r for r in runs if r.get("status") == "completed"]
        if len(completed) >= 2 and all(r.get("conclusion") == "failure" for r in completed[:2]):
            consecutive_ai_failures = True

    # 2. Latest regular CI run on main/master (prefer ci.yml on main, else filtered main runs)
    ci_runs: list[dict[str, object]] = []
    ci_wf = _api_get(
        f"/repos/{OWNER}/{repo}/actions/workflows/ci.yml/runs?branch=main&per_page=5",
        token,
    )
    if isinstance(ci_wf, dict) and ci_wf.get("workflow_runs"):
        ci_runs = ci_wf["workflow_runs"]
    else:
        ci_data = _api_get(f"/repos/{OWNER}/{repo}/actions/runs?branch=main&per_page=30", token)
        if isinstance(ci_data, dict) and ci_data.get("workflow_runs"):
            ci_runs = ci_data["workflow_runs"]
        else:
            fallback = _api_get(f"/repos/{OWNER}/{repo}/actions/runs?per_page=30", token)
            if isinstance(fallback, dict) and fallback.get("workflow_runs"):
                ci_runs = fallback["workflow_runs"]

    ci_cell = "—"
    ci_ok = 0
    for run in ci_runs:
        if not _is_regular_main_ci_run(run):
            continue
        label = _fmt_conclusion(str(run.get("status", "")), run.get("conclusion"))  # type: ignore[arg-type]
        url = str(run.get("html_url", ""))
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

    # 4. Recently merged AI auto-improve PRs (observability digest)
    closed_prs = _api_get(
        f"/repos/{OWNER}/{repo}/pulls?state=closed&sort=updated&direction=desc&per_page=10",
        token,
    )
    merged_ai_prs: list[dict[str, str]] = []
    if isinstance(closed_prs, list):
        for pr in closed_prs:
            if not pr.get("merged_at"):
                continue
            labels = {lbl.get("name") for lbl in pr.get("labels", [])}
            if "ai-auto-improve" in labels:
                merged_ai_prs.append({
                    "repo": repo,
                    "number": str(pr.get("number", "")),
                    "title": str(pr.get("title", "")).strip(),
                    "merged_at": _fmt_date(pr.get("merged_at")),
                    "url": str(pr.get("html_url", "")),
                })

    return {
        "repo": repo,
        "in_fleet": in_fleet,
        "stack": stack,
        "schedule": schedule,
        "ci_cell": ci_cell,
        "ai_cell": ai_cell,
        "pr_cell": pr_cell,
        "pr_count": len(ai_prs),
        "merged_count": len(merged_ai_prs),
        "merged_prs": merged_ai_prs,
        "ci_ok": ci_ok,
        "ai_ok": ai_ok,
        "alert": consecutive_ai_failures,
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
    # Coverage: every public repo of the account (live API listing). The
    # REPOS / EXTRA_METADATA tables only supply stack/schedule labels; a
    # repo missing from both is still covered, with its stack derived from
    # the languages API. If the listing is unavailable, fall back to REPOS.
    fleet_meta = {name: (stack, sched) for name, stack, sched in REPOS}
    names = _list_public_repos(token)
    if not names:
        names = [name for name, _, _ in REPOS]
    ordered = [name for name, _, _ in REPOS if name in names]
    ordered += sorted(name for name in names if name not in fleet_meta)

    rows = []
    for name in ordered:
        if name in fleet_meta:
            stack, sched = fleet_meta[name]
            rows.append(_inspect_repo(name, stack, sched, token, in_fleet=True))
        elif name in EXTRA_METADATA:
            rows.append(
                _inspect_repo(name, EXTRA_METADATA[name], "—", token, in_fleet=False)
            )
        else:
            rows.append(
                _inspect_repo(
                    name, _languages_stack(name, token), "—", token, in_fleet=False
                )
            )
    fleet_count = sum(1 for r in rows if r["in_fleet"])
    now = datetime.now(UTC).strftime("%Y-%m-%d %H:%M UTC")
    pause_state = _read_pause_status()
    ci_green = sum(int(r["ci_ok"]) for r in rows)
    total_prs = sum(int(r["pr_count"]) for r in rows)
    total_merged = sum(int(r["merged_count"]) for r in rows)
    alerts = [str(r["repo"]) for r in rows if r["alert"]]

    recent_merged: list[dict[str, str]] = []
    for r in rows:
        merged_list = r["merged_prs"]
        if isinstance(merged_list, list):
            recent_merged.extend(merged_list)
    recent_merged.sort(key=lambda x: x["merged_at"], reverse=True)

    lines = [
        f"- **Estado global (`control.json`):** {pause_state} · **Modo:** Loop Diário Autônomo (Auto-Merge + Auditor Determinístico + Lean 4)",
        f"- **Repositórios monitorados:** {len(rows)} (todos os públicos da conta; {fleet_count} no loop diário `ai-auto-improve`) · **CI verde:** {ci_green}/{len(rows)} · **PRs `ai-auto-improve` abertos:** {total_prs} · **Melhorias IA mergeadas (recentes):** {total_merged}",
        f"- **Última atualização:** `{now}`",
        "",
    ]

    if alerts:
        alert_links = ", ".join(
            f"[`{name}`](https://github.com/{OWNER}/{name}/actions/workflows/ai-auto-improve.yml)"
            for name in alerts
        )
        lines.extend([
            f"> ⚠️ **Alerta de Observabilidade:** {len(alerts)} repositório(s) com 2 falhas consecutivas no `ai-auto-improve`: {alert_links}",
            "",
        ])
    else:
        lines.extend([
            "> ✅ **Alertas ativos:** nenhum repositório com falhas consecutivas no loop autônomo.",
            "",
        ])

    lines.extend([
        "| Repositório | Stack | Agenda (`cron`) | Último CI | Último AI Auto-Improve | PRs IA Abertos | Mergeados |",
        "| --- | --- | --- | --- | --- | :---: | :---: |",
    ])
    for r in rows:
        repo = r["repo"]
        lines.append(
            f"| [`{repo}`](https://github.com/{OWNER}/{repo}) | {r['stack']} | {r['schedule']} | {r['ci_cell']} | {r['ai_cell']} | {r['pr_cell']} | {r['merged_count']} |"
        )

    if recent_merged:
        lines.extend([
            "",
            "### Digest de Melhorias Auto-Mergeadas Recentes",
            "",
        ])
        for item in recent_merged[:15]:
            lines.append(
                f"- `{item['merged_at']}` · [`{item['repo']}#{item['number']}`]({item['url']}) — {item['title']}"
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
