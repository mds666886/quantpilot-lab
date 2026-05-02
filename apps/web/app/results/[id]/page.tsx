"use client";

import { useEffect, useMemo, useState } from "react";
import Link from "next/link";
import { Download, FileJson, GitBranch, ShieldAlert } from "lucide-react";
import { ProviderBadge } from "@/components/ProviderBadge";
import { MetricCard } from "@/components/MetricCard";
import { EquityDrawdownCharts, FactorCharts, MarketChart } from "@/components/ResearchCharts";
import { downloadJson, downloadMarkdown, getResearch } from "@/lib/api";
import type { ResearchResult } from "@/lib/types";

function pct(value: number) {
  return `${(value * 100).toFixed(2)}%`;
}

export default function ResultPage({ params }: { params: { id: string } }) {
  const [result, setResult] = useState<ResearchResult | null>(null);
  const [error, setError] = useState("");

  useEffect(() => {
    getResearch(params.id).then(setResult).catch((err) => setError(err instanceof Error ? err.message : "加载失败"));
  }, [params.id]);

  const metrics = result?.backtest.metrics;
  const totals = useMemo(() => {
    if (!result) return { tokens: 0, duration: 0 };
    return {
      tokens: result.trace.reduce((sum, step) => sum + step.total_tokens, 0),
      duration: result.trace.reduce((sum, step) => sum + step.duration_ms, 0)
    };
  }, [result]);

  if (error) return <main className="mx-auto max-w-7xl px-4 py-8 text-rose-200">{error}</main>;
  if (!result || !metrics) return <main className="mx-auto max-w-7xl px-4 py-8 text-slate-300">加载研究结果...</main>;

  return (
    <main className="mx-auto max-w-7xl space-y-5 px-4 py-8">
      <div className="flex flex-col gap-3 md:flex-row md:items-start md:justify-between">
        <div>
          <div className="mono text-xs text-mint">Result Dashboard</div>
          <h1 className="mt-1 text-3xl font-semibold text-slate-50">{result.strategy.symbol} 策略研究结果</h1>
          <p className="mt-2 max-w-3xl text-sm leading-6 text-slate-400">{result.strategy.readable_explanation}</p>
        </div>
        <ProviderBadge />
      </div>

      <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-6">
        <MetricCard label="Total Return" value={pct(metrics.total_return)} />
        <MetricCard label="Sharpe" value={metrics.sharpe.toFixed(2)} />
        <MetricCard label="Max Drawdown" value={pct(metrics.max_drawdown)} />
        <MetricCard label="Win Rate" value={pct(metrics.win_rate)} />
        <MetricCard label="Profit Factor" value={metrics.profit_factor.toFixed(2)} />
        <MetricCard label="Token Estimate" value={String(totals.tokens)} hint={`${totals.duration} ms`} />
      </div>

      <EquityDrawdownCharts result={result} />
      <MarketChart result={result} />
      <FactorCharts result={result} />

      <section className="grid gap-4 lg:grid-cols-[1fr_1fr]">
        <div className="panel rounded-lg p-4">
          <h2 className="mb-3 font-medium text-slate-100">交易列表</h2>
          <div className="max-h-80 overflow-auto">
            <table className="w-full text-left text-xs text-slate-300">
              <thead className="sticky top-0 bg-slate-950 text-slate-500">
                <tr>
                  {["side", "entry_time", "exit_time", "return", "reason"].map((h) => <th key={h} className="px-3 py-2">{h}</th>)}
                </tr>
              </thead>
              <tbody>
                {result.backtest.trades.map((trade, index) => (
                  <tr key={index} className="border-t border-line">
                    <td className="px-3 py-2">{String(trade.side)}</td>
                    <td className="px-3 py-2">{String(trade.entry_time).slice(0, 16)}</td>
                    <td className="px-3 py-2">{String(trade.exit_time).slice(0, 16)}</td>
                    <td className="px-3 py-2">{pct(Number(trade.return_pct))}</td>
                    <td className="px-3 py-2">{String(trade.exit_reason)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
        <div className="panel rounded-lg p-4">
          <h2 className="mb-3 flex items-center gap-2 font-medium text-slate-100">
            <ShieldAlert className="h-4 w-4 text-amber" />
            风险诊断
          </h2>
          <ul className="space-y-2 text-sm leading-6 text-slate-300">
            {result.strategy.potential_bias.concat(result.backtest.warnings, result.factors.stability_notes).map((item) => (
              <li key={item} className="rounded-md border border-line bg-white/[0.03] p-3">{item}</li>
            ))}
          </ul>
        </div>
      </section>

      <section className="panel rounded-lg p-4">
        <div className="mb-4 flex flex-wrap items-center justify-between gap-3">
          <h2 className="font-medium text-slate-100">中文研究报告</h2>
          <div className="flex flex-wrap gap-2">
            <button onClick={() => downloadMarkdown(`quantpilot-report-${result.id}.md`, result.report_markdown)} className="inline-flex items-center gap-2 rounded-md border border-line px-3 py-2 text-sm hover:bg-white/5">
              <Download className="h-4 w-4" />
              导出 Markdown
            </button>
            <button onClick={() => downloadJson(`quantpilot-result-${result.id}.json`, result.backtest)} className="inline-flex items-center gap-2 rounded-md border border-line px-3 py-2 text-sm hover:bg-white/5">
              <FileJson className="h-4 w-4" />
              导出回测 JSON
            </button>
            <button onClick={() => downloadJson(`quantpilot-strategy-${result.id}.json`, result.strategy)} className="inline-flex items-center gap-2 rounded-md border border-line px-3 py-2 text-sm hover:bg-white/5">
              <FileJson className="h-4 w-4" />
              导出策略 JSON
            </button>
            <Link href={`/trace/${result.id}`} className="inline-flex items-center gap-2 rounded-md bg-mint px-3 py-2 text-sm font-semibold text-slate-950">
              <GitBranch className="h-4 w-4" />
              Agent Trace
            </Link>
          </div>
        </div>
        <pre className="whitespace-pre-wrap rounded-lg border border-line bg-slate-950/60 p-4 text-sm leading-7 text-slate-200">{result.report_markdown}</pre>
      </section>
    </main>
  );
}

