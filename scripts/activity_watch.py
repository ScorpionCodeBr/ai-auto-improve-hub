#!/usr/bin/env python3
"""Deterministic GitHub activity watch for the ScorpionCodeBr portfolio.

Runs inside GitHub Actions (ai-auto-improve-hub). Polls open issues and
pull requests across all public portfolio repos, keeps a seen-state in
activity/seen.json (committed back by the workflow), writes the current
open-items snapshot to activity/latest.json, and, when a NEW item from
someone other than the owner appears, writes activity/alert.md for the
workflow to open as a notification issue in this hub repo.

No AI, no secrets beyond the workflow's own GITHUB_TOKEN, no personal
data: only public GitHub metadata (repo, number, title, author, dates,
URL). Fail-closed: any API error aborts with a nonzero exit so the run
turns red instead of silently recording a partial watch.

Coverage: the watched repos are enumerated live from the GitHub API
(every public repo of the account), like the portfolio dashboard, so
new public repos are watched automatically. ``REPOS`` below is only the
fallback used when that listing is unavailable, and the ordering seed
for the live list — it is not a coverage cap.
"""
import json
import sys
import urllib.error
import urllib.request
from pathlib import Path

OWNER = "ScorpionCodeBr"
REPOS = [
    "BTC-2140", "ai-auto-improve-hub", "bank-proof", "bitchem-niv",
    # "btc-arb" is intentionally absent: it is a PRIVATE repo, so
    # neither public reads nor the hub-scoped workflow token can see
    # it (both answer 404). It stays with the owner's authenticated
    # monitoring instead of this deterministic public watch.
    "btcdown-inverse-token", "crono-campo", "cronohash",
    "cypheraudio", "cypherlibrary", "cypherstack", "cypherverify",
    "crypto-trading-robot-simulator", "farol", "forensic-email",
    "multilateral-clearing-economy", "OnionCoin", "pix-mesh",
    "propostas-drex-pix", "quantum-monetario", "resilientmesh-protocol",
    "satoshi-bench", "satoshi-dollar", "satoshi-forex-dex",
    "satoshi-mirror", "ScorpionCodeBr", "ScorpionCodeBr.github.io",
    "sovereign-fx-clearing",
]
ACTIVITY = Path("activity")
SEEN_PATH = ACTIVITY / "seen.json"
LATEST_PATH = ACTIVITY / "latest.json"
ALERT_PATH = ACTIVITY / "alert.md"


def api(path):
    req = urllib.request.Request(
        f"https://api.github.com{path}",
        headers={
            # No Authorization header on purpose: the workflow
            # GITHUB_TOKEN is scoped to the hub repo only and GitHub
            # answers 404 for every other repo when it is presented.
            # All portfolio repos are public, so plain public reads
            # work; a rate-limit 403 fails the run closed (red run,
            # retried next hour) instead of recording a partial watch.
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28",
            "User-Agent": "activity-watch",
        },
    )
    with urllib.request.urlopen(req, timeout=60) as resp:
        return json.load(resp)


def list_public_repos():
    """All public repo names of the account, via the API (paginated).

    Returns None when the listing is unavailable or unusable, so the
    caller can fall back to the curated REPOS list instead of watching
    an empty or partial portfolio.
    """
    names = []
    page = 1
    while True:
        try:
            data = api(f"/users/{OWNER}/repos?per_page=100&page={page}&type=public")
        except (urllib.error.URLError, TimeoutError, ValueError, OSError) as exc:
            # Listing unavailable -> fallback, not a partial watch.
            print(f"Warning: repo listing failed ({exc}); using fallback list",
                  file=sys.stderr)
            return None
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


def resolve_repos():
    """Repos to watch: live public listing, REPOS-ordered, extras sorted.

    Falls back to the curated REPOS list when the live listing is
    unavailable. Private repos never appear in a public listing, so
    they stay out of this public watch by construction.
    """
    names = list_public_repos()
    if not names:
        return list(REPOS)
    known = set(REPOS)
    ordered = [name for name in REPOS if name in set(names)]
    ordered += sorted({name for name in names if name not in known})
    return ordered


def main():
    ACTIVITY.mkdir(exist_ok=True)
    seeding = not SEEN_PATH.exists()
    seen = set()
    if not seeding:
        seen = set(json.loads(SEEN_PATH.read_text(encoding="utf-8"))["keys"])

    current = {}
    for repo in resolve_repos():
        try:
            items = api(f"/repos/{OWNER}/{repo}/issues?state=open&per_page=100")
        except urllib.error.HTTPError as e:
            # GitHub answers 404 on the issues endpoint when a repo has
            # Issues disabled (e.g. btc-arb). Confirm via repo metadata
            # and skip only that confirmed case; any other 404 aborts.
            if e.code != 404:
                raise
            meta = api(f"/repos/{OWNER}/{repo}")
            if meta.get("has_issues") is not False:
                raise
            print(f"SKIP {repo}: Issues disabled")
            continue
        for it in items:
            kind = "pull_request" if "pull_request" in it else "issue"
            key = f"{repo}#{it['number']}:{kind}"
            current[key] = {
                "repo": repo,
                "number": it["number"],
                "kind": kind,
                "title": it["title"],
                "author": it["user"]["login"],
                "created_at": it["created_at"],
                "updated_at": it["updated_at"],
                "url": it["html_url"],
            }

    new_third_party = [
        v for k, v in sorted(current.items())
        if k not in seen and v["author"] != OWNER
    ]

    SEEN_PATH.write_text(
        json.dumps({"keys": sorted(current.keys())}, indent=1) + "\n",
        encoding="utf-8",
    )
    LATEST_PATH.write_text(
        json.dumps(
            {"items": [current[k] for k in sorted(current)]}, indent=1
        ) + "\n",
        encoding="utf-8",
    )

    if new_third_party and not seeding:
        lines = [
            "New third-party GitHub activity needing the owner's attention:",
            "",
        ]
        for v in new_third_party:
            lines.append(
                f"- [{v['repo']}#{v['number']}]({v['url']}) "
                f"({v['kind']}) by @{v['author']}: {v['title']}"
            )
        lines += ["", ("Detected deterministically by the activity-watch "
                        "workflow in ai-auto-improve-hub (no AI involved).")]
        ALERT_PATH.write_text("\n".join(lines) + "\n", encoding="utf-8")
        print(f"ALERT: {len(new_third_party)} new third-party item(s)")
    else:
        if ALERT_PATH.exists():
            ALERT_PATH.unlink()
        print(f"OK: {len(current)} open item(s), no new third-party items"
              f"{' (seed run)' if seeding else ''}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
