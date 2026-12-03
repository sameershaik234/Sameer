import sys
import types
from datetime import datetime
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from agents import research, risk  # noqa: E402
from agents.desk import TradingDesk  # noqa: E402
from agents.models import Account, OrderResult, Position, Quote, SymbolSpec  # noqa: E402

CFG = yaml.safe_load((ROOT / "config.yaml").read_text())
GOLD = SymbolSpec("XAUUSD", point=0.01, digits=2, tick_size=0.01, tick_value=1.0,  # 1 lot = 100 oz
                  volume_min=0.01, volume_max=50, volume_step=0.01, stops_level=10)


# ---------------------------------------------------------------- risk rules
def test_lot_size_caps_loss_at_risk_amount():
    lots = risk.lot_size(100, entry=3650.0, sl=3640.0, spec=GOLD)  # $10 stop
    loss = abs(3650 - 3640) / GOLD.tick_size * GOLD.tick_value * lots
    assert lots == 0.1 and loss <= 100


def test_lot_size_zero_when_min_lot_too_risky():
    assert risk.lot_size(0.5, entry=3650.0, sl=3600.0, spec=GOLD) == 0.0


def test_stop_and_target_buy_and_sell():
    sl, tp = risk.stop_and_target("buy", 3650.0, 4.0, GOLD, CFG["risk"])
    assert sl == 3644.0 and tp == 3662.0
    sl, tp = risk.stop_and_target("sell", 3650.0, 4.0, GOLD, CFG["risk"])
    assert sl == 3656.0 and tp == 3638.0


def test_stop_respects_broker_minimum_distance():
    sl, _ = risk.stop_and_target("buy", 3650.0, 0.001, GOLD, CFG["risk"])
    assert 3650.0 - sl >= GOLD.stops_level * GOLD.point


def test_daily_loss_and_position_limits():
    assert risk.daily_loss_hit(10_000, 9_700, 3.0)
    assert not risk.daily_loss_hit(10_000, 9_701, 3.0)
    assert not risk.can_open("A", ["B", "C"], 0, CFG["risk"])[0]
    assert not risk.can_open("A", ["A"], 0, CFG["risk"])[0]
    assert not risk.can_open("A", [], 2, CFG["risk"])[0]
    assert risk.can_open("A", ["B"], 1, CFG["risk"])[0]


# ---------------------------------------------------------------- research
def _bars(close, step):
    close = np.asarray(close, dtype=float)
    open_ = np.r_[close[0], close[:-1]]
    hi = np.maximum(open_, close) + 0.3
    lo = np.minimum(open_, close) - 0.3
    t = np.arange(len(close)) * step
    return pd.DataFrame({"time": t, "open": open_, "high": hi, "low": lo, "close": close})


def test_research_only_buys_in_uptrend_and_sells_in_downtrend():
    rng = np.random.default_rng(7)
    sc = CFG["strategy"]
    for drift, allowed in ((0.4, "buy"), (-0.4, "sell")):
        h1 = _bars(3000 + np.cumsum(np.full(700, drift)), 3600)
        m15_close = 3000 + np.cumsum(drift / 4 + rng.normal(0, 1.5, 3000))
        m15 = _bars(m15_close, 900)
        sides = set()
        for end in range(300, 3000, 7):
            sig, _ = research.analyse(h1, m15.iloc[end - 300:end], sc)
            if sig:
                sides.add(sig.side)
                assert sig.atr > 0
        assert sides == {allowed}, f"drift {drift}: got {sides}"


def test_research_no_trade_without_history():
    sig, note = research.analyse(_bars([1, 2, 3], 3600), _bars([1, 2, 3], 900), CFG["strategy"])
    assert sig is None and "history" in note


# ---------------------------------------------------------------- daily routine
class FakeConn:
    def __init__(self):
        self.balance = 10_000.0
        self.equity = 10_000.0
        self.open: list[Position] = []
        self.orders = []

    def resolve_symbol(self, wanted):
        if wanted == "NIFTY 50":
            return "NIFTY50"
        return wanted

    def account(self):
        return Account(1, "TradeW-Demo", "USD", self.balance, self.equity, True)

    def market_is_open(self, sym):
        return True

    def bars(self, sym, tf, n):
        return pd.DataFrame()

    def spec(self, sym):
        return GOLD

    def quote(self, sym):
        return Quote(bid=3649.8, ask=3650.0, time=0)

    def positions(self):
        return list(self.open)

    def open_market(self, sym, side, lots, sl, tp, comment):
        self.orders.append(dict(sym=sym, side=side, lots=lots, sl=sl, tp=tp))
        self.open.append(Position(len(self.orders), sym, side, lots, 3650.0, sl, tp, 0.0))
        return OrderResult(True, len(self.orders), 3650.0, "filled")

    def close_position(self, p, comment=""):
        self.open = [x for x in self.open if x.ticket != p.ticket]
        return OrderResult(True, p.ticket, 3650.0, "closed")


