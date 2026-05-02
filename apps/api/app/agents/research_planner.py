from __future__ import annotations

from ..llm.base import LLMProvider, LLMResponse
from ..models.schemas import ResearchPlan, StrategySpec


def _mock_plan(strategy: StrategySpec) -> ResearchPlan:
    return ResearchPlan(
        data_plan=[
            f"生成或读取 {strategy.symbol} {strategy.timeframe} OHLCV 数据。",
            "检查 timestamp 单调递增、缺失值、异常高低价和成交量为零的样本。",
            "所有滚动指标只使用当前及历史数据，突破高点使用 shift(1)。",
        ],
        indicator_plan=["EMA12/EMA26", "MACD line/signal/hist", "20 周期前高突破", "Volume SMA20", "ATR14 与 ATR50 均值", "RSI14、动量、波动率等因子"],
        backtest_plan=[
            "信号在收盘后确认，下一根 bar 执行。",
            "扣除单边手续费 0.05% 与滑点 0.03%。",
            "测试 long-only，预留 long/short 引擎参数。",
            "记录每笔交易、净值、回撤和暴露时间。",
        ],
        risk_checklist=[
            "突破高点不能包含当前 bar。",
            "交易次数过少时不要解读 Sharpe。",
            "多参数组合需要后续敏感性分析。",
            "样例数据仅用于流程演示，不能推出市场有效性。",
        ],
        report_outline=["策略假设", "规则与参数", "数据说明", "核心指标", "收益来源解释", "未来函数和过拟合检查", "下一步实验"],
        next_experiments=["调整突破窗口 10/20/40。", "比较 ATR 过滤开关。", "增加 ETH 与不同 regime 的横截面对照。", "使用真实数据源适配器复现实验。"],
    )


async def build_research_plan(provider: LLMProvider, strategy: StrategySpec) -> tuple[ResearchPlan, LLMResponse]:
    prompt = f"基于结构化策略生成研究计划，必须包含数据、指标、回测、风险、报告和后续实验：\n{strategy.model_dump_json()}"
    plan = _mock_plan(strategy)
    response = await provider.generate_json(prompt, ResearchPlan, {"mock_data": plan.model_dump()})
    return ResearchPlan(**(response.data or plan.model_dump())), response

