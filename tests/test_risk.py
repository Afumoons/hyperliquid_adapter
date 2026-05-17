import unittest

from hyperliquid_adapter.config import AdapterConfig
from hyperliquid_adapter.models import LimitOrderIntent
from hyperliquid_adapter.risk import RiskManager


class RiskManagerTests(unittest.TestCase):
    def test_allows_small_allowed_testnet_order(self):
        cfg = AdapterConfig(network="testnet", allowed_coins={"ETH"}, max_order_notional_usd=100)
        intent = LimitOrderIntent(coin="ETH", side="buy", size=0.01, price=2000)
        result = RiskManager(cfg).validate_limit_order(intent)
        self.assertTrue(result.ok)
        self.assertEqual(result.errors, [])

    def test_blocks_disallowed_coin(self):
        cfg = AdapterConfig(network="testnet", allowed_coins={"ETH"})
        intent = LimitOrderIntent(coin="BTC", side="buy", size=0.01, price=2000)
        result = RiskManager(cfg).validate_limit_order(intent)
        self.assertFalse(result.ok)
        self.assertIn("coin BTC is not in allowed list: ETH", result.errors)

    def test_blocks_oversized_order(self):
        cfg = AdapterConfig(network="testnet", allowed_coins={"ETH"}, max_order_notional_usd=50)
        intent = LimitOrderIntent(coin="ETH", side="buy", size=1, price=2000)
        result = RiskManager(cfg).validate_limit_order(intent)
        self.assertFalse(result.ok)
        self.assertTrue(any("exceeds max order cap" in e for e in result.errors))

    def test_mainnet_gate_requires_env_and_token(self):
        cfg = AdapterConfig(network="mainnet", live_trading_enabled=False, approval_token="secret")
        result = RiskManager(cfg).validate_execution_gate(execute=True, approval_token="secret")
        self.assertFalse(result.ok)
        self.assertTrue(any("HL_LIVE_TRADING_ENABLED" in e for e in result.errors))

    def test_testnet_execute_gate_ok(self):
        cfg = AdapterConfig(network="testnet")
        result = RiskManager(cfg).validate_execution_gate(execute=True)
        self.assertTrue(result.ok)
        self.assertIn("testnet execution requested", result.warnings)


if __name__ == "__main__":
    unittest.main()
