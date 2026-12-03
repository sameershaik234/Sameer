"""Start the trading agents (DEMO only).

    python run.py           # run the daily routine, checking every poll_seconds
    python run.py --check   # log in, show account + symbols + research notes, place NO orders
    python run.py --stop-at 17:40   # run the routine but exit at 17:40 (used by GitHub Actions)
"""
from __future__ import annotations

import argparse
import logging
import os
import sys
import time
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

import yaml
from dotenv import load_dotenv

from agents.connector import DemoOnlyError, MT5Connector
from agents.desk import TradingDesk
from agents import research

BASE = Path(__file__).resolve().parent


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true", help="connect and research only, no orders")
    ap.add_argument("--stop-at", help="HH:MM local time to exit (open trades keep their SL/TP)")
    args = ap.parse_args()

    (BASE / "logs").mkdir(exist_ok=True)
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
        handlers=[logging.StreamHandler(sys.stdout), logging.FileHandler(BASE / "logs" / "agents.log", encoding="utf-8")],
    )
    log = logging.getLogger("run")

    load_dotenv(BASE / ".env")
    missing = [k for k in ("MT5_LOGIN", "MT5_PASSWORD", "MT5_SERVER") if not os.getenv(k)]
    if missing:
        log.error("Missing in .env: %s (copy .env.example to .env and fill it in)", ", ".join(missing))
        return 1
    cfg = yaml.safe_load((BASE / "config.yaml").read_text(encoding="utf-8"))
    tz = ZoneInfo(cfg["timezone"])

    conn = MT5Connector(
        login=int(os.environ["MT5_LOGIN"]),
        password=os.environ["MT5_PASSWORD"],
        server=os.environ["MT5_SERVER"],
        magic=cfg["magic_number"],
        terminal_path=os.getenv("MT5_TERMINAL_PATH"),
    )
    try:
        acct = conn.connect()
    except DemoOnlyError as e:
        log.error("%s", e)
        return 2
    except ConnectionError as e:
        log.error("%s", e)
        return 1
    log.info("Agent 1 connected: account %s on %s, balance %.2f %s (DEMO)", acct.login, acct.server, acct.balance, acct.currency)

    desk = TradingDesk(conn, cfg, BASE)

    if args.check:
        sc = cfg["strategy"]
        lines = [f"## Connection check (DEMO)", "", f"- Balance: {acct.balance:,.2f} {acct.currency}", ""]
        for wanted, sym in desk.symbols.items():
            open_ = conn.market_is_open(sym)
            _, note = research.analyse(
                conn.bars(sym, sc["trend_timeframe"], sc["trend_ema_slow"] * 3), conn.bars(sym, sc["entry_timeframe"], 300), sc
            )
            log.info("%s (%s): market %s | %s", wanted, sym, "open" if open_ else "closed", note)
            lines.append(f"- **{wanted}** ({sym}): market {'open' if open_ else 'closed'} - {note}")
        _summary("\n".join(lines))
        conn.shutdown()
        return 0

    stop_at = None
    if args.stop_at:
        h, m = args.stop_at.split(":")
        stop_at = (int(h), int(m))

    log.info("Daily routine started. Press Ctrl+C to stop.")
    last_status = None
    try:
        while True:
            try:
                status = desk.cycle(datetime.now(tz))
            except ConnectionError as e:
                log.warning("Connection problem: %s - reconnecting", e)
                time.sleep(10)
                conn.connect()
                continue
            if status != last_status:
                log.info("Status: %s", status)
                last_status = status
            now = datetime.now(tz)
            if stop_at and status in ("closed", "weekend"):
                log.info("Trading day finished - exiting.")
                break
            if stop_at and (now.hour, now.minute) >= stop_at:
                log.info("Reached stop time %02d:%02d - exiting. Open trades keep their SL/TP.", *stop_at)
                break
            time.sleep(cfg["poll_seconds"])
    except KeyboardInterrupt:
        log.info("Stopped by you. Open trades keep their stop-loss and take-profit in MT5.")
    except DemoOnlyError as e:
        log.error("%s", e)
        return 2
    finally:
        _summary(_run_summary(desk, datetime.now(tz).date().isoformat()))
        conn.shutdown()
    return 0


def _run_summary(desk, today: str) -> str:
    report = BASE / "reports" / f"{today}.md"
    if report.exists():
        return report.read_text(encoding="utf-8")
    notes = desk.state.get("notes", {})
    trades = desk.state.get("trades_today", {})
    lines = [f"## Trading agents run {today} (DEMO)", "", f"- Trades opened today: {sum(trades.values()) if trades else 0}"]
    lines += [f"- {k}: {v}" for k, v in notes.items()]
    return "\n".join(lines)


def _summary(text: str) -> None:
    """Show text on the GitHub Actions run page (no-op on a PC)."""
    path = os.getenv("GITHUB_STEP_SUMMARY")
    if path:
        with open(path, "a", encoding="utf-8") as f:
            f.write(text + "\n")


if __name__ == "__main__":
    sys.exit(main())
