"""Agent 2 (part 2) - Trader + daily routine.

Every cycle (default: once a minute, during the session):
  1. New day  -> record the starting balance.
  2. Risk Guard: if today's loss hit the limit -> close everything, stop for the day.
  3. For each symbol: research it, and if there is a signal and the rules allow it,
     size the trade and place it WITH stop-loss and take-profit.
  4. At close_all time -> close every open trade (intraday) and write the daily report.
"""
from __future__ import annotations

import csv
import json
import logging
from datetime import datetime, time as dtime
from pathlib import Path

from . import research, risk

log = logging.getLogger("desk")

DAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]


def _t(hhmm: str) -> dtime:
    h, m = hhmm.split(":")
    return dtime(int(h), int(m))


class TradingDesk:
    def __init__(self, conn, cfg: dict, base_dir: Path):
        self.conn = conn
        self.cfg = cfg
        self.base = base_dir
        self.state_file = base_dir / "state" / "state.json"
        self.journal_file = base_dir / "journal" / "trades.csv"
        self.reports_dir = base_dir / "reports"
        for d in (self.state_file.parent, self.journal_file.parent, self.reports_dir):
            d.mkdir(parents=True, exist_ok=True)
        self.state = self._load_state()
        self.symbols = {}  # wanted name -> broker name
        for wanted in cfg["symbols"]:
            try:
                self.symbols[wanted] = conn.resolve_symbol(wanted)
                log.info("Symbol %s -> %s", wanted, self.symbols[wanted])
            except LookupError as e:
                log.warning("%s - skipping it", e)

    # ---- state -------------------------------------------------------------
    def _load_state(self) -> dict:
        if self.state_file.exists():
            return json.loads(self.state_file.read_text())
        return {}

    def _save_state(self) -> None:
        self.state_file.write_text(json.dumps(self.state, indent=2))

    def _new_day_if_needed(self, today: str) -> None:
        if self.state.get("date") == today:
            return
        acct = self.conn.account()
        self.state = {
            "date": today,
            "start_balance": acct.balance,
            "halted": False,
            "closed_for_day": False,
            "trades_today": {},
            "last_signal_bar": {},
            "notes": {},
        }
        self._save_state()
        log.info("New trading day %s, starting balance %.2f %s", today, acct.balance, acct.currency)

    # ---- one cycle -----------------------------------------------------------
    def cycle(self, now: datetime) -> str:
        """Run one check. `now` is local time in the configured timezone. Returns a status word."""
        sess = self.cfg["session"]
        if DAYS[now.weekday()] not in sess["days"]:
            return "weekend"
        today = now.date().isoformat()
        self._new_day_if_needed(today)
        t = now.time()

        if t >= _t(sess["close_all"]):
            if not self.state["closed_for_day"]:
                self.close_all("end of day")
                self.write_report(today)
                self.state["closed_for_day"] = True
                self._save_state()
            return "closed"
        if t < _t(sess["start"]):
            return "before-session"

        acct = self.conn.account()
        if self.state["halted"]:
            return "halted"
        if risk.daily_loss_hit(self.state["start_balance"], acct.equity, self.cfg["risk"]["max_daily_loss_pct"]):
            log.warning("Daily loss limit hit (equity %.2f) - closing all and stopping for today", acct.equity)
            self.close_all("daily loss limit")
            self.state["halted"] = True
            self._save_state()
            return "halted"
        if t >= _t(sess["stop_new_trades"]):
            return "no-new-trades"

        for wanted, sym in self.symbols.items():
            self._work_symbol(wanted, sym, acct)
        self._save_state()
        return "trading"

    def _work_symbol(self, wanted: str, sym: str, acct) -> None:
        sc = self.cfg["strategy"]
        if not self.conn.market_is_open(sym):
            self.state["notes"][wanted] = "market closed"
            return
        trend_df = self.conn.bars(sym, sc["trend_timeframe"], sc["trend_ema_slow"] * 3)
        entry_df = self.conn.bars(sym, sc["entry_timeframe"], 300)
        signal, note = research.analyse(trend_df, entry_df, sc)
        self.state["notes"][wanted] = note
        if signal is None:
            return
        if self.state["last_signal_bar"].get(sym) == signal.bar_time:
            return  # already acted on this candle
        self.state["last_signal_bar"][sym] = signal.bar_time

        open_syms = [p.symbol for p in self.conn.positions()]
        ok, why = risk.can_open(sym, open_syms, self.state["trades_today"].get(sym, 0), self.cfg["risk"])
        if not ok:
            log.info("%s signal %s skipped: %s", sym, signal.side, why)
            return

        spec = self.conn.spec(sym)
        q = self.conn.quote(sym)
        spread = q.ask - q.bid
        if spread > signal.atr * self.cfg["risk"]["max_spread_atr_fraction"]:
            log.info("%s skipped: spread %.5g too wide vs ATR %.5g", sym, spread, signal.atr)
            return
        entry = q.ask if signal.side == "buy" else q.bid
        sl, tp = risk.stop_and_target(signal.side, entry, signal.atr, spec, self.cfg["risk"])
        risk_money = acct.balance * self.cfg["risk"]["risk_per_trade_pct"] / 100
        lots = risk.lot_size(risk_money, entry, sl, spec)
        if lots <= 0:
            log.info("%s skipped: minimum lot would risk more than %.2f", sym, risk_money)
            return

        res = self.conn.open_market(sym, signal.side, lots, sl, tp, comment=f"agent {signal.side}")
        log.info("%s %s %.2f lots @ %s SL %s TP %s -> %s", sym, signal.side, lots, res.price, sl, tp, res.message)
        if res.ok:
            self.state["trades_today"][sym] = self.state["trades_today"].get(sym, 0) + 1
            self._journal(sym, signal.side, lots, res.price, sl, tp, res.ticket, signal.note)

    # ---- actions -------------------------------------------------------------
    def close_all(self, reason: str) -> None:
        for p in self.conn.positions():
            res = self.conn.close_position(p, comment=reason)
            log.info("Close %s #%s (%s): %s", p.symbol, p.ticket, reason, res.message)

    def _journal(self, sym, side, lots, price, sl, tp, ticket, note) -> None:
        new = not self.journal_file.exists()
        with self.journal_file.open("a", newline="") as f:
            w = csv.writer(f)
            if new:
                w.writerow(["time", "symbol", "side", "lots", "entry", "stop_loss", "take_profit", "ticket", "reason"])
            w.writerow([datetime.now().isoformat(timespec="seconds"), sym, side, lots, price, sl, tp, ticket, note])

    def write_report(self, today: str) -> Path:
        acct = self.conn.account()
        start = self.state["start_balance"]
        pnl = acct.balance - start
        pct = pnl / start * 100 if start else 0.0
        trades = []
        if self.journal_file.exists():
            with self.journal_file.open() as f:
                trades = [r for r in csv.DictReader(f) if r["time"].startswith(today)]
        lines = [
            f"# Daily report {today} (DEMO)",
            "",
            f"- Start balance: {start:,.2f} {acct.currency}",
            f"- End balance: {acct.balance:,.2f} {acct.currency}",
            f"- Result: {pnl:+,.2f} ({pct:+.2f}%)",
            f"- Trades opened: {len(trades)}",
            f"- Stopped by daily loss limit: {'YES' if self.state['halted'] else 'no'}",
            "",
            "## Trades",
            "",
        ]
        if trades:
            lines += ["| Time | Symbol | Side | Lots | Entry | Stop-loss | Take-profit | Reason |", "|---|---|---|---|---|---|---|---|"]
            for r in trades:
                lines.append(
                    f"| {r['time'][11:16]} | {r['symbol']} | {r['side']} | {r['lots']} | {r['entry']} | "
                    f"{r['stop_loss']} | {r['take_profit']} | {r['reason']} |"
                )
        else:
            lines.append("No trades today.")
        lines += ["", "## Last research notes", ""]
        lines += [f"- {k}: {v}" for k, v in self.state.get("notes", {}).items()] or ["- none"]
        path = self.reports_dir / f"{today}.md"
        path.write_text("\n".join(lines) + "\n")
        log.info("Daily report written: %s", path)
        return path
