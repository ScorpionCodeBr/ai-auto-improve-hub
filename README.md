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
