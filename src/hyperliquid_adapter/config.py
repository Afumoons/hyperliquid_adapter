from __future__ import annotations

import os
from dataclasses import dataclass

from .constants import NETWORK_URLS


def _bool_env(name: str, default: bool = False) -> bool:
    raw = os.getenv(name)
    if raw is None:
        return default
    return raw.strip().lower() in {"1", "true", "yes", "y", "on"}


def _csv_env(name: str, default: str = "") -> set[str]:
    raw = os.getenv(name, default)
    return {item.strip().upper() for item in raw.split(",") if item.strip()}


@dataclass(frozen=True)
class AdapterConfig:
    network: str = "testnet"
    account_address: str | None = None
    secret_key: str | None = None
    vault_address: str | None = None
    max_order_notional_usd: float = 50.0
    max_position_notional_usd: float = 100.0
    min_order_notional_usd: float = 10.0
    allowed_coins: set[str] | None = None
    live_trading_enabled: bool = False
    approval_token: str | None = None

    @property
    def base_url(self) -> str:
        try:
            return NETWORK_URLS[self.network]
        except KeyError as exc:
            raise ValueError(f"Unsupported network {self.network!r}; use testnet or mainnet") from exc

    @property
    def is_mainnet(self) -> bool:
        return self.network == "mainnet"

    @classmethod
    def from_env(cls, network_override: str | None = None) -> "AdapterConfig":
        network = (network_override or os.getenv("HL_NETWORK", "testnet")).strip().lower()
        return cls(
            network=network,
            account_address=os.getenv("HL_ACCOUNT_ADDRESS") or None,
            secret_key=os.getenv("HL_SECRET_KEY") or None,
            vault_address=os.getenv("HL_VAULT_ADDRESS") or None,
            max_order_notional_usd=float(os.getenv("HL_MAX_ORDER_NOTIONAL_USD", "50")),
            max_position_notional_usd=float(os.getenv("HL_MAX_POSITION_NOTIONAL_USD", "100")),
            min_order_notional_usd=float(os.getenv("HL_MIN_ORDER_NOTIONAL_USD", "10")),
            allowed_coins=_csv_env("HL_ALLOWED_COINS", "BTC,ETH,SOL"),
            live_trading_enabled=_bool_env("HL_LIVE_TRADING_ENABLED", False),
            approval_token=os.getenv("HL_APPROVAL_TOKEN") or None,
        )
