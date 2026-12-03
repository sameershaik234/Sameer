# Trading Agents (Trade W MT5 DEMO)

Two agents that trade your **Trade W demo account** automatically every weekday.

| Agent | Job |
|---|---|
| **Agent 1 – Connector** (`agents/connector.py`) | Logs into your Trade W MT5 demo account, reads balance, prices and candles, sends and closes orders. **Refuses to run on a real-money account.** |
| **Agent 2 – Research + Trader** (`agents/research.py`, `agents/desk.py`) | Researches each symbol, decides buy / sell / wait, sizes the trade, and places it **with stop-loss and take-profit attached**. Runs the daily routine and writes a daily report. |
| **Risk Guard** (`agents/risk.py`) | Rules every trade must pass: max loss per trade, max loss per day, max open trades. |

> ⚠️ Demo money only. This is for testing whether the strategy works. Do not
> connect real money to Trade W (offshore broker, not SEBI/RBI authorised).

## How it trades (default settings)

- **Symbols:** XAUUSD (gold) and NIFTY 50.
- **Research:** reads the trend on 1-hour candles (EMA 50 vs EMA 200). Only buys in an uptrend and only sells in a downtrend.
- **Entry:** on 15-minute candles, waits for price to dip back to the EMA 20, then enters when a candle closes back in the trend direction with RSI confirming.
- **Stop-loss:** 1.5 × ATR (the average candle size) from the entry.
- **Take-profit:** 2 × the stop-loss distance, so each win is twice the size of each loss.
- **Position size:** chosen so that hitting the stop-loss loses at most **1%** of the balance.

**Daily routine (India time, Mon–Fri):**

| Time | What happens |
|---|---|
| 13:30 | Agents start checking the market every minute |
| any time | If the day's loss reaches **3%**: close everything, stop until tomorrow |
| 21:00 | No new trades |
| 21:30 | Close every open trade (intraday) and write `reports/<date>.md` |

**Limits:** at most 2 open trades at once, 1 trade per symbol at a time, and 2 trades per symbol per day.

Change any of these in **`config.yaml`**.

## Setup without a PC: GitHub Actions (phone only)

The agents run on GitHub's free Windows computers, Mon–Fri, in two runs: 13:25–17:40 and 17:25–21:45 IST. Open trades keep their stop-loss and take-profit between runs.

1. **Get the MT5 demo login.** In the Trade W app, go to **Account → MT4/MT5 Trading → Activate**, pick **MT5** and **Demo**. Note the login number, password and server name.
2. **Add 3 secrets on GitHub.** Open github.com/sameershaik234/Sameer in your phone browser (use "Desktop site" if menus are hidden). Go to **Settings → Secrets and variables → Actions → New repository secret** and add:
   - `MT5_LOGIN`: your demo login number
   - `MT5_PASSWORD`: your demo password
   - `MT5_SERVER`: the server name exactly as Trade W shows it

   Secrets are encrypted and hidden from logs. Never paste them in chat.
3. **Test the connection (no orders).** Go to **Actions → trading-agents → Run workflow**, choose mode `check`, and press **Run**. After about 5 minutes, open the run. The summary shows your demo balance and a research note for each symbol.
4. If the check works, the agents run automatically every weekday from then on.
   - Daily reports are saved in `trading-agents/reports/`.
   - The trade list is in `trading-agents/journal/trades.csv`.
   - To pause, go to **Actions → trading-agents → ⋯ → Disable workflow**.

> Note: your repo is public, so the reports and trade list are public too. They contain
> demo trades and balances, not your login or password.

## Setup on a Windows PC (alternative)

You need a **Windows PC or laptop**. The MetaTrader 5 Python connection only works on Windows.

1. **Get the MT5 demo login.** In the Trade W app, go to **Account → MT4/MT5 Trading → Activate**, pick **MT5** and **Demo**. Note the **login number**, **password** and **server name**.
2. **Install MetaTrader 5** on the PC from metatrader5.com. Open it and log in with that demo login to check it works. In MT5, go to **Tools → Options → Expert Advisors** and tick **Allow algorithmic trading**.
3. **Install Python 3.11 or newer** from python.org. During install, tick **"Add python.exe to PATH"**.
4. **Download this folder.** On GitHub, open the repo, click **Code → Download ZIP**, unzip it, and open the `trading-agents` folder.
5. **Add your login.** Copy `.env.example` to a new file named `.env` and fill in `MT5_LOGIN`, `MT5_PASSWORD` and `MT5_SERVER`.
   - `.env` stays on your PC only. Never upload it or send it to anyone.
6. **Test (no orders).** Open a Command Prompt in the folder and run:
   ```
   run_agents.bat --check
   ```
   The first run installs the needed packages. You should see your demo balance and a research note for each symbol.
7. **Start trading (demo).** Double-click **`run_agents.bat`** and leave the window open.
   - The MT5 app must stay open and the PC must stay awake (Settings → Power → Sleep: Never).
   - To start automatically each weekday, use Windows **Task Scheduler**: create a task that runs `run_agents.bat` at 13:25 Monday–Friday.

## Where to see results

- `reports/2026-12-03.md`: the daily report (start/end balance, profit or loss, trades, research notes).
- `journal/trades.csv`: every trade with entry, stop-loss, take-profit and the reason it was taken.
- `logs/agents.log`: everything the agents did, minute by minute.
- Trades also appear in the Trade W app under **Trade → Position / Closed** (DEMO account).

## Stopping

Press **Ctrl+C** in the window, or close it. Open trades keep their stop-loss and take-profit inside MT5, so they stay protected.

## Before ever thinking about real money

Run it on demo for at least 2–4 weeks (20+ trades). Then look at the reports: is the total positive, and is the biggest losing day acceptable to you?

Even if it is, move to a **SEBI-registered Indian broker** (Zerodha, Upstox, Angel One, Dhan) instead of Trade W. The research and risk parts can be reused; only Agent 1 (the Connector) changes.

## For developers

Run the tests on any OS: `pip install pandas pyyaml pytest && python -m pytest tests`. They use a fake MT5 account.
