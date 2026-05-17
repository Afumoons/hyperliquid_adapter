# Hyperliquid Adapter

Safe Python adapter for Hyperliquid market-data monitoring and guarded order execution.

Built for Afu/Clio with these defaults:

- **Read-only first**: market/account queries do not need private keys.
- **Testnet first**: trading actions default to testnet.
- **No accidental live trading**: mainnet execution is blocked unless explicit environment gates are enabled and an approval token is supplied.
- **No secrets in repo**: private keys must come from environment variables or an external secret manager.

## Project path

```text
C:\laragon\www\hyperliquid_adapter
```

## Install

Recommended in a virtual environment:

```powershell
cd C:\laragon\www\hyperliquid_adapter
python -m venv .venv
.\.venv\Scripts\python -m pip install -U pip
.\.venv\Scripts\python -m pip install -e .
```

The official SDK is included as a dependency for signed trading actions:

```text
hyperliquid-python-sdk
```

Read-only calls use stdlib HTTP and can be tested without the SDK.

Current local venv is already installed at:

```text
C:\laragon\www\hyperliquid_adapter\.venv
```

Use `\.venv\Scripts\python` for reproducible local runs.

## Configuration

Copy `.env.example` to `.env` if you want a local env file, but do **not** commit `.env`.

Important variables:

```text
HL_NETWORK=testnet                 # testnet | mainnet
HL_ACCOUNT_ADDRESS=0x...           # master/subaccount address to query
HL_SECRET_KEY=                     # agent/API wallet private key; only needed for signed actions
HL_VAULT_ADDRESS=                  # optional subaccount/vault address
HL_MAX_ORDER_NOTIONAL_USD=50
HL_ALLOWED_COINS=BTC,ETH,SOL
HL_LIVE_TRADING_ENABLED=false
HL_APPROVAL_TOKEN=                 # required for guarded mainnet execution
```

If using an API/agent wallet, `HL_ACCOUNT_ADDRESS` must be the real master/subaccount address, **not** the agent wallet address.

## CLI examples

Check local setup without exposing secrets:

```powershell
.\.venv\Scripts\python -m hyperliquid_adapter.cli doctor --network testnet
```

Read all mids:

```powershell
python -m hyperliquid_adapter.cli mids --network testnet
```

Read selected mids:

```powershell
python -m hyperliquid_adapter.cli mids --network mainnet --coins BTC ETH SOL
```

User state:

```powershell
python -m hyperliquid_adapter.cli state --account 0xYourAccount --network testnet
```

Open orders:

```powershell
python -m hyperliquid_adapter.cli open-orders --account 0xYourAccount --network testnet
```

Validate a proposed order locally, no execution:

```powershell
python -m hyperliquid_adapter.cli validate-order --coin ETH --side buy --size 0.01 --price 2000
```

Create a testnet order proposal only:

```powershell
python -m hyperliquid_adapter.cli place-limit --network testnet --coin ETH --side buy --size 0.01 --price 1100
```

Actually submit a testnet order:

```powershell
$env:HL_SECRET_KEY="0x...agent_or_test_wallet_key..."
$env:HL_ACCOUNT_ADDRESS="0x...real_account_address..."
.\.venv\Scripts\python -m hyperliquid_adapter.cli place-limit --network testnet --coin ETH --side buy --size 0.01 --price 1100 --execute
```

There is also a PowerShell helper template:

```powershell
.\scripts\configure_testnet_env.ps1 -AccountAddress "0x..." -SecretKey "0x..."
```

Do not paste real keys into chat. Set them locally in PowerShell or a secret manager.

Mainnet execution has extra gates and should not be used until testnet is proven.

## Safety model

Mainnet order execution requires all of the following:

1. CLI `--execute`
2. `HL_NETWORK=mainnet` or `--network mainnet`
3. `HL_LIVE_TRADING_ENABLED=true`
4. `HL_APPROVAL_TOKEN` set in environment
5. Matching `--approval-token <token>` passed for that command
6. Local risk checks pass

Clio policy remains stricter than code: **no live orders without Afu's explicit approval**.

## Development

Run tests:

```powershell
python -m unittest discover -s tests
```

Run smoke import:

```powershell
python -m hyperliquid_adapter.cli --help
```
