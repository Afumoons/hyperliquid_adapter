from __future__ import annotations

import argparse
import importlib.util
import json
from typing import Any

from .config import AdapterConfig
from .info_client import HyperliquidInfoClient
from .models import LimitOrderIntent
from .risk import RiskManager
from .sdk_exchange import HyperliquidSdkExchange


def _print_json(obj: Any) -> None:
    print(json.dumps(obj, indent=2, sort_keys=True))


def _config(args: argparse.Namespace) -> AdapterConfig:
    return AdapterConfig.from_env(network_override=getattr(args, "network", None))


def cmd_mids(args: argparse.Namespace) -> None:
    client = HyperliquidInfoClient(_config(args))
    mids = client.all_mids()
    if args.coins:
        selected = {coin.upper(): mids.get(coin.upper()) for coin in args.coins}
        _print_json(selected)
    else:
        _print_json(mids)


def cmd_state(args: argparse.Namespace) -> None:
    client = HyperliquidInfoClient(_config(args))
    _print_json(client.user_state(args.account))


def cmd_open_orders(args: argparse.Namespace) -> None:
    client = HyperliquidInfoClient(_config(args))
    _print_json(client.open_orders(args.account, frontend=not args.raw))


def cmd_fills(args: argparse.Namespace) -> None:
    client = HyperliquidInfoClient(_config(args))
    _print_json(client.fills(args.account))


def cmd_order_status(args: argparse.Namespace) -> None:
    client = HyperliquidInfoClient(_config(args))
    oid: int | str
    try:
        oid = int(args.oid)
    except ValueError:
        oid = args.oid
    _print_json(client.order_status(oid, args.account))


def _intent_from_args(args: argparse.Namespace) -> LimitOrderIntent:
    return LimitOrderIntent(
        coin=args.coin.upper(),
        side=args.side,
        size=float(args.size),
        price=float(args.price),
        tif=args.tif,
        reduce_only=args.reduce_only,
        cloid=args.cloid,
    )


def cmd_validate_order(args: argparse.Namespace) -> None:
    config = _config(args)
    intent = _intent_from_args(args)
    check = RiskManager(config).validate_limit_order(intent)
    _print_json({"intent": intent.to_summary(), "ok": check.ok, "errors": check.errors, "warnings": check.warnings})


def cmd_place_limit(args: argparse.Namespace) -> None:
    config = _config(args)
    intent = _intent_from_args(args)
    adapter = HyperliquidSdkExchange(config)
    result = adapter.place_limit_order(intent, execute=args.execute, approval_token=args.approval_token)
    _print_json(result)


def cmd_cancel(args: argparse.Namespace) -> None:
    config = _config(args)
    adapter = HyperliquidSdkExchange(config)
    result = adapter.cancel(args.coin, int(args.oid), execute=args.execute, approval_token=args.approval_token)
    _print_json(result)


def cmd_doctor(args: argparse.Namespace) -> None:
    config = _config(args)
    sdk_available = importlib.util.find_spec("hyperliquid") is not None and importlib.util.find_spec("eth_account") is not None
    checks = {
        "network": config.network,
        "base_url": config.base_url,
        "sdk_available": sdk_available,
        "account_address_configured": bool(config.account_address),
        "secret_key_configured": bool(config.secret_key),
        "vault_address_configured": bool(config.vault_address),
        "allowed_coins": sorted(config.allowed_coins or []),
        "max_order_notional_usd": config.max_order_notional_usd,
        "live_trading_enabled": config.live_trading_enabled,
        "approval_token_configured": bool(config.approval_token),
        "mainnet_execute_ready": bool(
            config.is_mainnet
            and config.live_trading_enabled
            and config.approval_token
            and config.secret_key
            and config.account_address
        ),
    }
    warnings = []
    if config.is_mainnet:
        warnings.append("mainnet selected; execution still requires --execute and matching approval token")
    if not config.account_address:
        warnings.append("HL_ACCOUNT_ADDRESS not set; account-specific reads will require --account")
    if not config.secret_key:
        warnings.append("HL_SECRET_KEY not set; signed exchange actions are unavailable")
    _print_json({"checks": checks, "warnings": warnings})


def add_network(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("--network", choices=["testnet", "mainnet"], default=None, help="Overrides HL_NETWORK")


def add_order_args(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("--coin", required=True)
    parser.add_argument("--side", required=True, choices=["buy", "sell"])
    parser.add_argument("--size", required=True, type=float)
    parser.add_argument("--price", required=True, type=float)
    parser.add_argument("--tif", choices=["Gtc", "Ioc", "Alo"], default="Gtc")
    parser.add_argument("--reduce-only", action="store_true")
    parser.add_argument("--cloid")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Safe Hyperliquid adapter CLI")
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser("doctor", help="Check local adapter configuration without exposing secrets")
    add_network(p)
    p.set_defaults(func=cmd_doctor)

    p = sub.add_parser("mids", help="Fetch all mid prices")
    add_network(p)
    p.add_argument("--coins", nargs="*")
    p.set_defaults(func=cmd_mids)

    p = sub.add_parser("state", help="Fetch clearinghouse state for account")
    add_network(p)
    p.add_argument("--account")
    p.set_defaults(func=cmd_state)

    p = sub.add_parser("open-orders", help="Fetch open orders")
    add_network(p)
    p.add_argument("--account")
    p.add_argument("--raw", action="store_true", help="Use raw openOrders instead of frontendOpenOrders")
    p.set_defaults(func=cmd_open_orders)

    p = sub.add_parser("fills", help="Fetch recent user fills")
    add_network(p)
    p.add_argument("--account")
    p.set_defaults(func=cmd_fills)

    p = sub.add_parser("order-status", help="Fetch order status by oid/cloid")
    add_network(p)
    p.add_argument("--account")
    p.add_argument("--oid", required=True)
    p.set_defaults(func=cmd_order_status)

    p = sub.add_parser("validate-order", help="Run local risk checks for a limit order")
    add_network(p)
    add_order_args(p)
    p.set_defaults(func=cmd_validate_order)

    p = sub.add_parser("place-limit", help="Propose or submit a guarded limit order")
    add_network(p)
    add_order_args(p)
    p.add_argument("--execute", action="store_true", help="Actually submit the order if gates pass")
    p.add_argument("--approval-token", help="Required for guarded mainnet execution")
    p.set_defaults(func=cmd_place_limit)

    p = sub.add_parser("cancel", help="Propose or submit a guarded cancel by oid")
    add_network(p)
    p.add_argument("--coin", required=True)
    p.add_argument("--oid", required=True)
    p.add_argument("--execute", action="store_true")
    p.add_argument("--approval-token")
    p.set_defaults(func=cmd_cancel)

    return parser


def main(argv: list[str] | None = None) -> None:
    parser = build_parser()
    args = parser.parse_args(argv)
    args.func(args)


if __name__ == "__main__":
    main()
