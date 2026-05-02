import type { ProviderStatus } from "@quantpilot/shared";
import type { ResearchResult } from "./types";

const API_BASE = process.env.NEXT_PUBLIC_API_BASE_URL || "http://localhost:8000";

export async function getProvider(): Promise<ProviderStatus> {
  const res = await fetch(`${API_BASE}/api/provider`, { cache: "no-store" });
  if (!res.ok) throw new Error("无法读取 Provider 状态");
  return res.json();
}

export async function runResearch(idea: string): Promise<ResearchResult> {
  const res = await fetch(`${API_BASE}/api/research`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ idea })
  });
  if (!res.ok) throw new Error("研究任务执行失败");
  return res.json();
}

export async function getResearch(id: string): Promise<ResearchResult> {
  const res = await fetch(`${API_BASE}/api/research/${id}`, { cache: "no-store" });
  if (!res.ok) throw new Error("找不到研究任务");
  return res.json();
}

export function downloadJson(filename: string, payload: unknown) {
  const blob = new Blob([JSON.stringify(payload, null, 2)], { type: "application/json;charset=utf-8" });
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = filename;
  a.click();
  URL.revokeObjectURL(url);
}

export function downloadMarkdown(filename: string, markdown: string) {
  const blob = new Blob([markdown], { type: "text/markdown;charset=utf-8" });
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = filename;
  a.click();
  URL.revokeObjectURL(url);
}

