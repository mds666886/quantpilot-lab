from __future__ import annotations

import time
from typing import Any

from pydantic import BaseModel

from .base import LLMProvider, LLMResponse, elapsed_ms


class MockProvider(LLMProvider):
    name = "MockProvider"
    model = "quantpilot-mock-v1"
    mock_mode = True

    async def generate_text(self, prompt: str, options: dict[str, Any] | None = None) -> LLMResponse:
        start = time.perf_counter()
        text = (
            "这是本地 Mock Provider 生成的稳定文本。它用于无 API Key 的演示模式，"
            "不会调用外部模型服务。"
        )
        return LLMResponse(
            text=text,
            prompt_tokens=self.estimate_tokens(prompt),
            completion_tokens=self.estimate_tokens(text),
            duration_ms=elapsed_ms(start),
        )

    async def generate_json(
        self, prompt: str, schema: type[BaseModel] | None = None, options: dict[str, Any] | None = None
    ) -> LLMResponse:
        start = time.perf_counter()
        data = options.get("mock_data", {}) if options else {}
        text = schema(**data).model_dump_json() if schema and data else "{}"
        return LLMResponse(
            text=text,
            data=data,
            prompt_tokens=self.estimate_tokens(prompt),
            completion_tokens=self.estimate_tokens(text),
            duration_ms=elapsed_ms(start),
        )

