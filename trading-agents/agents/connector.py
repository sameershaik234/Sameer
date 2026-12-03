"""Agent 1 - Connector.

Logs into the Trade W MT5 account, reads balance / prices / candles, and places or
closes orders. It is the only part that talks to the trading app.

Safety: it refuses to work on anything except a DEMO account.
"""
from __future__ import annotations

import re
import time

import pandas as pd

from .models import Account, OrderResult, Position, Quote, SymbolSpec


class DemoOnlyError(RuntimeError):
    pass


def _norm(name: str) -> str:
    return re.sub(r"[^a-z0-9]", "", name.lower())


class MT5Connector:
    def __init__(self, login: int, password: str, server: str, magic: int, terminal_path: str | None = None):
        import MetaTrader5 as mt5  # Windows-only package, imported here so tests run anywhere

        self.mt5 = mt5
        self.login = login
        self.password = password
        self.server = server
        self.magic = magic
        self.terminal_path = terminal_path or None
        self._resolved: dict[str, str] = {}

    # ---- connection -------------------------------------------------------
    def connect(self) -> Account:
        mt5 = self.mt5
        kwargs = dict(login=self.login, password=self.password, server=self.server, timeout=60_000)
        ok = mt5.initialize(self.terminal_path, **kwargs) if self.terminal_path else mt5.initialize(**kwargs)
        if not ok:
            raise ConnectionError(f"Could not log in to MT5: {mt5.last_error()}")
        acct = self.account()
        if not acct.is_demo:
            mt5.shutdown()
            raise DemoOnlyError(
                f"Account {acct.login} on {acct.server} is NOT a demo account. "
                "These agents only run on demo. Use your Trade W MT5 DEMO login."
            )
        return acct

    def shutdown(self) -> None:
        self.mt5.shutdown()

    def account(self) -> Account:
        info = self.mt5.account_info()
        if info is None:
            raise ConnectionError(f"Lost connection to MT5: {self.mt5.last_error()}")
        return Account(
            login=info.login,
            server=info.server,
            currency=info.currency,
            balance=info.balance,
            equity=info.equity,
            is_demo=info.trade_mode == self.mt5.ACCOUNT_TRADE_MODE_DEMO,
        )

    # ---- symbols & market data -------------------------------------------
    def resolve_symbol(self, wanted: str) -> str:
        """Map a name like 'NIFTY 50' to the broker's exact MT5 symbol name."""
        if wanted in self._resolved:
            return self._resolved[wanted]
        mt5 = self.mt5
        name = wanted if mt5.symbol_info(wanted) is not None else None
        if name is None:
            target = _norm(wanted)
            candidates = [s.name for s in (mt5.symbols_get() or [])]
            exact = [c for c in candidates if _norm(c) == target]
            partial = sorted((c for c in candidates if target in _norm(c)), key=len)
            name = (exact or partial or [None])[0]
        if name is None:
            raise LookupError(f"Symbol '{wanted}' not found on this MT5 server")
        if not mt5.symbol_select(name, True):
            raise LookupError(f"Could not add '{name}' to Market Watch: {mt5.last_error()}")
        self._resolved[wanted] = name
        return name

    def spec(self, symbol: str) -> SymbolSpec:
        s = self.mt5.symbol_info(symbol)
        return SymbolSpec(
            name=s.name,
            point=s.point,
            digits=s.digits,
            tick_size=s.trade_tick_size,
            tick_value=s.trade_tick_value,
            volume_min=s.volume_min,
            volume_max=s.volume_max,
            volume_step=s.volume_step,
            stops_level=s.trade_stops_level,
        )

    def quote(self, symbol: str) -> Quote | None:
        t = self.mt5.symbol_info_tick(symbol)
        if t is None:
            return None
        return Quote(bid=t.bid, ask=t.ask, time=float(t.time))

    def server_time(self, symbol: str) -> float | None:
        q = self.quote(symbol)
        return q.time if q else None

    def bars(self, symbol: str, timeframe: str, count: int) -> pd.DataFrame:
        tf = getattr(self.mt5, f"TIMEFRAME_{timeframe}")
        rates = self.mt5.copy_rates_from_pos(symbol, tf, 0, count)
        if rates is None or len(rates) == 0:
            return pd.DataFrame(columns=["time", "open", "high", "low", "close"])
        df = pd.DataFrame(rates)
        return df[["time", "open", "high", "low", "close"]]

    def market_is_open(self, symbol: str, max_tick_age_s: int = 180) -> bool:
        """True if the symbol is tradable and has ticked recently."""
        s = self.mt5.symbol_info(symbol)
        if s is None or s.trade_mode == self.mt5.SYMBOL_TRADE_MODE_DISABLED:
            return False
        q = self.quote(symbol)
        if q is None:
            return False
        # tick time is broker server time; compare against the newest tick across symbols
        latest = max((self.server_time(n) or 0) for n in self._resolved.values()) if self._resolved else q.time
        return latest - q.time <= max_tick_age_s

    # ---- positions & orders ----------------------------------------------
    def positions(self) -> list[Position]:
        out = []
        for p in self.mt5.positions_get() or []:
            if p.magic != self.magic:
                continue
            out.append(
                Position(
                    ticket=p.ticket,
                    symbol=p.symbol,
                    side="buy" if p.type == self.mt5.POSITION_TYPE_BUY else "sell",
                    volume=p.volume,
                    price_open=p.price_open,
                    sl=p.sl,
                    tp=p.tp,
                    profit=p.profit,
                )
            )
        return out

    def _filling(self, symbol: str) -> int:
        mode = self.mt5.symbol_info(symbol).filling_mode
        if mode & 1:
            return self.mt5.ORDER_FILLING_FOK
        if mode & 2:
            return self.mt5.ORDER_FILLING_IOC
        return self.mt5.ORDER_FILLING_RETURN

    def open_market(self, symbol: str, side: str, volume: float, sl: float, tp: float, comment: str) -> OrderResult:
        """Market order WITH stop-loss and take-profit attached. Never sent without both."""
        if not (sl > 0 and tp > 0):
            return OrderResult(False, None, None, "refused: order without stop-loss and take-profit")
        if not self.account().is_demo:
            raise DemoOnlyError("Account switched to real money - refusing to trade")
        mt5 = self.mt5
        q = self.quote(symbol)
        price = q.ask if side == "buy" else q.bid
        request = {
            "action": mt5.TRADE_ACTION_DEAL,
            "symbol": symbol,
            "volume": float(volume),
            "type": mt5.ORDER_TYPE_BUY if side == "buy" else mt5.ORDER_TYPE_SELL,
            "price": price,
            "sl": sl,
            "tp": tp,
            "deviation": 20,
            "magic": self.magic,
            "comment": comment[:31],
            "type_time": mt5.ORDER_TIME_GTC,
            "type_filling": self._filling(symbol),
        }
        res = mt5.order_send(request)
        if res is None:
            return OrderResult(False, None, None, f"order_send failed: {mt5.last_error()}")
        if res.retcode != mt5.TRADE_RETCODE_DONE:
            return OrderResult(False, None, None, f"rejected {res.retcode}: {res.comment}")
        return OrderResult(True, res.order, res.price, "filled")

    def close_position(self, pos: Position, comment: str = "agent close") -> OrderResult:
        mt5 = self.mt5
        q = self.quote(pos.symbol)
        closing_buy = pos.side == "sell"
        request = {
            "action": mt5.TRADE_ACTION_DEAL,
            "symbol": pos.symbol,
            "volume": pos.volume,
            "type": mt5.ORDER_TYPE_BUY if closing_buy else mt5.ORDER_TYPE_SELL,
            "position": pos.ticket,
            "price": q.ask if closing_buy else q.bid,
            "deviation": 20,
            "magic": self.magic,
            "comment": comment[:31],
            "type_time": mt5.ORDER_TIME_GTC,
            "type_filling": self._filling(pos.symbol),
        }
        for _ in range(3):
            res = mt5.order_send(request)
            if res is not None and res.retcode == mt5.TRADE_RETCODE_DONE:
                return OrderResult(True, pos.ticket, res.price, "closed")
            time.sleep(1)
        return OrderResult(False, pos.ticket, None, f"close failed: {mt5.last_error()}")
