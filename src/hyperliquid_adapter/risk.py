from __future__ import annotations

from dataclasses import dataclass, field

from .config import AdapterConfig
from .models import LimitOrderIntent


@dataclass(frozen=True)
class RiskCheckResult:
    ok: bool
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)

    def raise_if_blocked(self) -> None:
        if not self.ok:
            raise ValueError("Risk check failed: " + "; ".join(self.errors))


class RiskManager:
    def __init__(self, config: AdapterConfig):
        self.config = config

    def validate_limit_order(self, intent: LimitOrderIntent) -> RiskCheckResult:
        errors: list[str] = []
        warnings: list[str] = []
        coin = intent.coin.upper()

        if intent.size <= 0:
            errors.append("size must be > 0")
        if intent.price <= 0:
            errors.append("price must be > 0")

        allowed = self.config.allowed_coins or set()
        if allowed and coin not in allowed:
            errors.append(f"coin {coin} is not in allowed list: {', '.join(sorted(allowed))}")

        if intent.notional_usd < self.config.min_order_notional_usd:
            warnings.append(
                f"notional ${intent.notional_usd:.2f} is below Hyperliquid's common $"
                f"{self.config.min_order_notional_usd:.2f} minimum; exchange may reject"
            )

        if intent.notional_usd > self.config.max_order_notional_usd:
            errors.append(
                f"notional ${intent.notional_usd:.2f} exceeds max order cap "
                f"${self.config.max_order_notional_usd:.2f}"
            )

        if intent.tif not in {"Gtc", "Ioc", "Alo"}:
            errors.append("tif must be one of Gtc, Ioc, Alo")

        return RiskCheckResult(ok=not errors, errors=errors, warnings=warnings)

    def validate_execution_gate(self, execute: bool, approval_token: str | None = None) -> RiskCheckResult:
        errors: list[str] = []
        warnings: list[str] = []

        if not execute:
            warnings.append("proposal-only mode; no order will be submitted")
            return RiskCheckResult(ok=True, warnings=warnings)

        if self.config.is_mainnet:
            if not self.config.live_trading_enabled:
                errors.append("mainnet execution blocked: HL_LIVE_TRADING_ENABLED is not true")
            if not self.config.approval_token:
                errors.append("mainnet execution blocked: HL_APPROVAL_TOKEN is not configured")
            if approval_token != self.config.approval_token:
                errors.append("mainnet execution blocked: approval token mismatch or missing")
        else:
            warnings.append("testnet execution requested")

        return RiskCheckResult(ok=not errors, errors=errors, warnings=warnings)
