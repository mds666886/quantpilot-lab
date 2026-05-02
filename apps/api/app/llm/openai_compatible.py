from __future__ import annotations

import json
import time
from typing import Any

import httpx
from pydantic import BaseModel

from ..config import Settings
from .base import LLMProvider, LLMResponse, elapsed_ms


class OpenAICompatibleProvider(LLMProvider):
    name = "OpenAICompatibleProvider"
    mock_mode = False

    def __init__(self, settings: Settings) -> None:
        self.api_key = settings.llm_api_key
        self.base_url = settings.llm_base_url.rstrip("/")
        self.model = settings.llm_model

    async def generate_text(self, prompt: str, options: dict[str, Any] | None = None) -> LLMResponse:
        start = time.perf_counter()
        payload = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": "你是严谨的中文量化研究助理，只输出研究用途内容。"},
                {"role": "user", "content": prompt},
            ],
            "temperature": (options or {}).get("temperature", 0.2),
        }
        async with httpx.AsyncClient(timeout=60) as client:
            resp = await client.post(
                f"{self.base_url}/chat/completions",
                headers={"Authorization": f"Bearer {self.api_key}", "Content-Type": "application/json"},
                json=payload,
            )
            resp.raise_for_status()
            body = resp.json()
        text = body["choices"][0]["message"]["content"]
        usage = body.get("usage", {})
        return LLMResponse(
            text=text,
            prompt_tokens=int(usage.get("prompt_tokens", self.estimate_tokens(prompt))),
            completion_tokens=int(usage.get("completion_tokens", self.estimate_tokens(text))),
            duration_ms=elapsed_ms(start),
        )

    async def generate_json(
        self, prompt: str, schema: type[BaseModel] | None = None, options: dict[str, Any] | None = None
    ) -> LLMResponse:
        schema_hint = schema.model_json_schema() if schema else {}
        full_prompt = (
            f"{prompt}\n\n请严格输出 JSON，不要添加 Markdown。目标 schema:\n"
            f"{json.dumps(schema_hint, ensure_ascii=False)}"
        )
        response = await self.generate_text(full_prompt, options)
        data = json.loads(response.text)
        if schema:
            data = schema(**data).model_dump()
        response.data = data
        return response

