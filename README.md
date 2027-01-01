# `ai-auto-improve-hub`

Repositório central da arquitetura padronizada de autoaperfeiçoamento contínuo via GitHub Actions para todos os repositórios elegíveis de **ScorpionCodeBr**.

## Componentes

- **[`.github/workflows/reusable-ai-improve.yml`](.github/workflows/reusable-ai-improve.yml):** workflow reutilizável (`on: workflow_call`) usando **Gemini CLI**, com:
  - travas obrigatórias (`concurrency` por repositório, `timeout-minutes: 20`, permissões mínimas `contents: write` e `pull-requests: write`);
  - linha de base obrigatória (aborta se a branch principal já estiver falhando);
  - no máximo 2 tentativas de autocorreção em lint/build/testes (nunca abre PR quebrado);
  - proteção contra autoedição de `.github/workflows/`;
  - limite de até 3 PRs `ai-auto-improve` abertos simultaneamente por repositório;
  - abertura de PR para revisão humana (com suporte opcional a `auto_merge: true`).
- **[`.github/ai-improver-instructions.md`](.github/ai-improver-instructions.md):** constituição global do agente (prioridades estritas e proibições absolutas), mesclada automaticamente com regras locais (`AGENTS.md`, `CONTRIBUTING.md`, `SECURITY.md`).
- **[`control.json`](control.json):** chave de pausa global.
- **[`scripts/distribute-secrets.sh`](scripts/distribute-secrets.sh)** e **[`scripts/distribute-secrets.ps1`](scripts/distribute-secrets.ps1):** scripts seguros para distribuir `GEMINI_API_KEY` via `gh secret set`.
- **[`scripts/update_dashboard.py`](scripts/update_dashboard.py)** e **[`.github/workflows/portfolio-dashboard.yml`](.github/workflows/portfolio-dashboard.yml):** painel diário consolidado de saúde de todos os repositórios públicos da conta (enumerados ao vivo via API; 21 deles no loop diário `ai-auto-improve`).

## Como pausar toda a automação de uma vez (Kill Switch Global)

Edite [`control.json`](control.json) na branch `main` alterando `"paused": true` e faça push. Todos os repositórios consultam esse arquivo antes de iniciar qualquer trabalho.

Para pausar apenas **um** repositório específico, crie a *Repository Variable* `AI_AUTO_IMPROVE_PAUSED=true` nas configurações de Actions daquele repositório.

## Como distribuir sua API Key com segurança

**Linux / macOS (Bash):**
```bash
export GEMINI_API_KEY="sua-chave-gemini"
chmod +x scripts/distribute-secrets.sh
./scripts/distribute-secrets.sh
```

**Windows (PowerShell):**
```powershell
$env:GEMINI_API_KEY = "sua-chave-gemini"
.\scripts\distribute-secrets.ps1
```

## Painel de Saúde do Portfólio

<!-- PORTFOLIO-DASHBOARD:START -->
- **Estado global (`control.json`):** 🟢 ATIVO · **Modo:** Loop Diário Autônomo (Auto-Merge + Auditor Determinístico + Lean 4)
- **Repositórios monitorados:** 41 (todos os públicos da conta; 21 no loop diário `ai-auto-improve`) · **CI verde:** 37/41 · **PRs `ai-auto-improve` abertos:** 0 · **Melhorias IA mergeadas (recentes):** 8
- **Última atualização:** `2026-12-31 23:01 UTC`

> ✅ **Alertas ativos:** nenhum repositório com falhas consecutivas no loop autônomo.

