from __future__ import annotations

import pytest

from app.agents.strategy_intake import parse_strategy
from app.backtest.engine import run_backtest
from app.data.generator import generate_ohlcv
from app.factors.analysis import analyze_factors
from app.factors.indicators import build_signals
from app.llm.mock import MockProvider
from app.models.schemas import RISK_DISCLOSURE, StrategySpec
from app.reports.writer import build_report
from app.agents.research_planner import build_research_plan


DEMO_IDEA = "测试 BTC 15分钟趋势突破策略：EMA12 > EMA26，MACD line > MACD signal，突破20根K线高点，成交量大于20均量1.5倍，ATR14 高于50均值，固定止损 2%，固定止盈 6%，手续费 0.05%，滑点 0.03%。"


def test_sample_data_generation() -> None:
    df = generate_ohlcv(rows=300)
    assert len(df) == 300
    assert {"timestamp", "open", "high", "low", "close", "volume"}.issubset(df.columns)
    assert (df["high"] >= df["low"]).all()


def test_indicator_and_factor_analysis() -> None:
    df = build_signals(generate_ohlcv(rows=400))
    assert "ema12" in df
    assert "entry_signal" in df
    factors = analyze_factors(df)
    assert "momentum_12" in factors.ic


def test_backtest_metrics() -> None:
    df = build_signals(generate_ohlcv(rows=500))
    result = run_backtest(df)
    assert result.metrics.trade_count >= 0
    assert result.equity_curve
    assert result.drawdown_curve


@pytest.mark.asyncio
async def test_mock_provider_strategy_schema() -> None:
    strategy, response = await parse_strategy(MockProvider(), DEMO_IDEA)
    assert isinstance(strategy, StrategySpec)
    assert strategy.symbol == "BTCUSDT"
    assert response.prompt_tokens > 0


@pytest.mark.asyncio
async def test_report_generation_interface() -> None:
    provider = MockProvider()
    strategy, _ = await parse_strategy(provider, DEMO_IDEA)
    plan, _ = await build_research_plan(provider, strategy)
    df = build_signals(generate_ohlcv(rows=500))
    backtest = run_backtest(df)
    factors = analyze_factors(df)
    report = build_report(strategy, plan, backtest, factors)
    assert RISK_DISCLOSURE in report
    assert "关键指标" in report

