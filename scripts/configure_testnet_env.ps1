# Safe local helper for Hyperliquid adapter testnet configuration.
# Usage:
#   Copy this file or run it after replacing placeholders in your current PowerShell session.
#   Do NOT commit real private keys. Do NOT paste private keys into chat.

param(
  [string]$AccountAddress = "",
  [string]$SecretKey = "",
  [string]$AllowedCoins = "BTC,ETH,SOL",
  [string]$MaxOrderNotionalUsd = "50"
)

$env:HL_NETWORK = "testnet"
$env:HL_ACCOUNT_ADDRESS = $AccountAddress
$env:HL_SECRET_KEY = $SecretKey
$env:HL_ALLOWED_COINS = $AllowedCoins
$env:HL_MAX_ORDER_NOTIONAL_USD = $MaxOrderNotionalUsd
$env:HL_LIVE_TRADING_ENABLED = "false"
$env:HL_APPROVAL_TOKEN = ""

Write-Host "Hyperliquid adapter env configured for TESTNET only."
Write-Host "Account address set:" ([bool]$env:HL_ACCOUNT_ADDRESS)
Write-Host "Secret key set:" ([bool]$env:HL_SECRET_KEY)
Write-Host "Live trading enabled:" $env:HL_LIVE_TRADING_ENABLED
