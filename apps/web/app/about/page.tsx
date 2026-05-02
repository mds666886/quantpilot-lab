import { RISK_DISCLOSURE } from "@quantpilot/shared";

export default function AboutPage() {
  return (
    <main className="mx-auto max-w-5xl space-y-5 px-4 py-8">
      <section className="panel rounded-lg p-6">
        <div className="mono text-xs text-mint">Docs / About</div>
        <h1 className="mt-2 text-3xl font-semibold text-slate-50">QuantPilot Lab 项目说明</h1>
        <p className="mt-4 leading-7 text-slate-300">
          QuantPilot Lab 是面向中文个人开发者、小型研究团队和量化学习者的 AI 量化研究 Agent 工作台。它把自然语言策略想法转成结构化研究任务，并在本地完成样例数据、指标、回测、因子分析、Agent Trace 和中文报告生成。
        </p>
      </section>
      {[
        ["技术架构", "前端使用 Next.js、TypeScript、Tailwind CSS 和 Recharts；后端使用 FastAPI、pandas、numpy、SQLite 与 pydantic；LLM Provider 支持 OpenAI-Compatible、Mock 和 Custom Skeleton。"],
        ["使用场景", "策略学习、研究流程演示、参数敏感性探索、风险诊断、中文研究报告生成、AI Agent 产品原型展示。"],
        ["安全边界", "当前版本不连接真实券商账户，不执行自动交易，不提供投资建议，不做收益预测。所有样例数据仅用于本地 demo。"],
        ["扩展 Provider", "实现 generateText、generateJSON、streamText 和 estimateTokens，即可接入自有模型网关、本地模型或其他 OpenAI-Compatible 服务。"],
        ["真实数据源", "Data Layer 已预留 CSV 导入和 Binance、Yahoo Finance、akshare、ccxt 等适配器边界；默认运行不依赖联网。"],
        ["为什么不接入自动交易", "研究系统应先解决可审计、可复现、可解释和风险边界问题。真实交易涉及账户安全、合规、风控、撮合和资金风险，不属于当前开源 demo 目标。"]
      ].map(([title, body]) => (
        <section key={title} className="panel rounded-lg p-5">
          <h2 className="text-lg font-semibold text-slate-50">{title}</h2>
          <p className="mt-2 leading-7 text-slate-300">{body}</p>
        </section>
      ))}
      <section className="rounded-lg border border-amber/30 bg-amber/10 p-5 text-sm leading-7 text-amber-100">
        {RISK_DISCLOSURE}
      </section>
    </main>
  );
}

