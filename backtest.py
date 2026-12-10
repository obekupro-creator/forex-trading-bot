"""Backtest the EMA + RSI strategy on the bundled sample data.

Long-only demo for clarity: BUY opens a position, SELL (or stop-loss /
take-profit) closes it. Tracks equity after each day so max drawdown
can be reported. No spread or commission is charged in this demo.
"""

import csv
import json
from pathlib import Path

from risk import stop_loss, take_profit
from strategy import generate_signal

BASE_DIR = Path(__file__).resolve().parent


def load_prices(path):
    prices, dates = [], []
    with open(path, newline="") as f:
        for row in csv.DictReader(f):
            dates.append(row["date"])
            prices.append(float(row["close"]))
    return dates, prices


def run_backtest():
    with open(BASE_DIR / "config.json") as f:
        config = json.load(f)
    dates, prices = load_prices(BASE_DIR / "data" / "sample_eurusd.csv")
    capital = config["starting_capital"]
    position = 0.0  # units held
    entry = 0.0
    sl = tp = 0.0
    trades, wins = [], 0
    equity_curve = [capital]
    peak = capital
    max_drawdown = 0.0

    start = max(config["slow_ema_period"], config["rsi_period"] + 1)
    for i in range(start, len(prices)):
        price = prices[i]
        signal, _ = generate_signal(
            prices[: i + 1],
            fast_period=config["fast_ema_period"],
            slow_period=config["slow_ema_period"],
            rsi_period=config["rsi_period"],
        )
        if position == 0 and signal == "BUY":
            amount = capital * 0.10  # demo: deploy 10% of capital per trade
            position = amount / price
            capital -= amount
            entry = price
            sl = stop_loss(entry, "BUY", config["stop_loss_distance"])
            tp = take_profit(entry, "BUY", config["stop_loss_distance"],
                             config["reward_ratio"])
            trades.append(("BUY", dates[i], price))
        elif position > 0 and (signal == "SELL" or price <= sl or price >= tp):
            proceeds = position * price
            capital += proceeds
            if price > entry:
                wins += 1
            trades.append(("SELL", dates[i], price))
            position = 0.0
        equity = capital + position * price
        equity_curve.append(equity)
        peak = max(peak, equity)
        max_drawdown = min(max_drawdown, (equity / peak - 1) * 100)

    final_value = capital + position * prices[-1]
    completed = len([t for t in trades if t[0] == "SELL"])
    ret = (final_value / config["starting_capital"] - 1) * 100
    print(f"Backtest — {config['pair']}, {len(prices)} days of sample data")
    print(f"Trades: {len(trades)} ({completed} completed) | Wins: {wins} | "
          f"Win rate: {(wins / completed * 100) if completed else 0:.1f}%")
    print(f"Starting capital: ${config['starting_capital']:,.2f} | "
          f"Final value: ${final_value:,.2f} | Return: {ret:+.2f}%")
    print(f"Max drawdown: {max_drawdown:.2f}%")
    for action, date, price in trades:
        print(f"  {date}  {action:4}  {price:.5f}")
    print("\nNote: sample data only — not a prediction of real performance.")


if __name__ == "__main__":
    run_backtest()
