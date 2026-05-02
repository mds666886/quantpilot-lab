"use client";

import { useEffect, useMemo, useState } from "react";
import { useRouter } from "next/navigation";
import { Code2, Loader2, Play, Sparkles } from "lucide-react";
import { DEMO_STRATEGY, RISK_DISCLOSURE } from "@quantpilot/shared";
import { ProviderBadge } from "@/components/ProviderBadge";
import { runResearch } from "@/lib/api";
import type { ResearchResult } from "@/lib/types";

export default function WorkspacePage() {
  const router = useRouter();
  const [idea, setIdea] = useState("");
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState<ResearchResult | null>(null);
  const [error, setError] = useState("");

  useEffect(() => {
    if (typeof window !== "undefined" && new URLSearchParams(window.location.search).get("demo")) {
      setIdea(DEMO_STRATEGY);
    }
  }, []);

  const strategyJson = useMemo(() => (result ? JSON.stringify(result.strategy, null, 2) : "{\n  等待研究任务运行...\n}"), [result]);
  const planJson = useMemo(() => (result ? JSON.stringify(result.plan, null, 2) : "{\n  Research Plan 将在这里生成...\n}"), [result]);

  async function startResearch() {
    setLoading(true);
    setError("");
    try {
      const data = await runResearch(idea || DEMO_STRATEGY);
      setResult(data);
      router.push(`/results/${data.id}`);
    } catch (err) {
      setError(err instanceof Error ? err.message : "研究任务失败");
    } finally {
      setLoading(false);
    }
  }

  return (
    <main className="mx-auto max-w-7xl px-4 py-8">
      <div className="mb-6 flex flex-col gap-3 md:flex-row md:items-center md:justify-between">
        <div>
          <div className="mono text-xs text-mint">Research Workspace</div>
          <h1 className="mt-1 text-3xl font-semibold text-slate-50">自然语言策略研究台</h1>
        </div>
        <ProviderBadge />
      </div>

      <div className="grid gap-4 lg:grid-cols-[1fr_1fr_1fr]">
        <section className="panel rounded-lg p-4">
          <div className="mb-3 flex items-center justify-between">
            <h2 className="font-medium text-slate-100">策略想法</h2>
            <button onClick={() => setIdea(DEMO_STRATEGY)} className="inline-flex items-center gap-1 rounded-md border border-line px-3 py-2 text-xs text-slate-200 hover:bg-white/5">
              <Sparkles className="h-4 w-4 text-amber" />
              示例策略
            </button>
          </div>
          <textarea
            className="min-h-[420px] w-full resize-none rounded-lg border border-line bg-slate-950/60 p-4 text-sm leading-7 text-slate-100 outline-none focus:border-mint"
            value={idea}
            onChange={(event) => setIdea(event.target.value)}
            placeholder="输入一个自然语言策略想法，例如：BTC 15分钟趋势突破策略..."
          />
        </section>

        <section className="panel rounded-lg p-4">
          <div className="mb-3 flex items-center gap-2 font-medium text-slate-100">
            <Code2 className="h-4 w-4 text-mint" />
            结构化策略 JSON
          </div>
          <pre className="mono max-h-[470px] overflow-auto rounded-lg border border-line bg-slate-950/60 p-4 text-xs leading-5 text-slate-300">{strategyJson}</pre>
        </section>

        <section className="panel rounded-lg p-4">
          <div className="mb-3 font-medium text-slate-100">Research Plan</div>
          <pre className="mono max-h-[470px] overflow-auto rounded-lg border border-line bg-slate-950/60 p-4 text-xs leading-5 text-slate-300">{planJson}</pre>
        </section>
      </div>

      <div className="mt-4 panel flex flex-col gap-4 rounded-lg p-4 md:flex-row md:items-center md:justify-between">
        <p className="text-sm leading-6 text-slate-400">{RISK_DISCLOSURE}</p>
        <button
          onClick={startResearch}
          disabled={loading}
          className="inline-flex shrink-0 items-center justify-center gap-2 rounded-lg bg-mint px-5 py-3 font-semibold text-slate-950 disabled:cursor-not-allowed disabled:opacity-60"
        >
          {loading ? <Loader2 className="h-4 w-4 animate-spin" /> : <Play className="h-4 w-4" />}
          {loading ? "研究任务运行中" : "开始研究"}
        </button>
      </div>
      {error ? <div className="mt-4 rounded-lg border border-danger/40 bg-danger/10 p-4 text-sm text-rose-200">{error}</div> : null}
    </main>
  );
}
