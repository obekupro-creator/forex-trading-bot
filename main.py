"""Paper-trading entry point for the forex trading bot.

Reads sample EUR/USD data, asks the strategy for a signal, sizes the
position with risk.py, and logs what it *would* do. No broker
connection, no live orders.
"""

import csv
import json
import logging
from pathlib import Path

from risk import position_size, stop_loss, take_profit
from strategy import generate_signal

BASE_DIR = Path(__file__).resolve().parent

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    handlers=[
        logging.FileHandler(BASE_DIR / "paper_trades.log"),
        logging.StreamHandler(),
    ],
)
logger = logging.getLogger("forex-trading-bot")


def load_config():
    with open(BASE_DIR / "config.json") as f:
        return json.load(f)


def load_prices(path):
    prices, dates = [], []
    with open(path, newline="") as f:
        for row in csv.DictReader(f):
            dates.append(row["date"])
            prices.append(float(row["close"]))
    return dates, prices


def main():
    config = load_config()
    dates, prices = load_prices(BASE_DIR / "data" / "sample_eurusd.csv")
    logger.info("Paper-trading mode | pair=%s | capital=$%.2f",
                config["pair"], config["starting_capital"])
    signal, detail = generate_signal(
        prices,
        fast_period=config["fast_ema_period"],
        slow_period=config["slow_ema_period"],
        rsi_period=config["rsi_period"],
    )
    entry = prices[-1]
    print(f"\nLatest {config['pair']} ({dates[-1]}): {entry:.5f}")
    print(f"Signal: {signal} — {detail['reason']} | {detail}")
    if signal in ("BUY", "SELL"):
        sl = stop_loss(entry, signal, config["stop_loss_distance"])
        tp = take_profit(entry, signal, config["stop_loss_distance"],
                         config["reward_ratio"])
        size = position_size(config["starting_capital"],
                             config["risk_per_trade_pct"], entry, sl)
        logger.info("PAPER TRADE: would %s %.0f units at %.5f, stop %.5f, "
                    "take-profit %.5f (no real order placed).",
                    signal, size, entry, sl, tp)
        print(f"Would {signal} {size:,.0f} units at {entry:.5f} | "
              f"stop-loss {sl:.5f} | take-profit {tp:.5f}")
    else:
        logger.info("PAPER TRADE: holding — no action.")


if __name__ == "__main__":
    main()
