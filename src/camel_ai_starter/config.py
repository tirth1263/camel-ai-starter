"""Model and prompt configuration for the benchmark runner."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable


DEFAULT_PROMPT = (
    "You are evaluating model responsiveness. In exactly three concise "
    "paragraphs, explain how AI agents can benchmark model speed, quality, "
    "and cost for a production engineering team."
)

NEBIUS_BASE_URL = "https://api.studio.nebius.com/v1"


@dataclass(frozen=True)
class ModelSpec:
    provider: str
    display_name: str
    model_id: str
    model_platform: str
    api_key_env: str
    base_url_env: str | None = None
    default_base_url: str | None = None

    @property
    def selector(self) -> str:
        provider = self.provider.lower().replace(" ", "-")
        name = self.display_name.lower().replace(" ", "-")
        return f"{provider}:{name}"


DEFAULT_MODELS: tuple[ModelSpec, ...] = (
    ModelSpec(
        provider="OpenAI",
        display_name="GPT-4O Mini",
        model_id="gpt-4o-mini",
        model_platform="OPENAI",
        api_key_env="OPENAI_API_KEY",
    ),
    ModelSpec(
        provider="OpenAI",
        display_name="GPT-4O",
        model_id="gpt-4o",
        model_platform="OPENAI",
        api_key_env="OPENAI_API_KEY",
    ),
    ModelSpec(
        provider="Nebius",
        display_name="Kimi-K2-Instruct",
        model_id="moonshotai/Kimi-K2-Instruct",
        model_platform="NEBIUS",
        api_key_env="NEBIUS_API_KEY",
        base_url_env="NEBIUS_BASE_URL",
        default_base_url=NEBIUS_BASE_URL,
    ),
    ModelSpec(
        provider="Nebius",
        display_name="Qwen3-Coder-480B-A35B-Instruct",
        model_id="Qwen/Qwen3-Coder-480B-A35B-Instruct",
        model_platform="NEBIUS",
        api_key_env="NEBIUS_API_KEY",
        base_url_env="NEBIUS_BASE_URL",
        default_base_url=NEBIUS_BASE_URL,
    ),
    ModelSpec(
        provider="Nebius",
        display_name="GLM-4.5-Air",
        model_id="zai-org/GLM-4.5-Air",
        model_platform="NEBIUS",
        api_key_env="NEBIUS_API_KEY",
        base_url_env="NEBIUS_BASE_URL",
        default_base_url=NEBIUS_BASE_URL,
    ),
)


def filter_models(
    models: Iterable[ModelSpec],
    providers: set[str] | None = None,
    selectors: set[str] | None = None,
) -> list[ModelSpec]:
    """Return model specs matching optional provider and selector filters."""

    normalized_providers = {provider.lower() for provider in providers or set()}
    normalized_selectors = {selector.lower() for selector in selectors or set()}

    filtered: list[ModelSpec] = []
    for model in models:
        provider_match = (
            not normalized_providers
            or model.provider.lower() in normalized_providers
        )
        selector_match = (
            not normalized_selectors
            or model.selector.lower() in normalized_selectors
            or model.display_name.lower() in normalized_selectors
            or model.model_id.lower() in normalized_selectors
        )
        if provider_match and selector_match:
            filtered.append(model)
    return filtered
