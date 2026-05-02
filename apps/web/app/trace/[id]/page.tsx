"use client";

import { useEffect, useMemo, useState } from "react";
import { CheckCircle2, Clock, Download, XCircle } from "lucide-react";
import { downloadJson, getResearch } from "@/lib/api";
import type { ResearchResult } from "@/lib/types";

export default function TracePage({ params }: { params: { id: string } }) {
  const [result, setResult] = useState<ResearchResult | null>(null);

  useEffect(() => {
    getResearch(params.id).then(setResult);
  }, [params.id]);

  const totals = useMemo(() => {
    if (!result) return { prompt: 0, completion: 0, tokens: 0, duration: 0, tools: 0 };
    return result.trace.reduce(
      (sum, step) => ({
        prompt: sum.prompt + step.prompt_tokens,
        completion: sum.completion + step.completion_tokens,
        tokens: sum.tokens + step.total_tokens,
        duration: sum.duration + step.duration_ms,
        tools: sum.tools + step.tool_calls
      }),
      { prompt: 0, completion: 0, tokens: 0, duration: 0, tools: 0 }
    );
  }, [result]);

  if (!result) return <main className="mx-auto max-w-7xl px-4 py-8 text-slate-300">加载 Agent Trace...</main>;

  return (
    <main className="mx-auto max-w-7xl space-y-5 px-4 py-8">
      <div className="flex flex-col gap-3 md:flex-row md:items-end md:justify-between">
        <div>
          <div className="mono text-xs text-mint">Agent Trace / Token Dashboard</div>
          <h1 className="mt-1 text-3xl font-semibold text-slate-50">研究工作流轨迹</h1>
          <p className="mt-2 text-sm text-slate-400">Token 为字符数估算值，用于演示成本意识和 Agent 可观测性。</p>
        </div>
        <button onClick={() => downloadJson(`quantpilot-trace-${result.id}.json`, result.trace)} className="inline-flex items-center gap-2 rounded-lg border border-line px-4 py-3 text-sm hover:bg-white/5">
          <Download className="h-4 w-4" />
          导出 Agent Trace JSON
        </button>
      </div>

      <section className="grid gap-3 sm:grid-cols-2 lg:grid-cols-5">
        {[
          ["Prompt Tokens", totals.prompt],
          ["Completion Tokens", totals.completion],
          ["Total Estimate", totals.tokens],
          ["Tool Calls", totals.tools],
          ["Total Duration", `${totals.duration} ms`]
        ].map(([label, value]) => (
          <div key={label} className="panel rounded-lg p-4">
            <div className="text-xs uppercase tracking-[0.18em] text-slate-500">{label}</div>
            <div className="mt-2 text-2xl font-semibold text-slate-50">{value}</div>
          </div>
        ))}
      </section>

      <section className="panel rounded-lg p-4">
        <div className="space-y-4">
          {result.trace.map((step, index) => (
            <div key={step.id} className="grid gap-4 rounded-lg border border-line bg-white/[0.03] p-4 lg:grid-cols-[220px_1fr_240px]">
              <div>
                <div className="mono text-xs text-slate-500">STEP {String(index + 1).padStart(2, "0")}</div>
                <div className="mt-2 flex items-center gap-2 font-semibold text-slate-50">
                  {step.status === "success" ? <CheckCircle2 className="h-4 w-4 text-mint" /> : step.status === "failed" ? <XCircle className="h-4 w-4 text-danger" /> : <Clock className="h-4 w-4 text-amber" />}
                  {step.agent_name}
                </div>
                <div className="mt-2 text-xs text-slate-500">{step.provider} / {step.model}</div>
                <div className="mt-1 text-xs text-slate-500">{step.mock_mode ? "mock mode" : "live provider"}</div>
              </div>
              <div className="space-y-3 text-sm leading-6">
                <div>
                  <div className="mb-1 text-xs text-slate-500">输入摘要</div>
                  <p className="text-slate-300">{step.input_summary}</p>
                </div>
                <div>
                  <div className="mb-1 text-xs text-slate-500">输出摘要</div>
                  <p className="text-slate-200">{step.output_summary}</p>
                </div>
                {step.error ? <p className="text-rose-200">{step.error}</p> : null}
              </div>
              <div className="grid grid-cols-2 gap-2 text-xs">
                <div className="rounded-md border border-line p-3"><span className="text-slate-500">prompt</span><br /><b>{step.prompt_tokens}</b></div>
                <div className="rounded-md border border-line p-3"><span className="text-slate-500">completion</span><br /><b>{step.completion_tokens}</b></div>
                <div className="rounded-md border border-line p-3"><span className="text-slate-500">tools</span><br /><b>{step.tool_calls}</b></div>
                <div className="rounded-md border border-line p-3"><span className="text-slate-500">duration</span><br /><b>{step.duration_ms} ms</b></div>
                <div className="rounded-md border border-line p-3"><span className="text-slate-500">retries</span><br /><b>{step.retries}</b></div>
                <div className="rounded-md border border-line p-3"><span className="text-slate-500">status</span><br /><b>{step.status}</b></div>
              </div>
            </div>
          ))}
        </div>
      </section>
    </main>
  );
}

