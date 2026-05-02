from __future__ import annotations

import time
import uuid
from datetime import datetime, timezone
from typing import Any

from ..agents.research_planner import build_research_plan
from ..agents.strategy_intake import parse_strategy
from ..backtest.engine import run_backtest
from ..data.generator import generate_ohlcv
from ..db import save_model_log, save_research_task
from ..factors.analysis import analyze_factors
from ..factors.indicators import build_signals
from ..llm.base import LLMProvider, LLMResponse
from ..llm.provider_factory import get_provider, get_provider_status
from ..models.schemas import AgentTraceStep, BacktestConfig, ResearchRequest, ResearchResult
from ..reports.writer import write_report


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _trace_from_response(
    research_id: str,
    agent_name: str,
    response: LLMResponse,
    provider: LLMProvider,
    input_summary: str,
    output_summary: str,
    tool_calls: int = 1,
    retries: int = 0,
) -> AgentTraceStep:
    step = AgentTraceStep(
        id=str(uuid.uuid4()),
        agent_name=agent_name,
        status="success",
        input_summary=input_summary[:220],
        output_summary=output_summary[:260],
        tool_calls=tool_calls,
        prompt_tokens=response.prompt_tokens,
        completion_tokens=response.completion_tokens,
        total_tokens=response.prompt_tokens + response.completion_tokens,
        provider=provider.name,
        model=provider.model,
        mock_mode=provider.mock_mode,
        retries=retries,
        duration_ms=response.duration_ms,
    )
    save_model_log(
        {
            "id": step.id,
            "research_id": research_id,
            "agent_name": step.agent_name,
            "provider": step.provider,
            "model": step.model,
            "prompt_tokens": step.prompt_tokens,
            "completion_tokens": step.completion_tokens,
            "duration_ms": step.duration_ms,
            "status": step.status,
            "input_summary": step.input_summary,
            "output_summary": step.output_summary,
            "error": step.error,
            "created_at": _now(),
        }
    )
    return step


def _tool_trace(research_id: str, name: str, started: float, provider: LLMProvider, input_summary: str, output_summary: str, tool_calls: int) -> AgentTraceStep:
    prompt_tokens = provider.estimate_tokens(input_summary)
    completion_tokens = provider.estimate_tokens(output_summary)
    step = AgentTraceStep(
        id=str(uuid.uuid4()),
        agent_name=name,
        status="success",
        input_summary=input_summary[:220],
        output_summary=output_summary[:260],
        tool_calls=tool_calls,
        prompt_tokens=prompt_tokens,
        completion_tokens=completion_tokens,
        total_tokens=prompt_tokens + completion_tokens,
        provider=provider.name,
        model=provider.model,
        mock_mode=provider.mock_mode,
        retries=0,
        duration_ms=int((time.perf_counter() - started) * 1000),
    )
    save_model_log(
        {
            "id": step.id,
            "research_id": research_id,
            "agent_name": step.agent_name,
            "provider": step.provider,
            "model": step.model,
            "prompt_tokens": step.prompt_tokens,
            "completion_tokens": step.completion_tokens,
            "duration_ms": step.duration_ms,
            "status": step.status,
            "input_summary": step.input_summary,
            "output_summary": step.output_summary,
            "error": step.error,
            "created_at": _now(),
        }
    )
    return step


async def run_research(request: ResearchRequest) -> ResearchResult:
    research_id = str(uuid.uuid4())
    created_at = _now()
    provider = get_provider()
    trace: list[AgentTraceStep] = []

    strategy, strategy_resp = await parse_strategy(provider, request.idea)
    trace.append(_trace_from_response(research_id, "Strategy Intake Agent", strategy_resp, provider, request.idea, strategy.readable_explanation))

    plan, plan_resp = await build_research_plan(provider, strategy)
    trace.append(_trace_from_response(research_id, "Research Planner Agent", plan_resp, provider, strategy.model_dump_json(), " / ".join(plan.risk_checklist)))

    started = time.perf_counter()
    ohlcv = generate_ohlcv(strategy.symbol, rows=request.rows)
    signal_df = build_signals(ohlcv)
    trace.append(_tool_trace(research_id, "Data Layer + Indicator Engine", started, provider, f"生成 {strategy.symbol} OHLCV 和技术指标", f"{len(signal_df)} rows, columns={len(signal_df.columns)}", 2))

    started = time.perf_counter()
    backtest = run_backtest(signal_df, BacktestConfig())
    trace.append(_tool_trace(research_id, "Backtest Engine", started, provider, "entry_signal / exit_signal / fee / slippage / stop rules", f"trades={backtest.metrics.trade_count}, return={backtest.metrics.total_return:.2%}", 1))

    started = time.perf_counter()
    factors = analyze_factors(signal_df)
    trace.append(_tool_trace(research_id, "Factor Mining Lite", started, provider, "momentum, volatility, volume, breakout, RSI, MACD, ATR", f"IC factors={len(factors.ic)}", 1))

    report, report_resp = await write_report(provider, strategy, plan, backtest, factors)
    trace.append(_trace_from_response(research_id, "Report Writer Agent", report_resp, provider, "strategy + plan + metrics + factor analysis", report[:260]))

    result = ResearchResult(
        id=research_id,
        created_at=created_at,
        status="success",
        provider_status=get_provider_status(provider),
        strategy=strategy,
        plan=plan,
        backtest=backtest,
        factors=factors,
        market_data=[
            {
                "timestamp": str(row["timestamp"]),
                "open": float(row["open"]),
                "high": float(row["high"]),
                "low": float(row["low"]),
                "close": float(row["close"]),
                "volume": float(row["volume"]),
                "entry_signal": bool(row["entry_signal"]),
                "exit_signal": bool(row["exit_signal"]),
                "regime": str(row.get("regime", "")),
            }
            for _, row in signal_df.tail(420).iterrows()
        ],
        report_markdown=report,
        trace=trace,
    )
    save_research_task(research_id, created_at, "success", request.idea, result.model_dump())
    return result
