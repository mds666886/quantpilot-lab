export type Rule = { name: string; expression: string; description: string };

export type ResearchResult = {
  id: string;
  created_at: string;
  status: string;
  provider_status: { provider: string; model: string; mock_mode: boolean; message: string };
  strategy: {
    original_idea: string;
    market: string;
    symbol: string;
    timeframe: string;
    entry_rules: Rule[];
    exit_rules: Rule[];
    risk_rules: Rule[];
    assumptions: string[];
    missing_parameters: string[];
    backtest_range: string;
    data_requirements: string[];
    potential_bias: string[];
    research_questions: string[];
    readable_explanation: string;
  };
  plan: {
    data_plan: string[];
    indicator_plan: string[];
    backtest_plan: string[];
    risk_checklist: string[];
    report_outline: string[];
    next_experiments: string[];
  };
  backtest: {
    metrics: Record<string, number>;
    equity_curve: Array<{ timestamp: string; equity: number }>;
    drawdown_curve: Array<{ timestamp: string; drawdown: number }>;
    trades: Array<Record<string, string | number>>;
    warnings: string[];
  };
  factors: {
    ic: Record<string, number>;
    layered_returns: Record<string, Array<Record<string, string | number>>>;
    correlation: Array<Record<string, string | number>>;
    stability_notes: string[];
  };
  market_data: Array<Record<string, string | number | boolean>>;
  report_markdown: string;
  trace: TraceStep[];
  risk_disclosure: string;
};

export type TraceStep = {
  id: string;
  agent_name: string;
  status: "pending" | "running" | "success" | "failed";
  input_summary: string;
  output_summary: string;
  tool_calls: number;
  prompt_tokens: number;
  completion_tokens: number;
  total_tokens: number;
  provider: string;
  model: string;
  mock_mode: boolean;
  retries: number;
  duration_ms: number;
  error?: string | null;
};

