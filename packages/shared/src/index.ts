export const RISK_DISCLOSURE =
  "本项目仅用于研究、教学和沙盒实验，不构成任何投资建议。回测结果不代表未来收益，样例数据不代表真实市场表现。";

export const DEMO_STRATEGY =
  "测试 BTC 15分钟趋势突破策略：当 EMA12 > EMA26，MACD line > MACD signal，收盘价突破过去20根K线最高价，成交量大于20周期均量的1.5倍，并且 ATR14 高于其50周期均值时做多。退出条件为跌破 EMA26、固定止损 2%、固定止盈 6%，手续费单边 0.05%，滑点 0.03%。";

export type ProviderStatus = {
  provider: string;
  model: string;
  mock_mode: boolean;
  message: string;
};

