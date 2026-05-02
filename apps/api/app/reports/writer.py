from __future__ import annotations

from ..llm.base import LLMProvider, LLMResponse
from ..models.schemas import BacktestResult, FactorAnalysis, ResearchPlan, RISK_DISCLOSURE, StrategySpec


def build_report(strategy: StrategySpec, plan: ResearchPlan, backtest: BacktestResult, factors: FactorAnalysis) -> str:
    m = backtest.metrics
    best_ic = sorted(factors.ic.items(), key=lambda item: abs(item[1]), reverse=True)[:3]
    best_ic_text = "、".join([f"{k}: {v:.4f}" for k, v in best_ic]) or "暂无稳定因子信号"
    return f"""# QuantPilot Lab 研究报告

## 策略假设
{strategy.readable_explanation}

## 策略规则
- 入场：{"；".join(rule.description for rule in strategy.entry_rules)}
- 出场：{"；".join(rule.description for rule in strategy.exit_rules)}
- 风险设置：{"；".join(rule.description for rule in strategy.risk_rules)}

## 参数与数据
- 标的：{strategy.symbol}
- 周期：{strategy.timeframe}
- 回测区间：{strategy.backtest_range}
- 数据字段：{", ".join(strategy.data_requirements)}
- 缺失参数：{", ".join(strategy.missing_parameters) if strategy.missing_parameters else "本次示例策略已给出核心交易摩擦与退出参数"}

## 关键指标
- Total Return：{m.total_return:.2%}
- Annualized Return：{m.annualized_return:.2%}
- Sharpe：{m.sharpe:.2f}
- Sortino：{m.sortino:.2f}
- Max Drawdown：{m.max_drawdown:.2%}
- Win Rate：{m.win_rate:.2%}
- Profit Factor：{m.profit_factor:.2f}
- Trade Count：{m.trade_count}

## 收益来源解释
策略试图捕捉趋势突破后的延续收益。EMA、MACD、突破和成交量条件共同提高了信号门槛；ATR 过滤使交易更集中在波动扩张阶段。当前因子 IC 排名前列为：{best_ic_text}。这些结果只能作为研究线索，不能单独证明策略有效。

## 主要风险
- {chr(10) + "- ".join(strategy.potential_bias)}
- 单次样例数据回测无法覆盖真实市场流动性、极端跳空和手续费变化。
- 参数数量较多，后续需要做样本外测试和敏感性分析。

## 未来函数检查
突破条件使用过去 20 根 K 线高点并向后移动一根 bar；信号按收盘确认处理。仍需在接入真实数据后继续检查复权、时区、缺失 bar 和数据延迟。

## 市场环境依赖
该策略更依赖趋势延续和波动扩张环境。在低波动震荡、假突破密集或交易摩擦升高的环境中，表现可能显著恶化。

## 下一步改进方向
{chr(10).join(f"- {item}" for item in plan.next_experiments)}

## 风险声明
{RISK_DISCLOSURE}
"""


async def write_report(
    provider: LLMProvider, strategy: StrategySpec, plan: ResearchPlan, backtest: BacktestResult, factors: FactorAnalysis
) -> tuple[str, LLMResponse]:
    draft = build_report(strategy, plan, backtest, factors)
    prompt = "根据策略、回测和因子分析生成中文研究报告，必须包含明确风险声明。"
    response = await provider.generate_text(prompt + "\n\n" + draft)
    if provider.mock_mode:
        response.text = draft
        response.completion_tokens = provider.estimate_tokens(draft)
    return response.text, response

