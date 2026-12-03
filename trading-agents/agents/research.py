"""Agent 2 (part 1) - Research.

Reads the trend on 1-hour candles and looks for a pullback entry on 15-minute
candles. Pure functions on price data, so it can be tested without MT5.

Rules (long; short is the mirror image):
  1. Trend (H1): EMA50 above EMA200 and last close above EMA50.
  2. Pullback (M15): price touched the EMA20 within the last few candles.
  3. Trigger (M15): last closed candle is green, closed back above EMA20,
     and RSI(14) is between 50 and 70 (momentum up, not overbought).
Stop-loss = 1.5 x ATR away, take-profit = 2 x the stop distance.
"""
from __future__ import annotations

from dataclasses import dataclass

import pandas as pd


def ema(s: pd.Series, n: int) -> pd.Series:
    return s.ewm(span=n, adjust=False).mean()


def rsi(close: pd.Series, n: int) -> pd.Series:
    delta = close.diff()
    gain = delta.clip(lower=0).ewm(alpha=1 / n, adjust=False).mean()
    loss = (-delta.clip(upper=0)).ewm(alpha=1 / n, adjust=False).mean()
    rs = gain / loss
    return 100 - 100 / (1 + rs)


def atr(df: pd.DataFrame, n: int) -> pd.Series:
    prev_close = df["close"].shift(1)
    tr = pd.concat(
        [df["high"] - df["low"], (df["high"] - prev_close).abs(), (df["low"] - prev_close).abs()], axis=1
    ).max(axis=1)
    return tr.ewm(alpha=1 / n, adjust=False).mean()


@dataclass
class Signal:
    side: str  # "buy" / "sell"
    atr: float
    bar_time: int  # time of the closed M15 candle that triggered it (avoids double entries)
    note: str


def analyse(trend_df: pd.DataFrame, entry_df: pd.DataFrame, cfg: dict) -> tuple[Signal | None, str]:
    """Return (signal or None, one-line research note)."""
    # use closed candles only: the last row from MT5 is the candle still forming
    trend = trend_df.iloc[:-1]
    entry = entry_df.iloc[:-1]
    need_trend = cfg["trend_ema_slow"] + 10
    need_entry = max(cfg["entry_ema"], cfg["rsi_period"], cfg["atr_period"]) * 3
    if len(trend) < need_trend or len(entry) < need_entry:
        return None, "not enough candle history"

    t_fast = ema(trend["close"], cfg["trend_ema_fast"]).iloc[-1]
    t_slow = ema(trend["close"], cfg["trend_ema_slow"]).iloc[-1]
    t_close = trend["close"].iloc[-1]
    if t_fast > t_slow and t_close > t_fast:
        trend_dir = "up"
    elif t_fast < t_slow and t_close < t_fast:
        trend_dir = "down"
    else:
        return None, "H1 trend unclear - no trade"

    e20 = ema(entry["close"], cfg["entry_ema"])
    r = rsi(entry["close"], cfg["rsi_period"])
    a = atr(entry, cfg["atr_period"])
    k = cfg["pullback_lookback_bars"]
    last = entry.iloc[-1]
    last_rsi = float(r.iloc[-1])
    last_atr = float(a.iloc[-1])
    bar_time = int(last["time"])
    note_base = f"H1 trend {trend_dir}, M15 RSI {last_rsi:.0f}, ATR {last_atr:.5g}"

    if trend_dir == "up":
        touched = (entry["low"].iloc[-k:] <= e20.iloc[-k:]).any()
        if touched and last["close"] > e20.iloc[-1] and last["close"] > last["open"] and 50 <= last_rsi <= 70:
            return Signal("buy", last_atr, bar_time, f"{note_base}: pullback to EMA20 bought"), note_base
    else:
        touched = (entry["high"].iloc[-k:] >= e20.iloc[-k:]).any()
        if touched and last["close"] < e20.iloc[-1] and last["close"] < last["open"] and 30 <= last_rsi <= 50:
            return Signal("sell", last_atr, bar_time, f"{note_base}: pullback to EMA20 sold"), note_base
    return None, f"{note_base}: waiting for pullback entry"
