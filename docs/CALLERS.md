# Caller inventory — ai-auto-improve fleet

Audited live from the GitHub API on **2026-12-31** (contents of
`.github/workflows/ai-auto-improve.yml` in every public repo of the account).
This document **records** the fleet as found. It changes nothing: any
harmonization of pins or `auto_merge` is the author's decision, proposed in
the main chat — never applied by the hub maintenance loop, which also never
edits caller workflows in other repositories, never changes `paused` in
`control.json`, and never toggles `auto_merge` anywhere.

## Coverage criterion (dashboard)

Since 2026-12-31 the portfolio dashboard (`scripts/update_dashboard.py`)
covers **every public repository of the account**, enumerated live from the
GitHub API at generation time (41 public repos on this date). The tables in
the script are display metadata only. Before this change, the dashboard
listed exactly the 21 fleet repos below, so public repos outside the fleet
were invisible in the panel — that gap is what item 5 of the hub's v1.0
ruler referred to.

## Fleet — repos carrying the caller workflow (21)

| Repo | Caller ref (pin) | Schedule (cron, UTC) | auto_merge |
| --- | --- | --- | :---: |
| satoshi-dollar | `main` | `10 0 * * *` | true |
| satoshi-forex-dex | `main` | `10 1 * * *` | true |
| satoshi-mirror | `main` | `10 2 * * *` | true |
| BTC-2140 | `main` | `10 3 * * *` | true |
| OnionCoin | `main` | `10 4 * * *` | true |
| bank-proof | `main` | `10 5 * * *` | true |
| bitchem-niv | `main` | `10 6 * * *` | true |
| btcdown-inverse-token | `main` | `10 7 * * *` | true |
| crono-campo | `main` | `10 8 * * *` | true |
| cronohash | `main` | `10 9 * * *` | true |
| crypto-trading-robot-simulator | `a2c15d4ca43ab103e44a7cb4159f81635980263f` (commit SHA) | `10 10 * * *` | **false** |
| cypheraudio | `main` | `10 11 * * *` | true |
| cypherlibrary | `main` | `10 12 * * *` | true |
| cypherstack | `main` | `10 13 * * *` | true |
| cypherverify | `main` | `10 14 * * *` | true |
| farol | `main` | `10 15 * * *` | true |
| forensic-email | `main` | `10 16 * * *` | true |
| multilateral-clearing-economy | `main` | `10 17 * * *` | true |
| pix-mesh | `main` | `10 18 * * *` | true |
| resilientmesh-protocol | `main` | `10 19 * * *` | true |
| satoshi-bench | `main` | `10 20 * * *` | true |

No caller file sets a per-repo `paused` input; per-repo pause lives outside
the caller file (repository variable / `control.json` design).

## Public repos without the caller workflow (20)

`ScorpionCodeBr` (profile), `ScorpionCodeBr.github.io` (portal),
`ai-auto-improve-hub` (the provider itself), `propostas-drex-pix`,
`quantum-monetario`, `sovereign-fx-clearing`, `vigia-ai`, `alerta-claro`,
`beneficio-sem-erro`, `brl-stablecoin-scorecard`, `cadunico-no-prazo`,
`comprovantes-verificaveis`, `confirma-e-repassa`, `dores-do-brasil`,
`fila-da-creche`, `mei-em-dia`, `onibus-na-hora`, `pausa-antes-do-pix`,
`preco-liquido-rural`, `prova-pronta`.

(The one private repo of the account is out of scope for this public
inventory and for the deterministic public watch.)

## Divergences registered (recorded, not harmonized)

1. **Pin policy is split.** 20 of 21 callers track the moving `main` ref of
   this hub; only `crypto-trading-robot-simulator` pins an immutable commit
   SHA (at adoption time, 2026-12-31, it was recorded as tag `v1.0.4`; the
   current state is the full SHA above). A hub change therefore reaches 20
   repos on their next daily run, and the simulator only on a deliberate
   pin bump.
2. **`auto_merge` follows the same split.** The simulator is the only caller
   with `auto_merge: false` (every AI diff waits for human review); all 20
   other callers run with `auto_merge: true` (small diffs with green gates
   merge autonomously).
3. **activity-watch list lags the portfolio — RESOLVED 2027-01-01.** The
   fixed watch list in `scripts/activity_watch.py` named 27 repos and
   missed the 14 public repos created on 2026-12-31 (`vigia-ai` and the
   13 others listed above from `alerta-claro` to `prova-pronta`). The
   script now enumerates every public repo of the account live from the
   GitHub API, like the dashboard; its `REPOS` list remains only as the
   fallback used when that listing is unavailable and as the ordering
   seed, never as a coverage cap. Covered by
   `tests/test_activity_watch.py`.
4. **Issue #3's initial inventory contains an error.** It lists
   `multilateral-clearing-economy` among the repos outside the panel; in
   fact that repo is in the fleet (caller `@main`, cron `10 17 * * *`) and
   in the dashboard. The same list includes the account's private repo,
   which is outside the public scope of both the dashboard and the watch.
   Issue #3 remains open as the standing portfolio-audit program; its
   item 2 (document the panel scope explicitly) is answered by this file
   and by the coverage criterion above.
