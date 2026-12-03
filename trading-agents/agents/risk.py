"""Risk Guard - the rules every trade must pass. Pure functions, no MT5 needed."""
from __future__ import annotations

import math

from .models import SymbolSpec


def _decimals(step: float) -> int:
    s = f"{step:.10f}".rstrip("0")
    return len(s.split(".")[1]) if "." in s else 0


def lot_size(risk_money: float, entry: float, sl: float, spec: SymbolSpec) -> float:
    """Lots such that hitting the stop-loss loses at most risk_money. 0 = too small to trade."""
    dist = abs(entry - sl)
    if risk_money <= 0 or dist <= 0 or spec.tick_size <= 0 or spec.tick_value <= 0:
        return 0.0
    loss_per_lot = dist / spec.tick_size * spec.tick_value
    raw = risk_money / loss_per_lot
    lots = math.floor(raw / spec.volume_step + 1e-9) * spec.volume_step
    lots = min(lots, spec.volume_max)
    if lots < spec.volume_min:
        return 0.0
    return round(lots, _decimals(spec.volume_step))


def stop_and_target(side: str, entry: float, atr_value: float, spec: SymbolSpec, risk_cfg: dict) -> tuple[float, float]:
    dist = atr_value * risk_cfg["atr_stop_multiplier"]
    min_dist = (spec.stops_level + 1) * spec.point
    dist = max(dist, min_dist)
    tp_dist = dist * risk_cfg["reward_to_risk"]
    if side == "buy":
        sl, tp = entry - dist, entry + tp_dist
    else:
        sl, tp = entry + dist, entry - tp_dist
    return round(sl, spec.digits), round(tp, spec.digits)


def daily_loss_hit(start_balance: float, equity: float, max_daily_loss_pct: float) -> bool:
    return equity <= start_balance * (1 - max_daily_loss_pct / 100)


def can_open(symbol: str, open_symbols: list[str], trades_today: int, risk_cfg: dict) -> tuple[bool, str]:
    if len(open_symbols) >= risk_cfg["max_open_positions"]:
        return False, "max open positions reached"
    if symbol in open_symbols:
        return False, "already have a trade on this symbol"
    if trades_today >= risk_cfg["max_trades_per_symbol_per_day"]:
        return False, "max trades for this symbol today"
    return True, "ok"
