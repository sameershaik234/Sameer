"""Plain data types shared by the agents (no MetaTrader dependency)."""
from __future__ import annotations

from dataclasses import dataclass


@dataclass
class SymbolSpec:
    name: str
    point: float
    digits: int
    tick_size: float
    tick_value: float  # value of one tick move for 1 lot, in account currency
    volume_min: float
    volume_max: float
    volume_step: float
    stops_level: int  # minimum stop distance in points


@dataclass
class Quote:
    bid: float
    ask: float
    time: float  # unix seconds of the last tick


@dataclass
class Position:
    ticket: int
    symbol: str
    side: str  # "buy" or "sell"
    volume: float
    price_open: float
    sl: float
    tp: float
    profit: float


@dataclass
class Account:
    login: int
    server: str
    currency: str
    balance: float
    equity: float
    is_demo: bool


@dataclass
class OrderResult:
    ok: bool
    ticket: int | None
    price: float | None
    message: str
