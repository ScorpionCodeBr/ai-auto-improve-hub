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
- **Repositórios monitorados:** 44 (todos os públicos da conta; 21 no loop diário `ai-auto-improve`) · **CI verde:** 42/44 · **PRs `ai-auto-improve` abertos:** 0 · **Melhorias IA mergeadas (recentes):** 16
- **Última atualização:** `2027-01-02 13:59 UTC`

> ⚠️ **Alerta de Observabilidade:** 3 repositório(s) com 2 falhas consecutivas no `ai-auto-improve`: [`crypto-trading-robot-simulator`](https://github.com/ScorpionCodeBr/crypto-trading-robot-simulator/actions/workflows/ai-auto-improve.yml), [`cypheraudio`](https://github.com/ScorpionCodeBr/cypheraudio/actions/workflows/ai-auto-improve.yml), [`cypherstack`](https://github.com/ScorpionCodeBr/cypherstack/actions/workflows/ai-auto-improve.yml)

| Repositório | Stack | Agenda (`cron`) | Último CI | Último AI Auto-Improve | PRs IA Abertos | Mergeados |
| --- | --- | --- | --- | --- | :---: | :---: |
| [`satoshi-dollar`](https://github.com/ScorpionCodeBr/satoshi-dollar) | Python / Rust / Lean 4 | Diário 00:10 UTC | [✅ verde](https://github.com/ScorpionCodeBr/satoshi-dollar/actions/runs/53014462403) | [✅ verde (2027-01-02)](https://github.com/ScorpionCodeBr/satoshi-dollar/actions/runs/53257045222) | 0 | 0 |
| [`satoshi-forex-dex`](https://github.com/ScorpionCodeBr/satoshi-forex-dex) | Python / Rust / Lean 4 | Diário 01:10 UTC | [✅ verde](https://github.com/ScorpionCodeBr/satoshi-forex-dex/actions/runs/52831548326) | [✅ verde (2027-01-02)](https://github.com/ScorpionCodeBr/satoshi-forex-dex/actions/runs/53267624333) | 0 | 0 |
| [`satoshi-mirror`](https://github.com/ScorpionCodeBr/satoshi-mirror) | Python / Rust / Lean 4 | Diário 02:10 UTC | [✅ verde](https://github.com/ScorpionCodeBr/satoshi-mirror/actions/runs/53258397744) | [✅ verde (2027-01-02)](https://github.com/ScorpionCodeBr/satoshi-mirror/actions/runs/53275625688) | 0 | 0 |
| [`BTC-2140`](https://github.com/ScorpionCodeBr/BTC-2140) | Rust | Diário 03:10 UTC | [✅ verde](https://github.com/ScorpionCodeBr/BTC-2140/actions/runs/52831289131) | [✅ verde (2027-01-02)](https://github.com/ScorpionCodeBr/BTC-2140/actions/runs/53282773218) | 0 | 2 |
| [`OnionCoin`](https://github.com/ScorpionCodeBr/OnionCoin) | Rust / Python / Lean 4 | Diário 04:10 UTC | [✅ verde](https://github.com/ScorpionCodeBr/OnionCoin/actions/runs/53136490047) | [✅ verde (2027-01-02)](https://github.com/ScorpionCodeBr/OnionCoin/actions/runs/53289955618) | 0 | 0 |
| [`bank-proof`](https://github.com/ScorpionCodeBr/bank-proof) | Python / Go / C / JS / Lean 4 | Diário 05:10 UTC | [✅ verde](https://github.com/ScorpionCodeBr/bank-proof/actions/runs/53240092630) | [✅ verde (2027-01-02)](https://github.com/ScorpionCodeBr/bank-proof/actions/runs/53294976353) | 0 | 0 |
| [`bitchem-niv`](https://github.com/ScorpionCodeBr/bitchem-niv) | Python | Diário 06:10 UTC | [✅ verde](https://github.com/ScorpionCodeBr/bitchem-niv/actions/runs/52831332951) | [✅ verde (2027-01-02)](https://github.com/ScorpionCodeBr/bitchem-niv/actions/runs/53304050660) | 0 | 0 |
| [`btcdown-inverse-token`](https://github.com/ScorpionCodeBr/btcdown-inverse-token) | Solidity (Foundry) / Python / Lean 4 | Diário 07:10 UTC | [✅ verde](https://github.com/ScorpionCodeBr/btcdown-inverse-token/actions/runs/53198407451) | [✅ verde (2027-01-01)](https://github.com/ScorpionCodeBr/btcdown-inverse-token/actions/runs/53160738432) | 0 | 0 |
| [`crono-campo`](https://github.com/ScorpionCodeBr/crono-campo) | Python | Diário 08:10 UTC | [✅ verde](https://github.com/ScorpionCodeBr/crono-campo/actions/runs/53051358887) | [❌ falhou (2027-01-01)](https://github.com/ScorpionCodeBr/crono-campo/actions/runs/53167314781) | 0 | 2 |
| [`cronohash`](https://github.com/ScorpionCodeBr/cronohash) | Python / Web Crypto | Diário 09:10 UTC | [✅ verde](https://github.com/ScorpionCodeBr/cronohash/actions/runs/52831371145) | [✅ verde (2027-01-01)](https://github.com/ScorpionCodeBr/cronohash/actions/runs/53171829648) | 0 | 0 |
| [`crypto-trading-robot-simulator`](https://github.com/ScorpionCodeBr/crypto-trading-robot-simulator) | Python | Diário 10:10 UTC | [✅ verde](https://github.com/ScorpionCodeBr/crypto-trading-robot-simulator/actions/runs/52924971108) | [❌ falhou (2027-01-01)](https://github.com/ScorpionCodeBr/crypto-trading-robot-simulator/actions/runs/53178034381) | 0 | 0 |
| [`cypheraudio`](https://github.com/ScorpionCodeBr/cypheraudio) | Python / NSIS | Diário 11:10 UTC | [✅ verde](https://github.com/ScorpionCodeBr/cypheraudio/actions/runs/53259205323) | [❌ falhou (2027-01-01)](https://github.com/ScorpionCodeBr/cypheraudio/actions/runs/53183276573) | 0 | 0 |
| [`cypherlibrary`](https://github.com/ScorpionCodeBr/cypherlibrary) | Python / NSIS | Diário 12:10 UTC | [✅ verde](https://github.com/ScorpionCodeBr/cypherlibrary/actions/runs/53258738093) | [✅ verde (2027-01-01)](https://github.com/ScorpionCodeBr/cypherlibrary/actions/runs/53189843420) | 0 | 0 |
| [`cypherstack`](https://github.com/ScorpionCodeBr/cypherstack) | Python / TS / NSIS | Diário 13:10 UTC | [❌ falhou](https://github.com/ScorpionCodeBr/cypherstack/actions/runs/52977560401) | [❌ falhou (2027-01-01)](https://github.com/ScorpionCodeBr/cypherstack/actions/runs/53197616780) | 0 | 0 |
| [`cypherverify`](https://github.com/ScorpionCodeBr/cypherverify) | Python / Rust / C | Diário 14:10 UTC | [✅ verde](https://github.com/ScorpionCodeBr/cypherverify/actions/runs/53178508604) | [✅ verde (2027-01-01)](https://github.com/ScorpionCodeBr/cypherverify/actions/runs/53200966172) | 0 | 2 |
| [`farol`](https://github.com/ScorpionCodeBr/farol) | Python | Diário 15:10 UTC | [✅ verde](https://github.com/ScorpionCodeBr/farol/actions/runs/52831443446) | [✅ verde (2027-01-01)](https://github.com/ScorpionCodeBr/farol/actions/runs/53203773238) | 0 | 1 |
| [`forensic-email`](https://github.com/ScorpionCodeBr/forensic-email) | Python / NSIS / SLSA | Diário 16:10 UTC | [✅ verde](https://github.com/ScorpionCodeBr/forensic-email/actions/runs/53053123638) | [✅ verde (2027-01-01)](https://github.com/ScorpionCodeBr/forensic-email/actions/runs/53207529797) | 0 | 1 |
| [`multilateral-clearing-economy`](https://github.com/ScorpionCodeBr/multilateral-clearing-economy) | Python / JS | Diário 17:10 UTC | [✅ verde](https://github.com/ScorpionCodeBr/multilateral-clearing-economy/actions/runs/53137241977) | [✅ verde (2027-01-01)](https://github.com/ScorpionCodeBr/multilateral-clearing-economy/actions/runs/53210715860) | 0 | 2 |
| [`pix-mesh`](https://github.com/ScorpionCodeBr/pix-mesh) | Python / ESP32-S3 | Diário 18:10 UTC | [✅ verde](https://github.com/ScorpionCodeBr/pix-mesh/actions/runs/52831493964) | [✅ verde (2027-01-01)](https://github.com/ScorpionCodeBr/pix-mesh/actions/runs/53216366601) | 0 | 2 |
| [`resilientmesh-protocol`](https://github.com/ScorpionCodeBr/resilientmesh-protocol) | Python / Rust / ESP32-S3 | Diário 19:10 UTC | [✅ verde](https://github.com/ScorpionCodeBr/resilientmesh-protocol/actions/runs/52831509693) | [✅ verde (2027-01-02)](https://github.com/ScorpionCodeBr/resilientmesh-protocol/actions/runs/53224339152) | 0 | 1 |
| [`satoshi-bench`](https://github.com/ScorpionCodeBr/satoshi-bench) | Python | Diário 20:10 UTC | [✅ verde](https://github.com/ScorpionCodeBr/satoshi-bench/actions/runs/53178568245) | [✅ verde (2027-01-02)](https://github.com/ScorpionCodeBr/satoshi-bench/actions/runs/53227682811) | 0 | 3 |
| [`ScorpionCodeBr`](https://github.com/ScorpionCodeBr/ScorpionCodeBr) | Markdown (perfil) | — | — | — (fora do loop) | 0 | 0 |
| [`ScorpionCodeBr.github.io`](https://github.com/ScorpionCodeBr/ScorpionCodeBr.github.io) | HTML | — | [✅ verde](https://github.com/ScorpionCodeBr/ScorpionCodeBr.github.io/actions/runs/53060592666) | — (fora do loop) | 0 | 0 |
| [`ai-auto-improve-hub`](https://github.com/ScorpionCodeBr/ai-auto-improve-hub) | Python / PowerShell / Shell | — | [✅ verde](https://github.com/ScorpionCodeBr/ai-auto-improve-hub/actions/runs/53136683480) | — (fora do loop) | 0 | 0 |
| [`alerta-claro`](https://github.com/ScorpionCodeBr/alerta-claro) | Python / HTML / CSS | — | [✅ verde](https://github.com/ScorpionCodeBr/alerta-claro/actions/runs/53099103168) | — (fora do loop) | 0 | 0 |
| [`beneficio-sem-erro`](https://github.com/ScorpionCodeBr/beneficio-sem-erro) | Python / HTML / CSS | — | [✅ verde](https://github.com/ScorpionCodeBr/beneficio-sem-erro/actions/runs/53258310523) | — (fora do loop) | 0 | 0 |
| [`brl-stablecoin-scorecard`](https://github.com/ScorpionCodeBr/brl-stablecoin-scorecard) | HTML / Python / CSS | — | [✅ verde](https://github.com/ScorpionCodeBr/brl-stablecoin-scorecard/actions/runs/52988146925) | — (fora do loop) | 0 | 0 |
| [`cadunico-no-prazo`](https://github.com/ScorpionCodeBr/cadunico-no-prazo) | Python / HTML / CSS | — | [✅ verde](https://github.com/ScorpionCodeBr/cadunico-no-prazo/actions/runs/53258266262) | — (fora do loop) | 0 | 0 |
| [`comprovantes-verificaveis`](https://github.com/ScorpionCodeBr/comprovantes-verificaveis) | HTML / Python / CSS | — | [✅ verde](https://github.com/ScorpionCodeBr/comprovantes-verificaveis/actions/runs/53060548966) | — (fora do loop) | 0 | 0 |
| [`confirma-e-repassa`](https://github.com/ScorpionCodeBr/confirma-e-repassa) | Python / HTML / CSS | — | [✅ verde](https://github.com/ScorpionCodeBr/confirma-e-repassa/actions/runs/53136402582) | — (fora do loop) | 0 | 0 |
| [`dores-do-brasil`](https://github.com/ScorpionCodeBr/dores-do-brasil) | HTML / Python | — | [✅ verde](https://github.com/ScorpionCodeBr/dores-do-brasil/actions/runs/53001552088) | — (fora do loop) | 0 | 0 |
| [`fila-da-creche`](https://github.com/ScorpionCodeBr/fila-da-creche) | HTML / Python / CSS | — | [✅ verde](https://github.com/ScorpionCodeBr/fila-da-creche/actions/runs/53136979148) | — (fora do loop) | 0 | 0 |
| [`fila-unica-precatorios`](https://github.com/ScorpionCodeBr/fila-unica-precatorios) | HTML / Python | — | [✅ verde](https://github.com/ScorpionCodeBr/fila-unica-precatorios/actions/runs/53098753306) | — (fora do loop) | 0 | 0 |
| [`leilao-nacional-bcb`](https://github.com/ScorpionCodeBr/leilao-nacional-bcb) | Python / HTML | — | [✅ verde](https://github.com/ScorpionCodeBr/leilao-nacional-bcb/actions/runs/53074960915) | — (fora do loop) | 0 | 0 |
| [`leilao-relampago-lightning`](https://github.com/ScorpionCodeBr/leilao-relampago-lightning) | Python / HTML | — | [✅ verde](https://github.com/ScorpionCodeBr/leilao-relampago-lightning/actions/runs/53075442764) | — (fora do loop) | 0 | 0 |
| [`mei-em-dia`](https://github.com/ScorpionCodeBr/mei-em-dia) | Python / HTML / CSS | — | [✅ verde](https://github.com/ScorpionCodeBr/mei-em-dia/actions/runs/53098797811) | — (fora do loop) | 0 | 0 |
| [`onibus-na-hora`](https://github.com/ScorpionCodeBr/onibus-na-hora) | HTML / Python / CSS | — | [✅ verde](https://github.com/ScorpionCodeBr/onibus-na-hora/actions/runs/53060421848) | — (fora do loop) | 0 | 0 |
| [`pausa-antes-do-pix`](https://github.com/ScorpionCodeBr/pausa-antes-do-pix) | HTML / Python / JavaScript | — | [✅ verde](https://github.com/ScorpionCodeBr/pausa-antes-do-pix/actions/runs/53060430078) | — (fora do loop) | 0 | 0 |
| [`preco-liquido-rural`](https://github.com/ScorpionCodeBr/preco-liquido-rural) | Python / HTML / JavaScript | — | [✅ verde](https://github.com/ScorpionCodeBr/preco-liquido-rural/actions/runs/53098659128) | — (fora do loop) | 0 | 0 |
| [`propostas-drex-pix`](https://github.com/ScorpionCodeBr/propostas-drex-pix) | HTML / Python / CSS | — | [✅ verde](https://github.com/ScorpionCodeBr/propostas-drex-pix/actions/runs/52989111271) | — (fora do loop) | 0 | 0 |
| [`prova-pronta`](https://github.com/ScorpionCodeBr/prova-pronta) | Python / HTML / CSS | — | [✅ verde](https://github.com/ScorpionCodeBr/prova-pronta/actions/runs/53136574848) | — (fora do loop) | 0 | 0 |
| [`quantum-monetario`](https://github.com/ScorpionCodeBr/quantum-monetario) | HTML / CSS / JavaScript | — | [✅ verde](https://github.com/ScorpionCodeBr/quantum-monetario/actions/runs/53060435493) | — (fora do loop) | 0 | 0 |
| [`sovereign-fx-clearing`](https://github.com/ScorpionCodeBr/sovereign-fx-clearing) | HTML / CSS / JavaScript | — | [✅ verde](https://github.com/ScorpionCodeBr/sovereign-fx-clearing/actions/runs/53050897334) | — (fora do loop) | 0 | 0 |
| [`vigia-ai`](https://github.com/ScorpionCodeBr/vigia-ai) | HTML / Python / CSS | — | [✅ verde](https://github.com/ScorpionCodeBr/vigia-ai/actions/runs/53258447348) | — (fora do loop) | 0 | 0 |

### Digest de Melhorias Auto-Mergeadas Recentes

- `2027-01-02` · [`BTC-2140#4`](https://github.com/ScorpionCodeBr/BTC-2140/pull/4) — fix(rules): guard target_vb=0 and u64 overflow in next_base_fee with edge tests
- `2027-01-02` · [`satoshi-bench#7`](https://github.com/ScorpionCodeBr/satoshi-bench/pull/7) — test(onion-economics): add unit tests for missing parameter boundary validations
- `2027-01-01` · [`cypherverify#6`](https://github.com/ScorpionCodeBr/cypherverify/pull/6) — test(ed25519): add explicit test coverage for non-canonical point encodings
- `2027-01-01` · [`farol#11`](https://github.com/ScorpionCodeBr/farol/pull/11) — test(resilience): add unit tests for parameter validation and error branches
- `2027-01-01` · [`pix-mesh#6`](https://github.com/ScorpionCodeBr/pix-mesh/pull/6) — test(virtual-rf): add robust timeout and malformed frame test coverage
- `2027-01-01` · [`resilientmesh-protocol#6`](https://github.com/ScorpionCodeBr/resilientmesh-protocol/pull/6) — test(partition): add robust unit tests for deterministic hybrid partition simulator
- `2027-01-01` · [`satoshi-bench#6`](https://github.com/ScorpionCodeBr/satoshi-bench/pull/6) — test(onion-economics): add unit tests for parameter validation edge cases
- `2026-12-31` · [`crono-campo#6`](https://github.com/ScorpionCodeBr/crono-campo/pull/6) — test(notebook): add unit tests for missing edge cases and validation failures
- `2026-12-31` · [`cypherverify#5`](https://github.com/ScorpionCodeBr/cypherverify/pull/5) — test(ed25519): add explicit tests for malformed and invalid signatures
- `2026-12-31` · [`forensic-email#7`](https://github.com/ScorpionCodeBr/forensic-email/pull/7) — test(forensic-report): add unit test for invalid json handling in CLI main
- `2026-12-31` · [`multilateral-clearing-economy#4`](https://github.com/ScorpionCodeBr/multilateral-clearing-economy/pull/4) — test(clearing_engine): add unit test for disconnected agents with zero clearing flow
- `2026-12-31` · [`pix-mesh#5`](https://github.com/ScorpionCodeBr/pix-mesh/pull/5) — test(envelope): add rigorous boundary and validation edge-case tests
- `2026-12-31` · [`satoshi-bench#5`](https://github.com/ScorpionCodeBr/satoshi-bench/pull/5) — fix(tests): import pytest in test_benchmark.py
- `2026-12-30` · [`BTC-2140#2`](https://github.com/ScorpionCodeBr/BTC-2140/pull/2) — fix(sim): resolve clippy needless_range_loop warning in weights
- `2026-12-30` · [`crono-campo#4`](https://github.com/ScorpionCodeBr/crono-campo/pull/4) — test(notebook): add unit test for empty files list in seal_bundle
<!-- PORTFOLIO-DASHBOARD:END -->
