"use client";

import {
  Area,
  AreaChart,
  Bar,
  BarChart,
  CartesianGrid,
  ComposedChart,
  Line,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis
} from "recharts";
import type { ResearchResult } from "@/lib/types";

const tick = { fill: "#94a3b8", fontSize: 11 };

export function EquityDrawdownCharts({ result }: { result: ResearchResult }) {
  return (
    <div className="grid gap-4 lg:grid-cols-2">
      <div className="panel rounded-lg p-4">
        <div className="mb-3 text-sm font-medium text-slate-100">净值曲线 Equity Curve</div>
        <div className="h-72">
          <ResponsiveContainer>
            <AreaChart data={result.backtest.equity_curve}>
              <defs>
                <linearGradient id="equity" x1="0" x2="0" y1="0" y2="1">
                  <stop offset="0%" stopColor="#35d49a" stopOpacity={0.45} />
                  <stop offset="100%" stopColor="#35d49a" stopOpacity={0.02} />
                </linearGradient>
              </defs>
              <CartesianGrid stroke="rgba(148,163,184,0.12)" />
              <XAxis dataKey="timestamp" hide />
              <YAxis tick={tick} domain={["auto", "auto"]} />
              <Tooltip contentStyle={{ background: "#0f172a", border: "1px solid rgba(148,163,184,0.25)" }} />
              <Area type="monotone" dataKey="equity" stroke="#35d49a" fill="url(#equity)" strokeWidth={2} />
            </AreaChart>
          </ResponsiveContainer>
        </div>
      </div>
      <div className="panel rounded-lg p-4">
        <div className="mb-3 text-sm font-medium text-slate-100">回撤曲线 Drawdown</div>
        <div className="h-72">
          <ResponsiveContainer>
            <AreaChart data={result.backtest.drawdown_curve}>
              <CartesianGrid stroke="rgba(148,163,184,0.12)" />
              <XAxis dataKey="timestamp" hide />
              <YAxis tick={tick} tickFormatter={(v) => `${(Number(v) * 100).toFixed(0)}%`} />
              <Tooltip contentStyle={{ background: "#0f172a", border: "1px solid rgba(148,163,184,0.25)" }} />
              <Area type="monotone" dataKey="drawdown" stroke="#fb7185" fill="#fb718522" strokeWidth={2} />
            </AreaChart>
          </ResponsiveContainer>
        </div>
      </div>
    </div>
  );
}

export function MarketChart({ result }: { result: ResearchResult }) {
  return (
    <div className="panel rounded-lg p-4">
      <div className="mb-3 flex items-center justify-between">
        <div className="text-sm font-medium text-slate-100">价格轨迹与交易信号 Price / Signals</div>
        <div className="text-xs text-slate-500">K 线字段来自本地 sample data generator</div>
      </div>
      <div className="h-80">
        <ResponsiveContainer>
          <ComposedChart data={result.market_data}>
            <CartesianGrid stroke="rgba(148,163,184,0.12)" />
            <XAxis dataKey="timestamp" hide />
            <YAxis yAxisId="price" tick={tick} domain={["auto", "auto"]} />
            <YAxis yAxisId="volume" orientation="right" hide />
            <Tooltip contentStyle={{ background: "#0f172a", border: "1px solid rgba(148,163,184,0.25)" }} />
            <Bar yAxisId="volume" dataKey="volume" fill="rgba(148,163,184,0.18)" />
            <Line yAxisId="price" type="monotone" dataKey="close" stroke="#f5c451" dot={false} strokeWidth={2} />
          </ComposedChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
}

export function FactorCharts({ result }: { result: ResearchResult }) {
  const icData = Object.entries(result.factors.ic).map(([factor, ic]) => ({ factor, ic }));
  const firstLayer = Object.entries(result.factors.layered_returns)[0]?.[1] || [];
  return (
    <div className="grid gap-4 lg:grid-cols-2">
      <div className="panel rounded-lg p-4">
        <div className="mb-3 text-sm font-medium text-slate-100">因子 IC 简化分析</div>
        <div className="h-72">
          <ResponsiveContainer>
            <BarChart data={icData}>
              <CartesianGrid stroke="rgba(148,163,184,0.12)" />
              <XAxis dataKey="factor" tick={tick} interval={0} />
              <YAxis tick={tick} />
              <Tooltip contentStyle={{ background: "#0f172a", border: "1px solid rgba(148,163,184,0.25)" }} />
              <Bar dataKey="ic" fill="#35d49a" />
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>
      <div className="panel rounded-lg p-4">
        <div className="mb-3 text-sm font-medium text-slate-100">因子分层收益</div>
        <div className="h-72">
          <ResponsiveContainer>
            <BarChart data={firstLayer}>
              <CartesianGrid stroke="rgba(148,163,184,0.12)" />
              <XAxis dataKey="bucket" tick={tick} />
              <YAxis tick={tick} />
              <Tooltip contentStyle={{ background: "#0f172a", border: "1px solid rgba(148,163,184,0.25)" }} />
              <Bar dataKey="mean_forward_return" fill="#f5c451" />
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>
    </div>
  );
}

