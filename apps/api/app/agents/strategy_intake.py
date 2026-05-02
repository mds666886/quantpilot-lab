from __future__ import annotations

from ..llm.base import LLMProvider, LLMResponse
from ..models.schemas import Rule, StrategySpec


def _mock_strategy(idea: str) -> StrategySpec:
    missing = []
    checks = {
        "止损": ("止损", "stop loss"),
        "止盈": ("止盈", "take profit"),
        "手续费": ("手续费", "fee"),
        "滑点": ("滑点", "slippage"),
        "回测区间": ("回测区间", "range"),
    }
    lowered = idea.lower()
    for label, words in checks.items():
        if not any(word in lowered for word in words):
            missing.append(label)

    return StrategySpec(
        original_idea=idea,
        market="crypto",
        symbol="BTCUSDT" if "BTC" in idea.upper() else "ETHUSDT",
        timeframe="15m" if "15" in idea else "1h",
        entry_rules=[
            Rule(name="趋势过滤", expression="EMA12 > EMA26", description="短期均线高于长期均线，只在多头趋势中寻找机会。"),
            Rule(name="MACD 动能", expression="MACD_LINE > MACD_SIGNAL", description="MACD line 位于 signal 之上，确认动能改善。"),
            Rule(name="突破确认", expression="close > rolling_high(close, 20).shift(1)", description="收盘价突破过去 20 根 K 线最高价，避免使用当前 K 线未来信息。"),
            Rule(name="量能过滤", expression="volume > SMA(volume, 20) * 1.5", description="成交量高于 20 周期均量的 1.5 倍。"),
            Rule(name="波动过滤", expression="ATR14 > SMA(ATR14, 50)", description="ATR 高于自身均值时才参与，过滤低波动震荡。"),
        ],
        exit_rules=[
            Rule(name="趋势反转退出", expression="close < EMA26", description="价格跌破 EMA26 后退出多头。"),
            Rule(name="固定止损", expression="return <= -2%", description="入场后亏损达到 2% 退出。"),
            Rule(name="固定止盈", expression="return >= 6%", description="入场后收益达到 6% 退出。"),
        ],
        risk_rules=[
            Rule(name="单边手续费", expression="fee_rate = 0.05%", description="每次买入和卖出分别扣除手续费。"),
            Rule(name="滑点", expression="slippage = 0.03%", description="用不利方向滑点模拟成交摩擦。"),
            Rule(name="固定仓位", expression="position_size = 100%", description="研究版默认单策略满仓，不代表真实配置建议。"),
        ],
        assumptions=["使用本地生成的 BTC 风格 OHLCV 样例数据。", "信号在 K 线收盘后确认，下一根 K 线开盘价附近执行。"],
        missing_parameters=missing,
        backtest_range="使用 demo 数据生成器覆盖约 1200 根 15m K 线；真实研究需显式配置时间范围。",
        data_requirements=["timestamp", "open", "high", "low", "close", "volume"],
        potential_bias=["参数较多，存在过拟合风险。", "突破条件必须使用 shift(1) 避免未来函数。", "样例数据不能代表真实市场微观结构。"],
        research_questions=["趋势突破是否主要依赖高波动 regime？", "EMA、突破窗口和 ATR 过滤阈值的敏感性如何？", "扣除手续费和滑点后交易频率是否仍合理？"],
        readable_explanation="该策略属于 BTC 15 分钟趋势突破型策略：先用 EMA 和 MACD 识别趋势与动能，再要求价格、成交量和 ATR 同时确认。退出以跌破 EMA26、固定止损和固定止盈为主。所有结论仅用于研究。"
    )


async def parse_strategy(provider: LLMProvider, idea: str) -> tuple[StrategySpec, LLMResponse]:
    prompt = f"将以下自然语言策略解析为可审计结构化 JSON，并指出缺失参数与潜在偏差：\n{idea}"
    strategy = _mock_strategy(idea)
    response = await provider.generate_json(prompt, StrategySpec, {"mock_data": strategy.model_dump()})
    return StrategySpec(**(response.data or strategy.model_dump())), response

