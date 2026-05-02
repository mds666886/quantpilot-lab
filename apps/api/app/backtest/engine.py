from __future__ import annotations

import pandas as pd

from ..models.schemas import BacktestConfig, BacktestResult, Trade
from .metrics import calculate_drawdown, calculate_metrics


def run_backtest(df: pd.DataFrame, config: BacktestConfig | None = None) -> BacktestResult:
    cfg = config or BacktestConfig()
    data = df.reset_index(drop=True).copy()
    warnings = [
        "研究型简化回测：不包含订单簿、撮合、流动性冲击和真实交易延迟。",
        "突破高点已使用 shift(1)，避免把当前 bar 高点作为入场条件。",
    ]
    cash = cfg.initial_cash
    position = 0
    entry_price = 0.0
    entry_i = 0
    entry_time = ""
    trades: list[Trade] = []
    equity_values: list[float] = []

    for i, row in data.iterrows():
        price = float(row["close"])
        timestamp = str(row["timestamp"])

        if position != 0:
            raw_return = (price / entry_price - 1) * position
            exit_reason = None
            if raw_return <= -cfg.stop_loss_pct:
                exit_reason = "stop_loss"
            elif raw_return >= cfg.take_profit_pct:
                exit_reason = "take_profit"
            elif bool(row.get("exit_signal", False)):
                exit_reason = "reverse_signal"
            elif i - entry_i >= cfg.max_holding_bars:
                exit_reason = "time_exit"

            if exit_reason:
                execution_price = price * (1 - cfg.slippage_rate * position)
                trade_return = (execution_price / entry_price - 1) * position - cfg.fee_rate
                cash *= 1 + trade_return * cfg.position_size
                trades.append(
                    Trade(
                        side="long" if position > 0 else "short",
                        entry_time=entry_time,
                        exit_time=timestamp,
                        entry_price=entry_price,
                        exit_price=execution_price,
                        return_pct=trade_return,
                        holding_bars=int(i - entry_i),
                        exit_reason=exit_reason,
                    )
                )
                position = 0

        if position == 0 and (bool(row.get("entry_signal", False)) or (cfg.allow_short and bool(row.get("short_signal", False)))):
            position = -1 if cfg.allow_short and bool(row.get("short_signal", False)) and not bool(row.get("entry_signal", False)) else 1
            entry_price = price * (1 + cfg.slippage_rate * position) * (1 + cfg.fee_rate)
            entry_i = int(i)
            entry_time = timestamp

        mark_to_market = cash
        if position != 0:
            unrealized = (price / entry_price - 1) * position
            mark_to_market = cash * (1 + unrealized * cfg.position_size)
        equity_values.append(mark_to_market)

    equity = pd.Series(equity_values, dtype=float)
    returns = equity.pct_change().fillna(0)
    drawdown = calculate_drawdown(equity)
    metrics = calculate_metrics(equity, returns, trades)
    equity_curve = [{"timestamp": str(t), "equity": float(v)} for t, v in zip(data["timestamp"], equity)]
    drawdown_curve = [{"timestamp": str(t), "drawdown": float(v)} for t, v in zip(data["timestamp"], drawdown)]
    return BacktestResult(metrics=metrics, equity_curve=equity_curve, drawdown_curve=drawdown_curve, trades=trades, warnings=warnings)