@pytest.fixture
def desk(tmp_path, monkeypatch):
    sig = research.Signal("buy", atr=4.0, bar_time=111, note="test signal")
    monkeypatch.setattr(research, "analyse", lambda *a, **k: (sig, "note"))
    return TradingDesk(FakeConn(), CFG, tmp_path)


def at(hh, mm, day=3):  # 2026-12-03 is a Thursday
    return datetime(2026, 12, day, hh, mm)


def test_places_orders_with_stop_loss_and_take_profit(desk):
    assert desk.cycle(at(14, 0)) == "trading"
    orders = desk.conn.orders
    assert [o["sym"] for o in orders] == ["XAUUSD", "NIFTY50"]
    for o in orders:
        assert o["sl"] < 3650.0 < o["tp"]
        # 1% of 10k = 100 max risk
        assert (3650.0 - o["sl"]) / GOLD.tick_size * GOLD.tick_value * o["lots"] <= 100


def test_same_candle_not_traded_twice_and_limits_hold(desk):
    desk.cycle(at(14, 0))
    desk.cycle(at(14, 1))
    assert len(desk.conn.orders) == 2  # max 2 open positions, same signal bar ignored


def test_no_trades_outside_session_or_weekend(desk):
    assert desk.cycle(at(10, 0)) == "before-session"
    assert desk.cycle(at(21, 10)) == "no-new-trades"
    assert desk.cycle(datetime(2026, 12, 5, 14, 0)) == "weekend"
    assert desk.conn.orders == []


def test_daily_loss_limit_closes_everything_and_halts(desk):
    desk.cycle(at(14, 0))
    desk.conn.equity = 9_650
    assert desk.cycle(at(14, 30)) == "halted"
    assert desk.conn.open == []
    assert desk.cycle(at(15, 0)) == "halted"
    assert len(desk.conn.orders) == 2


def test_end_of_day_closes_all_and_writes_report(desk, tmp_path):
    desk.cycle(at(14, 0))
    desk.conn.balance = 10_120
    assert desk.cycle(at(21, 30)) == "closed"
    assert desk.conn.open == []
    report = (tmp_path / "reports" / "2026-12-03.md").read_text()
    assert "+120.00" in report and "Trades opened: 2" in report


def test_new_day_resets_counters(desk):
    desk.cycle(at(14, 0))
    desk.cycle(at(21, 30))
    desk.cycle(at(14, 0, day=4))
    assert desk.state["date"] == "2026-12-04" and len(desk.conn.orders) == 4


# ---------------------------------------------------------------- connector safety
def _fake_mt5(trade_mode):
    m = types.SimpleNamespace(
        ACCOUNT_TRADE_MODE_DEMO=0,
        initialize=lambda *a, **k: True,
        shutdown=lambda: None,
        last_error=lambda: (0, ""),
        account_info=lambda: types.SimpleNamespace(login=1, server="S", currency="USD",
                                                   balance=1.0, equity=1.0, trade_mode=trade_mode),
    )
    return m


def test_connector_refuses_real_money_account(monkeypatch):
    from agents import connector
    monkeypatch.setitem(sys.modules, "MetaTrader5", _fake_mt5(trade_mode=2))  # 2 = real
    c = connector.MT5Connector(1, "x", "S", magic=1)
    with pytest.raises(connector.DemoOnlyError):
        c.connect()
    monkeypatch.setitem(sys.modules, "MetaTrader5", _fake_mt5(trade_mode=0))
    assert connector.MT5Connector(1, "x", "S", magic=1).connect().is_demo


def test_connector_refuses_order_without_stops(monkeypatch):
    from agents import connector
    monkeypatch.setitem(sys.modules, "MetaTrader5", _fake_mt5(trade_mode=0))
    c = connector.MT5Connector(1, "x", "S", magic=1)
    assert not c.open_market("XAUUSD", "buy", 0.01, sl=0, tp=3700, comment="x").ok
