from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

Side = Literal["buy", "sell"]
Tif = Literal["Gtc", "Ioc", "Alo"]


@dataclass(frozen=True)
class LimitOrderIntent:
    coin: str
    side: Side
    size: float
    price: float
    tif: Tif = "Gtc"
    reduce_only: bool = False
    cloid: str | None = None

    @property
    def is_buy(self) -> bool:
        return self.side == "buy"

    @property
    def notional_usd(self) -> float:
        return abs(self.size * self.price)

    def to_summary(self) -> dict:
        return {
            "coin": self.coin.upper(),
            "side": self.side,
            "size": self.size,
            "price": self.price,
            "notional_usd": round(self.notional_usd, 6),
            "tif": self.tif,
            "reduce_only": self.reduce_only,
            "cloid": self.cloid,
        }
