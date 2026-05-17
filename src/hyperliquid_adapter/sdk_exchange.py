from __future__ import annotations

from .config import AdapterConfig
from .models import LimitOrderIntent
from .risk import RiskManager


class HyperliquidSdkExchange:
    """Guarded wrapper around the official Hyperliquid Python SDK.

    Imports SDK dependencies lazily so read-only usage works even before installing
    optional trading dependencies.
    """

    def __init__(self, config: AdapterConfig):
        self.config = config
        self.risk = RiskManager(config)
        if not config.secret_key:
            raise ValueError("HL_SECRET_KEY is required for signed exchange actions")
        if config.secret_key.strip().lower().startswith("0x000000"):
            raise ValueError("Refusing placeholder private key")

        try:
            import eth_account
            from hyperliquid.exchange import Exchange
        except ImportError as exc:
            raise RuntimeError(
                "Signed actions require dependencies. Run: python -m pip install -e ."
            ) from exc

        wallet = eth_account.Account.from_key(config.secret_key)
        self.wallet_address = wallet.address
        self.exchange = Exchange(
            wallet,
            config.base_url,
            account_address=config.account_address,
            vault_address=config.vault_address,
        )

    def place_limit_order(
        self,
        intent: LimitOrderIntent,
        *,
        execute: bool = False,
        approval_token: str | None = None,
    ) -> dict:
        order_check = self.risk.validate_limit_order(intent)
        gate_check = self.risk.validate_execution_gate(execute=execute, approval_token=approval_token)

        result = {
            "intent": intent.to_summary(),
            "network": self.config.network,
            "wallet_address": self.wallet_address,
            "account_address": self.config.account_address,
            "risk": {
                "order_ok": order_check.ok,
                "order_errors": order_check.errors,
                "order_warnings": order_check.warnings,
                "gate_ok": gate_check.ok,
                "gate_errors": gate_check.errors,
                "gate_warnings": gate_check.warnings,
            },
            "executed": False,
            "exchange_response": None,
        }

        if not order_check.ok or not gate_check.ok:
            return result

        if not execute:
            return result

        response = self.exchange.order(
            intent.coin.upper(),
            intent.is_buy,
            intent.size,
            intent.price,
            {"limit": {"tif": intent.tif}},
            reduce_only=intent.reduce_only,
            cloid=intent.cloid,
        )
        result["executed"] = True
        result["exchange_response"] = response
        return result

    def cancel(self, coin: str, oid: int, *, execute: bool = False, approval_token: str | None = None) -> dict:
        gate_check = self.risk.validate_execution_gate(execute=execute, approval_token=approval_token)
        result = {
            "coin": coin.upper(),
            "oid": oid,
            "network": self.config.network,
            "risk": {
                "gate_ok": gate_check.ok,
                "gate_errors": gate_check.errors,
                "gate_warnings": gate_check.warnings,
            },
            "executed": False,
            "exchange_response": None,
        }
        if not gate_check.ok or not execute:
            return result
        response = self.exchange.cancel(coin.upper(), oid)
        result["executed"] = True
        result["exchange_response"] = response
        return result
