from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, Field


RISK_DISCLOSURE = "本项目仅用于研究、教学和沙盒实验，不构成任何投资建议。回测结果不代表未来收益，样例数据不代表真实市场表现。"


class ResearchRequest(BaseModel):
    idea: str = Field(..., min_length=8)
    symbol: str = "BTCUSDT"
    rows: int = Field(1200, ge=200, le=10000)


class Rule(BaseModel):
    name: str
    expression: str
    description: str


class StrategySpec(BaseModel):
    original_idea: str
    market: str
    symbol: str
    timeframe: str
    entry_rules: list[Rule]
    exit_rules: list[Rule]
    risk_rules: list[Rule]
    assumptions: list[str]
    missing_parameters: list[str]
    backtest_range: str
    data_requirements: list[str]
    potential_bias: list[str]
    research_questions: list[str]
    readable_explanation: str


class ResearchPlan(BaseModel):
    data_plan: list[str]
    indicator_plan: list[str]
    backtest_plan: list[str]
    risk_checklist: list[str]
    report_outline: list[str]
    next_experiments: list[str]


class BacktestConfig(BaseModel):
    initial_cash: float = 100000.0
    fee_rate: float = 0.0005
    slippage_rate: float = 0.0003
    position_size: float = 1.0
    allow_short: bool = False
    stop_loss_pct: float = 0.02
    take_profit_pct: float = 0.06
    max_holding_bars: int = 96


class Trade(BaseModel):
    side: Literal["long", "short"]
    entry_time: str
    exit_time: str
    entry_price: float
    exit_price: float
    return_pct: float
    holding_bars: int
    exit_reason: str


class BacktestMetrics(BaseModel):
    total_return: float
    annualized_return: float
    max_drawdown: float
    sharpe: float
    sortino: float
    win_rate: float
    profit_factor: float
    avg_trade_return: float
    trade_count: int
    exposure_time: float
    avg_holding_bars: float
    best_trade: float
    worst_trade: float


class BacktestResult(BaseModel):
    metrics: BacktestMetrics
    equity_curve: list[dict[str, Any]]
    drawdown_curve: list[dict[str, Any]]
    trades: list[Trade]
    warnings: list[str]


class FactorAnalysis(BaseModel):
    ic: dict[str, float]
    layered_returns: dict[str, list[dict[str, float | str]]]
    correlation: list[dict[str, float | str]]
    stability_notes: list[str]


class AgentTraceStep(BaseModel):
    id: str
    agent_name: str
    status: Literal["pending", "running", "success", "failed"]
    input_summary: str
    output_summary: str
    tool_calls: int
    prompt_tokens: int
    completion_tokens: int
    total_tokens: int
    provider: str
    model: str
    mock_mode: bool
    retries: int
    duration_ms: int
    error: str | None = None


class ProviderStatus(BaseModel):
    provider: str
    model: str
    mock_mode: bool
    message: str


class ResearchResult(BaseModel):
    id: str
    created_at: str
    status: str
    provider_status: ProviderStatus
    strategy: StrategySpec
    plan: ResearchPlan
    backtest: BacktestResult
    factors: FactorAnalysis
    market_data: list[dict[str, Any]]
    report_markdown: str
    trace: list[AgentTraceStep]
    risk_disclosure: str = RISK_DISCLOSURE
