# QuantPilot Lab

QuantPilot Lab 是一个面向中文个人开发者、小型研究团队和量化学习者的 AI 量化研究 Agent 工作台。它不是自动交易软件，不连接真实券商账户，不提供投资建议，不承诺收益；它只用于策略研究、沙盒回测、因子探索、风险分析和研究报告生成。

> 风险声明：本项目仅用于研究、教学和沙盒实验，不构成任何投资建议。回测结果不代表未来收益，样例数据不代表真实市场表现。

## 核心功能

- Strategy Intake Agent：把自然语言策略想法解析为可审计 JSON，保留原始输入、缺失参数、假设与潜在偏差。
- Research Planner Agent：生成数据计划、指标计划、回测计划、风险检查清单、报告大纲和后续实验。
- Backtest Engine：支持 OHLCV、long-only、手续费、滑点、固定仓位、止损、止盈、时间退出、反向信号退出、交易记录、净值和回撤。
- Data Layer：默认本地生成 BTC / ETH 风格样例数据，支持趋势、震荡、高波动、低波动和 regime 切换，预留 CSV 与真实数据源适配器。
- Factor Mining Lite：移动均线、动量、波动率、成交量变化、突破强度、RSI、MACD、ATR、简化 IC、分层收益和相关性。
- Report Writer Agent：生成中文研究报告，包含策略规则、参数、数据说明、指标、收益来源、风险、未来函数检查和下一步改进。
- Agent Trace / Token Dashboard：展示 Agent 调用轨迹、工具调用、Provider、模型、耗时、状态和 token estimate。
- LLM Provider 抽象层：OpenAI-Compatible、MockProvider 和 CustomProvider Skeleton。

## 技术栈

- 前端：Next.js 14、TypeScript、React、Tailwind CSS、Recharts、lucide-react。
- 后端：FastAPI、pydantic、pandas、numpy、SQLite。
- 测试：pytest、Vitest、Testing Library。
- 项目结构：monorepo，前端在 `apps/web`，后端在 `apps/api`，共享常量在 `packages/shared`。

## 项目结构

```text
apps/
  api/                 FastAPI 后端
  web/                 Next.js 前端
packages/
  shared/              共享常量与类型
examples/              样例策略、样例数据、样例报告
docs/                  项目说明、申请材料、演示脚本
scripts/               初始化、样例数据、快速启动脚本
```

## 快速启动

1. 安装前端依赖：

```bash
npm install
```

2. 安装后端依赖：

```bash
cd apps/api
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

3. 复制环境变量：

```bash
copy .env.example .env
```

4. 启动后端：

```bash
npm run dev:api
```

5. 启动前端：

```bash
npm run dev:web
```

默认访问 `http://localhost:3000`，API 运行在 `http://localhost:8000`。

## 环境变量

```env
LLM_API_KEY=
LLM_BASE_URL=
LLM_MODEL=
DATABASE_URL=sqlite:///./quantpilot.db
APP_ENV=development
NEXT_PUBLIC_API_BASE_URL=http://localhost:8000
```

没有配置 `LLM_API_KEY` 时，后端会自动启用 `MockProvider`，前端显示“当前为本地演示模式”。本地 demo 不依赖外部 API Key。

## 本地 Demo

1. 打开首页，点击“开始一次策略研究”。
2. 在 Research Workspace 点击“示例策略”。
3. 点击“开始研究”。
4. 等待后端完成样例数据生成、策略解析、研究计划、指标计算、回测、因子分析、报告生成和 trace 记录。
5. 查看 Result Dashboard 与 Agent Trace 页面。
6. 导出 Markdown、回测 JSON、策略 JSON 和 Agent Trace JSON。

## API Provider 配置

OpenAI-Compatible Provider 使用标准 chat completions 格式：

```env
LLM_API_KEY=your-key
LLM_BASE_URL=https://api.example.com/v1
LLM_MODEL=your-model
```

扩展其他 Provider 时，实现 `apps/api/app/llm/base.py` 中的接口：

- `generate_text(prompt, options)`
- `generate_json(prompt, schema, options)`
- `stream_text(prompt, options)`
- `estimate_tokens(text)`

## 测试

```bash
npm run test:api
npm run test:web
```

后端测试覆盖样例数据生成、指标计算、回测指标、MockProvider、策略解析 schema 和报告生成接口。前端测试覆盖主要组件渲染、示例策略按钮和 Provider 状态组件。

## 开发路线图

- 接入真实数据源适配器：Binance、Yahoo Finance、akshare、ccxt。
- 增加参数敏感性分析与样本外验证。
- 增加多策略组合与多标的对照。
- 增加可视化 K 线蜡烛图和更细粒度交易点标记。
- 增加 Provider 成本配置和多模型路由。
- 增加研究任务队列、异步执行和报告版本管理。

## 安全边界

QuantPilot Lab 当前版本不接入真实交易，不读取券商账户，不执行自动下单，不提供荐股、投资建议、收益预测或投资决策功能。所有研究结果都应视为沙盒实验材料。

