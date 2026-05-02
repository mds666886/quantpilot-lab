from __future__ import annotations

from ..config import get_settings
from ..models.schemas import ProviderStatus
from .base import LLMProvider
from .mock import MockProvider
from .openai_compatible import OpenAICompatibleProvider


def get_provider() -> LLMProvider:
    settings = get_settings()
    if not settings.llm_api_key:
        return MockProvider()
    return OpenAICompatibleProvider(settings)


def get_provider_status(provider: LLMProvider | None = None) -> ProviderStatus:
    active = provider or get_provider()
    return ProviderStatus(
        provider=active.name,
        model=active.model,
        mock_mode=active.mock_mode,
        message="当前为本地演示模式" if active.mock_mode else "已连接 OpenAI-Compatible Provider",
    )

