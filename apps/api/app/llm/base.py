from __future__ import annotations

import time
from abc import ABC, abstractmethod
from typing import Any

from pydantic import BaseModel


class LLMResponse(BaseModel):
    text: str
    data: dict[str, Any] | None = None
    prompt_tokens: int
    completion_tokens: int
    duration_ms: int


class LLMProvider(ABC):
    name: str
    model: str
    mock_mode: bool = False

    def estimate_tokens(self, text: str) -> int:
        return max(1, int(len(text) / 1.8))

    @abstractmethod
    async def generate_text(self, prompt: str, options: dict[str, Any] | None = None) -> LLMResponse:
        raise NotImplementedError

    @abstractmethod
    async def generate_json(
        self, prompt: str, schema: type[BaseModel] | None = None, options: dict[str, Any] | None = None
    ) -> LLMResponse:
        raise NotImplementedError

    async def stream_text(self, prompt: str, options: dict[str, Any] | None = None):
        response = await self.generate_text(prompt, options)
        for chunk in response.text.splitlines():
            yield chunk


def elapsed_ms(start: float) -> int:
    return int((time.perf_counter() - start) * 1000)

