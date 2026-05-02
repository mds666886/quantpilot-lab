from __future__ import annotations

from typing import Any

from pydantic import BaseModel

from .base import LLMProvider, LLMResponse


class CustomProviderSkeleton(LLMProvider):
    """扩展骨架：实现这三个方法即可接入私有模型、网关或本地推理服务。"""

    name = "CustomProviderSkeleton"
    model = "custom-model"
    mock_mode = False

    async def generate_text(self, prompt: str, options: dict[str, Any] | None = None) -> LLMResponse:
        raise NotImplementedError("请在此处调用你的模型文本生成接口。")

    async def generate_json(
        self, prompt: str, schema: type[BaseModel] | None = None, options: dict[str, Any] | None = None
    ) -> LLMResponse:
        raise NotImplementedError("请在此处调用你的模型 JSON 生成接口。")

