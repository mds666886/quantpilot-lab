from __future__ import annotations

import numpy as np
import pandas as pd

from ..models.schemas import BacktestMetrics, Trade


def calculate_drawdown(equity: pd.Series) -> pd.Series:
    peak = equity.cummax()
    return equity / peak - 1


def calculate_metrics(equity: pd.Series, returns: pd.Series, trades: list[Trade], bars_per_year: int = 365 * 24 * 4) -> BacktestMetrics:
    total_return = float(equity.iloc[-1] / equity.iloc[0] - 1)
    periods = max(len(equity), 1)
    annualized_return = float((1 + total_return) ** (bars_per_year / periods) - 1) if total_return > -1 else -1.0
    drawdown = calculate_drawdown(equity)
    max_drawdown = float(drawdown.min())
    mean_ret = returns.mean()
    std_ret = returns.std(ddof=0)
    downside = returns[returns < 0].std(ddof=0)
    sharpe = float((mean_ret / std_ret) * np.sqrt(bars_per_year)) if std_ret and std_ret > 0 else 0.0
    sortino = float((mean_ret / downside) * np.sqrt(bars_per_year)) if downside and downside > 0 else 0.0
    trade_returns = np.array([t.return_pct for t in trades], dtype=float)
    wins = trade_returns[trade_returns > 0]
    losses = trade_returns[trade_returns < 0]
    profit_factor = float(wins.sum() / abs(losses.sum())) if losses.size and abs(losses.sum()) > 0 else float(wins.sum() > 0)
    return BacktestMetrics(
        total_return=total_return,
        annualized_return=annualized_return,
        max_drawdown=max_drawdown,
        sharpe=sharpe,
        sortino=sortino,
        win_rate=float((trade_returns > 0).mean()) if trade_returns.size else 0.0,
        profit_factor=profit_factor,
        avg_trade_return=float(trade_returns.mean()) if trade_returns.size else 0.0,
        trade_count=int(trade_returns.size),
        exposure_time=float((returns != 0).mean()),
        avg_holding_bars=float(np.mean([t.holding_bars for t in trades])) if trades else 0.0,
        best_trade=float(trade_returns.max()) if trade_returns.size else 0.0,
        worst_trade=float(trade_returns.min()) if trade_returns.size else 0.0,
    )