| Repositório | Stack | Agenda (`cron`) | Último CI | Último AI Auto-Improve | PRs IA Abertos | Mergeados |
| --- | --- | --- | --- | --- | :---: | :---: |
| [`satoshi-dollar`](https://github.com/ScorpionCodeBr/satoshi-dollar) | Python / Rust / Lean 4 | Diário 00:10 UTC | [✅ verde](https://github.com/ScorpionCodeBr/satoshi-dollar/actions/runs/53014462403) | [✅ verde (2026-12-31)](https://github.com/ScorpionCodeBr/satoshi-dollar/actions/runs/52913306425) | 0 | 0 |
| [`satoshi-forex-dex`](https://github.com/ScorpionCodeBr/satoshi-forex-dex) | Python / Rust / Lean 4 | Diário 01:10 UTC | [✅ verde](https://github.com/ScorpionCodeBr/satoshi-forex-dex/actions/runs/52831548326) | [✅ verde (2026-12-31)](https://github.com/ScorpionCodeBr/satoshi-forex-dex/actions/runs/52927165827) | 0 | 0 |
| [`satoshi-mirror`](https://github.com/ScorpionCodeBr/satoshi-mirror) | Python / Rust / Lean 4 | Diário 02:10 UTC | [✅ verde](https://github.com/ScorpionCodeBr/satoshi-mirror/actions/runs/53013845681) | [✅ verde (2026-12-31)](https://github.com/ScorpionCodeBr/satoshi-mirror/actions/runs/52938416319) | 0 | 0 |
| [`BTC-2140`](https://github.com/ScorpionCodeBr/BTC-2140) | Rust | Diário 03:10 UTC | [✅ verde](https://github.com/ScorpionCodeBr/BTC-2140/actions/runs/52831289131) | [✅ verde (2026-12-31)](https://github.com/ScorpionCodeBr/BTC-2140/actions/runs/52948928971) | 0 | 1 |
| [`OnionCoin`](https://github.com/ScorpionCodeBr/OnionCoin) | Rust / Python / Lean 4 | Diário 04:10 UTC | [✅ verde](https://github.com/ScorpionCodeBr/OnionCoin/actions/runs/53051922008) | [✅ verde (2026-12-31)](https://github.com/ScorpionCodeBr/OnionCoin/actions/runs/52961935229) | 0 | 0 |
| [`bank-proof`](https://github.com/ScorpionCodeBr/bank-proof) | Python / Go / C / JS / Lean 4 | Diário 05:10 UTC | [✅ verde](https://github.com/ScorpionCodeBr/bank-proof/actions/runs/53038717830) | [✅ verde (2026-12-31)](https://github.com/ScorpionCodeBr/bank-proof/actions/runs/52968959855) | 0 | 0 |
| [`bitchem-niv`](https://github.com/ScorpionCodeBr/bitchem-niv) | Python | Diário 06:10 UTC | [✅ verde](https://github.com/ScorpionCodeBr/bitchem-niv/actions/runs/52831332951) | [✅ verde (2026-12-31)](https://github.com/ScorpionCodeBr/bitchem-niv/actions/runs/52980749482) | 0 | 0 |
| [`btcdown-inverse-token`](https://github.com/ScorpionCodeBr/btcdown-inverse-token) | Solidity (Foundry) / Python / Lean 4 | Diário 07:10 UTC | [✅ verde](https://github.com/ScorpionCodeBr/btcdown-inverse-token/actions/runs/53034587182) | [✅ verde (2026-12-31)](https://github.com/ScorpionCodeBr/btcdown-inverse-token/actions/runs/52988479984) | 0 | 0 |
| [`crono-campo`](https://github.com/ScorpionCodeBr/crono-campo) | Python | Diário 08:10 UTC | [✅ verde](https://github.com/ScorpionCodeBr/crono-campo/actions/runs/53051358887) | [✅ verde (2026-12-31)](https://github.com/ScorpionCodeBr/crono-campo/actions/runs/52998855531) | 0 | 2 |
| [`cronohash`](https://github.com/ScorpionCodeBr/cronohash) | Python / Web Crypto | Diário 09:10 UTC | [✅ verde](https://github.com/ScorpionCodeBr/cronohash/actions/runs/52831371145) | [✅ verde (2026-12-31)](https://github.com/ScorpionCodeBr/cronohash/actions/runs/53005241952) | 0 | 0 |
| [`crypto-trading-robot-simulator`](https://github.com/ScorpionCodeBr/crypto-trading-robot-simulator) | Python | Diário 10:10 UTC | [✅ verde](https://github.com/ScorpionCodeBr/crypto-trading-robot-simulator/actions/runs/52924971108) | [❌ falhou (2026-12-31)](https://github.com/ScorpionCodeBr/crypto-trading-robot-simulator/actions/runs/53011736137) | 0 | 0 |
| [`cypheraudio`](https://github.com/ScorpionCodeBr/cypheraudio) | Python / NSIS | Diário 11:10 UTC | [✅ verde](https://github.com/ScorpionCodeBr/cypheraudio/actions/runs/52831384741) | [❌ falhou (2026-12-31)](https://github.com/ScorpionCodeBr/cypheraudio/actions/runs/53018615491) | 0 | 0 |
| [`cypherlibrary`](https://github.com/ScorpionCodeBr/cypherlibrary) | Python / NSIS | Diário 12:10 UTC | [⏳ em execução](https://github.com/ScorpionCodeBr/cypherlibrary/actions/runs/53051120681) | [✅ verde (2026-12-31)](https://github.com/ScorpionCodeBr/cypherlibrary/actions/runs/53027754967) | 0 | 0 |
| [`cypherstack`](https://github.com/ScorpionCodeBr/cypherstack) | Python / TS / NSIS | Diário 13:10 UTC | [❌ falhou](https://github.com/ScorpionCodeBr/cypherstack/actions/runs/52977560401) | [❌ falhou (2026-12-31)](https://github.com/ScorpionCodeBr/cypherstack/actions/runs/53033603586) | 0 | 0 |
| [`cypherverify`](https://github.com/ScorpionCodeBr/cypherverify) | Python / Rust / C | Diário 14:10 UTC | [✅ verde](https://github.com/ScorpionCodeBr/cypherverify/actions/runs/53051144980) | [✅ verde (2026-12-31)](https://github.com/ScorpionCodeBr/cypherverify/actions/runs/53036598835) | 0 | 1 |
| [`farol`](https://github.com/ScorpionCodeBr/farol) | Python | Diário 15:10 UTC | [✅ verde](https://github.com/ScorpionCodeBr/farol/actions/runs/52831443446) | [✅ verde (2026-12-31)](https://github.com/ScorpionCodeBr/farol/actions/runs/53040183512) | 0 | 0 |
| [`forensic-email`](https://github.com/ScorpionCodeBr/forensic-email) | Python / NSIS / SLSA | Diário 16:10 UTC | [✅ verde](https://github.com/ScorpionCodeBr/forensic-email/actions/runs/53005622013) | [✅ verde (2026-12-31)](https://github.com/ScorpionCodeBr/forensic-email/actions/runs/53043902404) | 0 | 1 |
| [`multilateral-clearing-economy`](https://github.com/ScorpionCodeBr/multilateral-clearing-economy) | Python / JS | Diário 17:10 UTC | [✅ verde](https://github.com/ScorpionCodeBr/multilateral-clearing-economy/actions/runs/52831469970) | [✅ verde (2026-12-31)](https://github.com/ScorpionCodeBr/multilateral-clearing-economy/actions/runs/53049611910) | 0 | 2 |
| [`pix-mesh`](https://github.com/ScorpionCodeBr/pix-mesh) | Python / ESP32-S3 | Diário 18:10 UTC | [✅ verde](https://github.com/ScorpionCodeBr/pix-mesh/actions/runs/52831493964) | ⏸️ aguardando 1ª execução | 0 | 0 |
| [`resilientmesh-protocol`](https://github.com/ScorpionCodeBr/resilientmesh-protocol) | Python / Rust / ESP32-S3 | Diário 19:10 UTC | [✅ verde](https://github.com/ScorpionCodeBr/resilientmesh-protocol/actions/runs/52831509693) | ⏸️ aguardando 1ª execução | 0 | 0 |
| [`satoshi-bench`](https://github.com/ScorpionCodeBr/satoshi-bench) | Python | Diário 20:10 UTC | [✅ verde](https://github.com/ScorpionCodeBr/satoshi-bench/actions/runs/53051986953) | [✅ verde (2026-12-31)](https://github.com/ScorpionCodeBr/satoshi-bench/actions/runs/52874925924) | 0 | 1 |
| [`ScorpionCodeBr`](https://github.com/ScorpionCodeBr/ScorpionCodeBr) | Markdown (perfil) | — | — | — (fora do loop) | 0 | 0 |
| [`ScorpionCodeBr.github.io`](https://github.com/ScorpionCodeBr/ScorpionCodeBr.github.io) | HTML | — | [✅ verde](https://github.com/ScorpionCodeBr/ScorpionCodeBr.github.io/actions/runs/53050987773) | — (fora do loop) | 0 | 0 |
| [`ai-auto-improve-hub`](https://github.com/ScorpionCodeBr/ai-auto-improve-hub) | Python / PowerShell / Shell | — | [❌ falhou](https://github.com/ScorpionCodeBr/ai-auto-improve-hub/actions/runs/52966149666) | — (fora do loop) | 0 | 0 |
| [`alerta-claro`](https://github.com/ScorpionCodeBr/alerta-claro) | Python / HTML / CSS | — | [✅ verde](https://github.com/ScorpionCodeBr/alerta-claro/actions/runs/53014296574) | — (fora do loop) | 0 | 0 |
| [`beneficio-sem-erro`](https://github.com/ScorpionCodeBr/beneficio-sem-erro) | Python / HTML / CSS | — | [✅ verde](https://github.com/ScorpionCodeBr/beneficio-sem-erro/actions/runs/53014367006) | — (fora do loop) | 0 | 0 |
| [`brl-stablecoin-scorecard`](https://github.com/ScorpionCodeBr/brl-stablecoin-scorecard) | HTML / Python / CSS | — | [✅ verde](https://github.com/ScorpionCodeBr/brl-stablecoin-scorecard/actions/runs/52988146925) | — (fora do loop) | 0 | 0 |
| [`cadunico-no-prazo`](https://github.com/ScorpionCodeBr/cadunico-no-prazo) | Python / HTML / CSS | — | [✅ verde](https://github.com/ScorpionCodeBr/cadunico-no-prazo/actions/runs/53014363531) | — (fora do loop) | 0 | 0 |
| [`comprovantes-verificaveis`](https://github.com/ScorpionCodeBr/comprovantes-verificaveis) | HTML / Python / CSS | — | [✅ verde](https://github.com/ScorpionCodeBr/comprovantes-verificaveis/actions/runs/53015557633) | — (fora do loop) | 0 | 0 |
| [`confirma-e-repassa`](https://github.com/ScorpionCodeBr/confirma-e-repassa) | Python / HTML / CSS | — | [✅ verde](https://github.com/ScorpionCodeBr/confirma-e-repassa/actions/runs/53014540335) | — (fora do loop) | 0 | 0 |
| [`dores-do-brasil`](https://github.com/ScorpionCodeBr/dores-do-brasil) | HTML / Python | — | [✅ verde](https://github.com/ScorpionCodeBr/dores-do-brasil/actions/runs/53001552088) | — (fora do loop) | 0 | 0 |
| [`fila-da-creche`](https://github.com/ScorpionCodeBr/fila-da-creche) | HTML / Python / CSS | — | [✅ verde](https://github.com/ScorpionCodeBr/fila-da-creche/actions/runs/53014483863) | — (fora do loop) | 0 | 0 |
| [`mei-em-dia`](https://github.com/ScorpionCodeBr/mei-em-dia) | Python / HTML / CSS | — | [✅ verde](https://github.com/ScorpionCodeBr/mei-em-dia/actions/runs/53014557738) | — (fora do loop) | 0 | 0 |
| [`onibus-na-hora`](https://github.com/ScorpionCodeBr/onibus-na-hora) | HTML / Python / CSS | — | [✅ verde](https://github.com/ScorpionCodeBr/onibus-na-hora/actions/runs/53015013834) | — (fora do loop) | 0 | 0 |
| [`pausa-antes-do-pix`](https://github.com/ScorpionCodeBr/pausa-antes-do-pix) | HTML / Python / JavaScript | — | [✅ verde](https://github.com/ScorpionCodeBr/pausa-antes-do-pix/actions/runs/53014484437) | — (fora do loop) | 0 | 0 |
| [`preco-liquido-rural`](https://github.com/ScorpionCodeBr/preco-liquido-rural) | Python / HTML / JavaScript | — | [✅ verde](https://github.com/ScorpionCodeBr/preco-liquido-rural/actions/runs/53014244573) | — (fora do loop) | 0 | 0 |
| [`propostas-drex-pix`](https://github.com/ScorpionCodeBr/propostas-drex-pix) | HTML / Python / CSS | — | [✅ verde](https://github.com/ScorpionCodeBr/propostas-drex-pix/actions/runs/52989111271) | — (fora do loop) | 0 | 0 |
| [`prova-pronta`](https://github.com/ScorpionCodeBr/prova-pronta) | Python / HTML / CSS | — | [✅ verde](https://github.com/ScorpionCodeBr/prova-pronta/actions/runs/53014780973) | — (fora do loop) | 0 | 0 |
| [`quantum-monetario`](https://github.com/ScorpionCodeBr/quantum-monetario) | HTML / CSS / JavaScript | — | [✅ verde](https://github.com/ScorpionCodeBr/quantum-monetario/actions/runs/53051708712) | — (fora do loop) | 0 | 0 |
| [`sovereign-fx-clearing`](https://github.com/ScorpionCodeBr/sovereign-fx-clearing) | HTML / CSS / JavaScript | — | [✅ verde](https://github.com/ScorpionCodeBr/sovereign-fx-clearing/actions/runs/53050897334) | — (fora do loop) | 0 | 0 |
| [`vigia-ai`](https://github.com/ScorpionCodeBr/vigia-ai) | HTML / Python / CSS | — | [✅ verde](https://github.com/ScorpionCodeBr/vigia-ai/actions/runs/53015119435) | — (fora do loop) | 0 | 0 |

### Digest de Melhorias Auto-Mergeadas Recentes

- `2026-12-31` · [`crono-campo#6`](https://github.com/ScorpionCodeBr/crono-campo/pull/6) — test(notebook): add unit tests for missing edge cases and validation failures
- `2026-12-31` · [`cypherverify#5`](https://github.com/ScorpionCodeBr/cypherverify/pull/5) — test(ed25519): add explicit tests for malformed and invalid signatures
- `2026-12-31` · [`forensic-email#7`](https://github.com/ScorpionCodeBr/forensic-email/pull/7) — test(forensic-report): add unit test for invalid json handling in CLI main
- `2026-12-31` · [`multilateral-clearing-economy#4`](https://github.com/ScorpionCodeBr/multilateral-clearing-economy/pull/4) — test(clearing_engine): add unit test for disconnected agents with zero clearing flow
- `2026-12-31` · [`satoshi-bench#5`](https://github.com/ScorpionCodeBr/satoshi-bench/pull/5) — fix(tests): import pytest in test_benchmark.py
- `2026-12-30` · [`BTC-2140#2`](https://github.com/ScorpionCodeBr/BTC-2140/pull/2) — fix(sim): resolve clippy needless_range_loop warning in weights
- `2026-12-30` · [`crono-campo#4`](https://github.com/ScorpionCodeBr/crono-campo/pull/4) — test(notebook): add unit test for empty files list in seal_bundle
- `2026-12-30` · [`multilateral-clearing-economy#2`](https://github.com/ScorpionCodeBr/multilateral-clearing-economy/pull/2) — test(clearing_engine): add comprehensive edge-case and validation unit tests
<!-- PORTFOLIO-DASHBOARD:END -->
