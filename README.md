# Forex Trading Bot

A Python forex trading bot built around an **EMA crossover confirmed by RSI**, with explicit risk management: a stop-loss, a take-profit, and position sizing based on a fixed risk per trade. It runs in **paper-trading mode only by default**.

> ⚠️ **Disclaimer:** This is a demo / educational project, not financial advice. Forex trading uses leverage in real accounts and can lose more than the amount risked on a trade if risk is not controlled. Backtest results on sample data do not predict real performance.

## What it does

- Reads sample EUR/USD daily closing prices from `data/sample_eurusd.csv`
- Calculates fast and slow exponential moving averages (EMA)
- Calculates RSI (14-period)
- Generates BUY / SELL signals only when EMA trend and RSI agree
- Sizes each position from account balance and risk per trade (`risk.py`)
- Exits on stop-loss, take-profit, or an opposite signal
- Backtests the full strategy and prints win rate, return, and max drawdown

## Strategy, explained

1. **Trend — EMA crossover:** The fast EMA (12-day) above the slow EMA (26-day) means an uptrend; below it means a downtrend. EMAs react faster than simple moving averages because recent prices weigh more.
2. **Momentum filter — RSI:** Buys need RSI < 70 (not overbought); sells need RSI > 30 (not oversold).
3. **Risk management:** Every trade risks a fixed percentage of the account (default 1%). The stop-loss is set a fixed distance from entry; position size is calculated from that distance so a stopped-out trade loses about the planned amount, not an arbitrary amount.

## Tech stack

- Python 3.10+ (standard library only)
- CSV sample data, JSON config, `logging`

## Setup

```bash
git clone https://github.com/obekupro-creator/forex-trading-bot.git
cd forex-trading-bot
# No dependencies to install — standard library only.
python3 -m venv .venv && source .venv/bin/activate  # optional
```

## Usage

Run the bot in paper-trading mode on the sample data:

```bash
python3 main.py
```

Run the backtest:

```bash
python3 backtest.py
```

Sample backtest output:

```text
Backtest — EUR/USD, 60 days of sample data
Trades: 3 (1 completed) | Wins: 0 | Win rate: 0.0%
Starting capital: $10,000.00 | Final value: $9,999.57 | Return: -0.00%
Max drawdown: -0.06%
```

That near-zero result on 60 days of sample data is itself the point: a simple strategy on a short sample proves very little, which is why backtests need longer data, fees, and out-of-sample checks before anyone trusts them.

Adjust the pair, EMAs, RSI, risk per trade, stop-loss and take-profit in `config.json`. There is no broker connection and no place to put broker credentials — live trading is not implemented.

## Project structure

```text
forex-trading-bot/
├── main.py                  # Entry point — paper-trading loop, logging
├── strategy.py              # EMA crossover + RSI signal logic
├── risk.py                  # Position sizing, stop-loss / take-profit
├── backtest.py              # Backtest with drawdown on sample data
├── config.json              # Pair, capital, risk and strategy settings
├── data/
│   └── sample_eurusd.csv    # Sample EUR/USD daily closes (demo data)
├── requirements.txt
├── .gitignore
└── LICENSE
```

## Risks and limitations

- Sample data is illustrative, not live market data.
- Forex pairs can gap over weekends and around news events; stop-losses do not guarantee the exit price.
- Backtests ignore spread, commission, and slippage unless you add them.
- Test in paper mode before considering any real account.

## License

MIT — see [LICENSE](LICENSE).
