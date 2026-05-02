import Link from "next/link";
import { ArrowRight, FileText, LineChart, Workflow } from "lucide-react";
import { ProviderBadge } from "@/components/ProviderBadge";

const workflow = ["Idea", "Strategy Agent", "Research Planner", "Backtest Engine", "Report Writer", "Research Dashboard"];

export default function HomePage() {
  return (
    <main className="mx-auto max-w-7xl px-4 py-10 md:py-16">
      <div className="flex justify-end">
        <ProviderBadge />
      </div>
      <section className="grid min-h-[72vh] items-center gap-8 lg:grid-cols-[1.05fr_0.95fr]">
        <div>
          <div className="mono mb-4 text-sm text-mint">AI-native Quant Research Workbench</div>
          <h1 className="max-w-3xl text-5xl font-semibold tracking-normal text-slate-50 md:text-7xl">QuantPilot Lab</h1>
          <p className="mt-6 max-w-2xl text-lg leading-8 text-slate-300">
            把自然语言策略想法转化为可审计的研究流程：策略结构化、研究计划、沙盒回测、因子探索、风险诊断和中文研究报告。
          </p>
          <div className="mt-8 flex flex-wrap gap-3">
            <Link href="/workspace" className="inline-flex items-center gap-2 rounded-lg bg-mint px-5 py-3 font-semibold text-slate-950 hover:bg-emerald-300">
              开始一次策略研究
              <ArrowRight className="h-4 w-4" />
            </Link>
            <Link href="/workspace?demo=1" className="inline-flex items-center gap-2 rounded-lg border border-line px-5 py-3 font-semibold text-slate-100 hover:bg-white/5">
              加载示例策略
            </Link>
          </div>
        </div>
        <div className="panel rounded-lg p-5">
          <div className="mb-4 flex items-center gap-2 text-sm font-medium text-slate-100">
            <Workflow className="h-4 w-4 text-mint" />
            Agent Workflow
          </div>
          <div className="space-y-3">
            {workflow.map((item, index) => (
              <div key={item} className="flex items-center gap-3 rounded-lg border border-line bg-white/[0.03] p-3">
                <div className="mono flex h-8 w-8 items-center justify-center rounded-md bg-white/5 text-xs text-mint">{index + 1}</div>
                <div className="font-medium text-slate-100">{item}</div>
                {index < workflow.length - 1 ? <ArrowRight className="ml-auto h-4 w-4 text-slate-500" /> : null}
              </div>
            ))}
          </div>
        </div>
      </section>
      <section className="grid gap-4 pb-10 md:grid-cols-3">
        {[
          ["策略结构化", "自然语言输入拆解为可审计 JSON，保留缺失参数和偏差提示。", Workflow],
          ["自动回测", "本地样例数据、技术指标、交易记录、净值和风险指标一站式生成。", LineChart],
          ["研究报告", "输出中文研究报告、风险声明、下一步实验和可导出的材料。", FileText]
        ].map(([title, desc, Icon]) => (
          <div key={String(title)} className="panel rounded-lg p-5">
            <Icon className="mb-4 h-5 w-5 text-amber" />
            <h2 className="text-lg font-semibold text-slate-50">{String(title)}</h2>
            <p className="mt-2 text-sm leading-6 text-slate-400">{String(desc)}</p>
          </div>
        ))}
      </section>
    </main>
  );
}

