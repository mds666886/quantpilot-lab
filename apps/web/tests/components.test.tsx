import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import React from "react";
import { ProviderBadge } from "@/components/ProviderBadge";
import WorkspacePage from "@/app/workspace/page";

vi.mock("next/navigation", () => ({
  useRouter: () => ({ push: vi.fn() })
}));

vi.stubGlobal("fetch", vi.fn(async () => ({
  ok: true,
  json: async () => ({ provider: "MockProvider", model: "quantpilot-mock-v1", mock_mode: true, message: "当前为本地演示模式" })
})));

describe("QuantPilot frontend", () => {
  it("renders provider status component", async () => {
    render(<ProviderBadge />);
    expect(await screen.findByText("当前为本地演示模式")).toBeInTheDocument();
  });

  it("loads demo strategy in workspace", async () => {
    render(<WorkspacePage />);
    await userEvent.click(screen.getByText("示例策略"));
    expect(screen.getByDisplayValue(/测试 BTC 15分钟趋势突破策略/)).toBeInTheDocument();
  });
});
