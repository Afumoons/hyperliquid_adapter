from __future__ import annotations

import json
import urllib.request
from typing import Any

from .config import AdapterConfig


class HyperliquidInfoClient:
    """Small stdlib read-only client for Hyperliquid `/info`."""

    def __init__(self, config: AdapterConfig, timeout: float = 20.0):
        self.config = config
        self.timeout = timeout

    def post_info(self, payload: dict[str, Any]) -> Any:
        data = json.dumps(payload).encode("utf-8")
        req = urllib.request.Request(
            f"{self.config.base_url}/info",
            data=data,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=self.timeout) as resp:
            return json.loads(resp.read().decode("utf-8"))

    def all_mids(self) -> dict[str, str]:
        return self.post_info({"type": "allMids"})

    def user_state(self, account_address: str | None = None) -> Any:
        user = account_address or self.config.account_address
        if not user:
            raise ValueError("account address required for user_state")
        return self.post_info({"type": "clearinghouseState", "user": user})

    def open_orders(self, account_address: str | None = None, frontend: bool = True) -> Any:
        user = account_address or self.config.account_address
        if not user:
            raise ValueError("account address required for open_orders")
        return self.post_info({"type": "frontendOpenOrders" if frontend else "openOrders", "user": user})

    def fills(self, account_address: str | None = None) -> Any:
        user = account_address or self.config.account_address
        if not user:
            raise ValueError("account address required for fills")
        return self.post_info({"type": "userFills", "user": user})

    def order_status(self, oid: int | str, account_address: str | None = None) -> Any:
        user = account_address or self.config.account_address
        if not user:
            raise ValueError("account address required for order_status")
        return self.post_info({"type": "orderStatus", "user": user, "oid": oid})
