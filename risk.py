"""Risk management: position sizing, stop-loss and take-profit.

The core rule: risk a fixed amount per trade, and let the stop-loss
distance decide the position size — never the other way round.
"""


def position_size(account_balance, risk_pct, entry_price, stop_loss_price,
                  pip_value_per_unit=1.0):
    """Return the position size (units) for a trade.

    risk_amount = balance * risk_pct / 100
    size = risk_amount / (|entry - stop| * pip_value_per_unit)

    For this demo, prices are quoted directly (e.g. EUR/USD 1.0850),
    so pip_value_per_unit defaults to 1 and the size is in units of
    the base currency. Returns 0 when the stop distance is zero.
    """
    distance = abs(entry_price - stop_loss_price)
    if distance == 0:
        return 0.0
    risk_amount = account_balance * risk_pct / 100.0
    return risk_amount / (distance * pip_value_per_unit)


def stop_loss(entry_price, direction, distance):
    """Stop-loss price: below entry for a long, above entry for a short."""
    return entry_price - distance if direction == "BUY" else entry_price + distance


def take_profit(entry_price, direction, distance, reward_ratio=2.0):
    """Take-profit price, ``reward_ratio`` times the risk distance away."""
    if direction == "BUY":
        return entry_price + distance * reward_ratio
    return entry_price - distance * reward_ratio
