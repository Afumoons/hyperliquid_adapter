# Safety Policy

This adapter is intentionally conservative.

## Never do these

- Do not commit `.env`, private keys, seed phrases, or wallet exports.
- Do not use a master wallet key for automation if an API/agent wallet can be used.
- Do not run mainnet execution without explicit human approval.
- Do not give an agent wallet more funds or account scope than necessary.

## Recommended mainnet setup later

1. Create a dedicated Hyperliquid subaccount.
2. Fund it with a small capped amount only.
3. Create/approve a named API wallet for this bot/process.
4. Store the private key outside Git.
5. Start with reduce-only and tiny notional smoke tests.
6. Keep dead-man's switch and max daily loss protection enabled.

## Clio/Afu rule

Live trading orders require explicit Afu approval. Analysis and proposals are not execution permission.
