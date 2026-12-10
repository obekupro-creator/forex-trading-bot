"""EMA crossover + RSI strategy for forex.

Trend: fast EMA above slow EMA = uptrend, below = downtrend.
Filter: RSI above 70 blocks buys (overbought), below 30 blocks sells
(oversold). Pure logic -- no broker, no network, no live orders.
"""


def compute_ema(prices, period):
    """Return the latest EMA value, or None with too little data."""
    if len(prices) < period:
        return None
    multiplier = 2 / (period + 1)
    ema = sum(prices[:period]) / period  # seed with the first SMA
    for price in prices[period:]:
        ema = (price - ema) * multiplier + ema
    return ema


def compute_rsi(prices, period=14):
    """Return RSI (0-100), or None with too little data."""
    if len(prices) < period + 1:
        return None
    gains = [max(prices[i] - prices[i - 1], 0.0) for i in range(-period, 0)]
    losses = [max(prices[i - 1] - prices[i], 0.0) for i in range(-period, 0)]
    avg_gain = sum(gains) / period
    avg_loss = sum(losses) / period
    if avg_loss == 0:
        return 100.0
    return 100.0 - (100.0 / (1.0 + avg_gain / avg_loss))


def generate_signal(prices, fast_period=12, slow_period=26, rsi_period=14):
    """Return (signal, detail); signal is BUY, SELL or HOLD."""
    fast = compute_ema(prices, fast_period)
    slow = compute_ema(prices, slow_period)
    rsi = compute_rsi(prices, rsi_period)
    if fast is None or slow is None or rsi is None:
        return "HOLD", {"reason": "not enough data yet", "fast_ema": fast,
                        "slow_ema": slow, "rsi": rsi}
    detail = {"fast_ema": round(fast, 5), "slow_ema": round(slow, 5),
              "rsi": round(rsi, 2)}
    if fast > slow and rsi < 70:
        detail["reason"] = "fast EMA above slow EMA and RSI not overbought"
        return "BUY", detail
    if fast < slow and rsi > 30:
        detail["reason"] = "fast EMA below slow EMA and RSI not oversold"
        return "SELL", detail
    detail["reason"] = "no clear trend, or RSI blocks the trade"
    return "HOLD", detail
