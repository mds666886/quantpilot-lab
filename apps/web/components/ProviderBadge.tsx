"use client";

import { useEffect, useState } from "react";
import { Cpu, Radio } from "lucide-react";
import type { ProviderStatus } from "@quantpilot/shared";
import { getProvider } from "@/lib/api";

export function ProviderBadge() {
  const [status, setStatus] = useState<ProviderStatus | null>(null);

  useEffect(() => {
    getProvider().then(setStatus).catch(() => {
      setStatus({ provider: "Unknown", model: "offline", mock_mode: true, message: "API 未连接" });
    });
  }, []);

  return (
    <div className="panel flex items-center gap-3 rounded-lg px-3 py-2 text-xs text-slate-300">
      {status?.mock_mode ? <Cpu className="h-4 w-4 text-amber" /> : <Radio className="h-4 w-4 text-mint" />}
      <div>
        <div className="font-medium text-slate-100">{status?.message || "读取 Provider 状态..."}</div>
        <div className="mono text-[11px] text-slate-400">
          {status?.provider || "loading"} / {status?.model || "loading"}
        </div>
      </div>
    </div>
  );
}

