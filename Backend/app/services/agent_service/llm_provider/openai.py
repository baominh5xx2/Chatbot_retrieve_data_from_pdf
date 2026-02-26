"""OpenAI LLM and embeddings provider.

Single Responsibility: construct OpenAI model instances.
Model name and temperature come from agent_config.yaml (via RagConfig.model).
Only the API key is read from .env — secrets should not live in version-controlled config.
"""

from __future__ import annotations

from langchain_openai import ChatOpenAI, OpenAIEmbeddings
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Reads secrets from .env (API keys only — not model tuning params)."""
    openai_api_key: str = ""

    model_config = {"env_file": ".env", "extra": "ignore"}


# Module-level singleton — loaded once on import
settings = Settings()


class OpenAIProvider:
    """Factory for OpenAI chat and embedding models.

    Dependency-Inversion: callers depend on this abstraction rather than
    constructing ``ChatOpenAI`` / ``OpenAIEmbeddings`` directly.
    Model parameters (name, temperature, embedding_model) are resolved from
    ``RagConfig.model`` (agent_config.yaml) so they are easy to change without
    touching code or environment variables.
    """

    def get_chat_model(
        self,
        model: str | None = None,
        temperature: float | None = None,
        max_tokens: int | None = None,
        streaming: bool | None = None,
    ) -> ChatOpenAI:
        """Return a configured ``ChatOpenAI`` instance."""
        from app.services.agent_service.config import get_rag_config  # noqa: PLC0415
        cfg = get_rag_config().model
        return ChatOpenAI(
            model=model or cfg.name,
            temperature=temperature if temperature is not None else cfg.temperature,
            max_tokens=max_tokens if max_tokens is not None else cfg.max_tokens,
            streaming=streaming if streaming is not None else cfg.streaming,
            api_key=settings.openai_api_key,
        )

    def get_embeddings(self, model: str | None = None) -> OpenAIEmbeddings:
        """Return a configured ``OpenAIEmbeddings`` instance."""
        from app.services.agent_service.config import get_rag_config  # noqa: PLC0415
        cfg = get_rag_config().model
        return OpenAIEmbeddings(
            model=model or cfg.embedding_model,
            api_key=settings.openai_api_key,
        )


# Module-level singleton and backward-compat shims
_default_provider = OpenAIProvider()


def get_chat_model(model: str | None = None, temperature: float | None = None) -> ChatOpenAI:
    return _default_provider.get_chat_model(model=model, temperature=temperature)


def get_embeddings(model: str | None = None) -> OpenAIEmbeddings:
    return _default_provider.get_embeddings(model=model)
