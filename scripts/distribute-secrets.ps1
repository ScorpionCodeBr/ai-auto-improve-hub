<#
.SYNOPSIS
Distribute GEMINI_API_KEY from your local environment variable to all
eligible ScorpionCodeBr repositories via GitHub CLI (never hardcoded).

.EXAMPLE
$env:GEMINI_API_KEY = "your-key-here"
.\scripts\distribute-secrets.ps1
#>

$ErrorActionPreference = "Stop"

$Owner = if ($env:GH_OWNER) { $env:GH_OWNER } else { "ScorpionCodeBr" }
$SecretName = "GEMINI_API_KEY"

if ([string]::IsNullOrWhiteSpace($env:GEMINI_API_KEY)) {
    Write-Error "Defina a variável de ambiente GEMINI_API_KEY antes de executar. Ex.: `$env:GEMINI_API_KEY = '...'"
    exit 1
}

$Repos = @(
    "BTC-2140",
    "OnionCoin",
    "bank-proof",
    "bitchem-niv",
    "btcdown-inverse-token",
    "crono-campo",
    "cronohash",
    "crypto-trading-robot-simulator",
    "cypheraudio",
    "cypherlibrary",
    "cypherstack",
    "cypherverify",
    "farol",
    "forensic-email",
    "multilateral-clearing-economy",
    "pix-mesh",
    "resilientmesh-protocol",
    "satoshi-bench",
    "satoshi-dollar",
    "satoshi-forex-dex",
    "satoshi-mirror"
)

Write-Host "Distribuindo secret $SecretName para $($Repos.Count) repositórios de $Owner..."
foreach ($Repo in $Repos) {
    $env:GEMINI_API_KEY | gh secret set $SecretName --repo "$Owner/$Repo"
    Write-Host "  [OK] $Owner/$Repo"
}

Write-Host "Concluído. A chave foi configurada com segurança via GitHub Secrets API."
