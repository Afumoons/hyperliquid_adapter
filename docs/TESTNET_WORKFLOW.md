# Testnet Signed Order Workflow

This document describes the safe path to test signed Hyperliquid actions.

## 1. Create or choose a testnet wallet/API wallet

Use Hyperliquid testnet only. Do not use the main wallet private key for early testing.

Recommended:

- Create a fresh test wallet or API/agent wallet.
- Keep the private key local.
- Never paste the private key into chat.
- Never commit `.env` or any file containing a key.

## 2. Configure the local shell

PowerShell direct setup:

```powershell
cd C:\laragon\www\hyperliquid_adapter
$env:HL_NETWORK="testnet"
$env:HL_ACCOUNT_ADDRESS="0x...real_account_or_subaccount_address..."
$env:HL_SECRET_KEY="0x...testnet_or_agent_private_key..."
$env:HL_ALLOWED_COINS="BTC,ETH,SOL"
$env:HL_MAX_ORDER_NOTIONAL_USD="50"
$env:HL_LIVE_TRADING_ENABLED="false"
```

Or use the helper:

```powershell
.\scripts\configure_testnet_env.ps1 -AccountAddress "0x..." -SecretKey "0x..."
```

If using an API/agent wallet, `HL_SECRET_KEY` is the agent wallet key, but `HL_ACCOUNT_ADDRESS` must be the real account/subaccount being traded.

## 3. Verify setup

```powershell
.\.venv\Scripts\python -m hyperliquid_adapter.cli doctor --network testnet
.\.venv\Scripts\python -m hyperliquid_adapter.cli mids --network testnet --coins BTC ETH SOL
```

## 4. Read account state

```powershell
.\.venv\Scripts\python -m hyperliquid_adapter.cli state --network testnet
.\.venv\Scripts\python -m hyperliquid_adapter.cli open-orders --network testnet
```

If this returns empty or an account-value error, confirm the account has testnet funds and that `HL_ACCOUNT_ADDRESS` is not the agent wallet address.

## 5. Validate before executing

```powershell
.\.venv\Scripts\python -m hyperliquid_adapter.cli validate-order --network testnet --coin ETH --side buy --size 0.01 --price 1100
```

## 6. Proposal-only order

This loads the signed-action adapter but does not submit because `--execute` is omitted:

```powershell
.\.venv\Scripts\python -m hyperliquid_adapter.cli place-limit --network testnet --coin ETH --side buy --size 0.01 --price 1100
```

## 7. Execute tiny testnet order

Use a deliberately low bid/ask that should rest, then cancel it.

```powershell
.\.venv\Scripts\python -m hyperliquid_adapter.cli place-limit --network testnet --coin ETH --side buy --size 0.01 --price 1100 --execute
```

If the result contains a resting `oid`, cancel it:

```powershell
.\.venv\Scripts\python -m hyperliquid_adapter.cli cancel --network testnet --coin ETH --oid <OID> --execute
```

## 8. Mainnet remains disabled

Mainnet execution is blocked by default and also by Clio policy. Live orders require explicit Afu approval.
