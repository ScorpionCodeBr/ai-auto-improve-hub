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
- **[`scripts/update_dashboard.py`](scripts/update_dashboard.py)** e **[`.github/workflows/portfolio-dashboard.yml`](.github/workflows/portfolio-dashboard.yml):** painel diário consolidado de saúde dos 21 repositórios.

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
- **Estado global (`control.json`):** 🟢 ATIVO
- **Repositórios monitorados:** 21 · **CI verde:** 17/21 · **PRs `ai-auto-improve` abertos:** 0
- **Última atualização:** `2026-12-30 07:31 UTC`

| Repositório | Stack | Agenda (`cron`) | Último CI | Último AI Auto-Improve | PRs IA Abertos |
| --- | --- | --- | --- | --- | :---: |
| [`BTC-2140`](https://github.com/ScorpionCodeBr/BTC-2140) | Rust | Seg 01:00 UTC | [✅ verde](https://github.com/ScorpionCodeBr/BTC-2140/actions/runs/52700372868) | [✅ verde (2026-12-30)](https://github.com/ScorpionCodeBr/BTC-2140/actions/runs/52693904975) | 0 |
| [`OnionCoin`](https://github.com/ScorpionCodeBr/OnionCoin) | Rust / Python | Seg 03:00 UTC | [✅ verde](https://github.com/ScorpionCodeBr/OnionCoin/actions/runs/52700717620) | ⏸️ aguardando 1ª execução | 0 |
| [`bank-proof`](https://github.com/ScorpionCodeBr/bank-proof) | Python / Go / C / JS / Lean | Seg 05:00 UTC | [✅ verde](https://github.com/ScorpionCodeBr/bank-proof/actions/runs/52700302878) | ⏸️ aguardando 1ª execução | 0 |
| [`bitchem-niv`](https://github.com/ScorpionCodeBr/bitchem-niv) | Python | Ter 01:00 UTC | [✅ verde](https://github.com/ScorpionCodeBr/bitchem-niv/actions/runs/52687864210) | ⏸️ aguardando 1ª execução | 0 |
| [`btcdown-inverse-token`](https://github.com/ScorpionCodeBr/btcdown-inverse-token) | Solidity (Foundry) / Python | Ter 03:00 UTC | [⏳ em execução](https://github.com/ScorpionCodeBr/btcdown-inverse-token/actions/runs/52703499778) | [❌ falhou (2026-12-30)](https://github.com/ScorpionCodeBr/btcdown-inverse-token/actions/runs/52702556458) | 0 |
| [`crono-campo`](https://github.com/ScorpionCodeBr/crono-campo) | Python | Ter 05:00 UTC | [✅ verde](https://github.com/ScorpionCodeBr/crono-campo/actions/runs/52702784859) | ⏸️ aguardando 1ª execução | 0 |
| [`cronohash`](https://github.com/ScorpionCodeBr/cronohash) | Rust | Qua 01:00 UTC | [✅ verde](https://github.com/ScorpionCodeBr/cronohash/actions/runs/52702375157) | ⏸️ aguardando 1ª execução | 0 |
| [`crypto-trading-robot-simulator`](https://github.com/ScorpionCodeBr/crypto-trading-robot-simulator) | Python | Qua 03:00 UTC | [⏳ em execução](https://github.com/ScorpionCodeBr/crypto-trading-robot-simulator/actions/runs/52702077007) | ⏸️ aguardando 1ª execução | 0 |
| [`cypheraudio`](https://github.com/ScorpionCodeBr/cypheraudio) | Python | Qua 05:00 UTC | [✅ verde](https://github.com/ScorpionCodeBr/cypheraudio/actions/runs/52702083617) | ⏸️ aguardando 1ª execução | 0 |
| [`cypherlibrary`](https://github.com/ScorpionCodeBr/cypherlibrary) | Python | Qui 01:00 UTC | [⏳ em execução](https://github.com/ScorpionCodeBr/cypherlibrary/actions/runs/52703248502) | ⏸️ aguardando 1ª execução | 0 |
| [`cypherstack`](https://github.com/ScorpionCodeBr/cypherstack) | Python | Qui 03:00 UTC | [⏳ em execução](https://github.com/ScorpionCodeBr/cypherstack/actions/runs/52703255569) | ⏸️ aguardando 1ª execução | 0 |
| [`cypherverify`](https://github.com/ScorpionCodeBr/cypherverify) | Python / Rust / C | Qui 05:00 UTC | [✅ verde](https://github.com/ScorpionCodeBr/cypherverify/actions/runs/52702747522) | ⏸️ aguardando 1ª execução | 0 |
| [`farol`](https://github.com/ScorpionCodeBr/farol) | Python | Sex 01:00 UTC | [✅ verde](https://github.com/ScorpionCodeBr/farol/actions/runs/52702239375) | ⏸️ aguardando 1ª execução | 0 |
| [`forensic-email`](https://github.com/ScorpionCodeBr/forensic-email) | Python | Sex 03:00 UTC | [✅ verde](https://github.com/ScorpionCodeBr/forensic-email/actions/runs/52701006242) | ⏸️ aguardando 1ª execução | 0 |
| [`multilateral-clearing-economy`](https://github.com/ScorpionCodeBr/multilateral-clearing-economy) | Python / JS | Sex 05:00 UTC | [✅ verde](https://github.com/ScorpionCodeBr/multilateral-clearing-economy/actions/runs/52699784919) | [✅ verde (2026-12-30)](https://github.com/ScorpionCodeBr/multilateral-clearing-economy/actions/runs/52696174673) | 0 |
| [`pix-mesh`](https://github.com/ScorpionCodeBr/pix-mesh) | Python | Sáb 01:00 UTC | [✅ verde](https://github.com/ScorpionCodeBr/pix-mesh/actions/runs/52702516237) | ⏸️ aguardando 1ª execução | 0 |
| [`resilientmesh-protocol`](https://github.com/ScorpionCodeBr/resilientmesh-protocol) | Python / Rust | Sáb 03:00 UTC | [✅ verde](https://github.com/ScorpionCodeBr/resilientmesh-protocol/actions/runs/52702556253) | ⏸️ aguardando 1ª execução | 0 |
| [`satoshi-bench`](https://github.com/ScorpionCodeBr/satoshi-bench) | Python | Sáb 05:00 UTC | [✅ verde](https://github.com/ScorpionCodeBr/satoshi-bench/actions/runs/52702741222) | ⏸️ aguardando 1ª execução | 0 |
| [`satoshi-dollar`](https://github.com/ScorpionCodeBr/satoshi-dollar) | Solidity / Python | Dom 01:00 UTC | [✅ verde](https://github.com/ScorpionCodeBr/satoshi-dollar/actions/runs/52687973085) | ⏸️ aguardando 1ª execução | 0 |
| [`satoshi-forex-dex`](https://github.com/ScorpionCodeBr/satoshi-forex-dex) | Solidity / Python | Dom 03:00 UTC | [✅ verde](https://github.com/ScorpionCodeBr/satoshi-forex-dex/actions/runs/52687985044) | ⏸️ aguardando 1ª execução | 0 |
| [`satoshi-mirror`](https://github.com/ScorpionCodeBr/satoshi-mirror) | Python | Dom 05:00 UTC | [✅ verde](https://github.com/ScorpionCodeBr/satoshi-mirror/actions/runs/52687995302) | ⏸️ aguardando 1ª execução | 0 |
<!-- PORTFOLIO-DASHBOARD:END -->
