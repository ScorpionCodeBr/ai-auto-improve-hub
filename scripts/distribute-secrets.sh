#!/usr/bin/env bash
# Distribute GEMINI_API_KEY from your local environment variable to all
# eligible ScorpionCodeBr repositories via GitHub CLI (never hardcoded).
#
# Usage:
#   export GEMINI_API_KEY="your-key-here"
#   ./scripts/distribute-secrets.sh

set -euo pipefail

OWNER="${GH_OWNER:-ScorpionCodeBr}"
SECRET_NAME="GEMINI_API_KEY"

if [ -z "${GEMINI_API_KEY:-}" ]; then
  echo "Erro: defina a variável de ambiente GEMINI_API_KEY antes de executar." >&2
  echo "Exemplo: export GEMINI_API_KEY='...' && ./scripts/distribute-secrets.sh" >&2
  exit 1
fi

REPOS=(
  "BTC-2140"
  "OnionCoin"
  "bank-proof"
  "bitchem-niv"
  "btcdown-inverse-token"
  "crono-campo"
  "cronohash"
  "crypto-trading-robot-simulator"
  "cypheraudio"
  "cypherlibrary"
  "cypherstack"
  "cypherverify"
  "farol"
  "forensic-email"
  "multilateral-clearing-economy"
  "pix-mesh"
  "resilientmesh-protocol"
  "satoshi-bench"
  "satoshi-dollar"
  "satoshi-forex-dex"
  "satoshi-mirror"
)

echo "Distribuindo secret ${SECRET_NAME} para ${#REPOS[@]} repositórios de ${OWNER}..."
for repo in "${REPOS[@]}"; do
  printf '%s' "$GEMINI_API_KEY" | gh secret set "$SECRET_NAME" --repo "${OWNER}/${repo}"
  echo "  [OK] ${OWNER}/${repo}"
done

echo "Concluído. A chave foi configurada com segurança via GitHub Secrets API."
