"""RAG configuration loader.

Single Responsibility: load and expose the parsed ``agent_config.yaml``.
"""

from __future__ import annotations

import pathlib
from dataclasses import dataclass, field
from functools import lru_cache

import yaml

_CONFIG_PATH = pathlib.Path(__file__).parents[3] / "agent_config.yaml"


@dataclass(frozen=True)
class ModelConfig:
    name: str = "gpt-4o-mini"
    temperature: float = 0.2
    embedding_model: str = "text-embedding-3-small"
    max_tokens: int | None = None
    streaming: bool = False


@dataclass(frozen=True)
class RetrieveConfig:
    method: str = "similarity"
    k: int = 4
    dense_weight: float = 0.5
    sparse_weight: float = 0.5
    score_threshold: float | None = None


@dataclass(frozen=True)
class ChunkConfig:
    method: str = "recursive"
    chunk_size: int = 1000
    chunk_overlap: int = 200


@dataclass(frozen=True)
class MemoryConfig:
    enabled: bool = True
    window_size: int = 10


@dataclass(frozen=True)
class RagConfig:
    system_prompt: str = "You are a helpful assistant."
    model: ModelConfig = field(default_factory=ModelConfig)
    retrieve: RetrieveConfig = field(default_factory=RetrieveConfig)
    chunk: ChunkConfig = field(default_factory=ChunkConfig)
    memory: MemoryConfig = field(default_factory=MemoryConfig)

    @classmethod
    def from_dict(cls, data: dict) -> "RagConfig":
        model_data = data.get("model", {})
        retrieve_data = data.get("retrieve", {})
        chunk_data = data.get("chunk", {})
        mem_data = data.get("memory", {})
        return cls(
            system_prompt=data.get("system_prompt", "You are a helpful assistant."),
            model=ModelConfig(
                name=model_data.get("name", "gpt-4o-mini"),
                temperature=model_data.get("temperature", 0.2),
                embedding_model=model_data.get("embedding_model", "text-embedding-3-small"),
                max_tokens=model_data.get("max_tokens"),
                streaming=model_data.get("streaming", False),
            ),
            retrieve=RetrieveConfig(
                method=retrieve_data.get("method", "similarity"),
                k=retrieve_data.get("k", 4),
                dense_weight=retrieve_data.get("dense_weight", 0.5),
                sparse_weight=retrieve_data.get("sparse_weight", 0.5),
                score_threshold=retrieve_data.get("score_threshold"),
            ),
            chunk=ChunkConfig(
                method=chunk_data.get("method", "recursive"),
                chunk_size=chunk_data.get("chunk_size", 1000),
                chunk_overlap=chunk_data.get("chunk_overlap", 200),
            ),
            memory=MemoryConfig(
                enabled=mem_data.get("enabled", True),
                window_size=mem_data.get("window_size", 10),
            ),
        )


@lru_cache(maxsize=1)
def get_rag_config() -> RagConfig:
    """Load and return the ``rag`` section of ``agent_config.yaml`` (cached)."""
    with open(_CONFIG_PATH, encoding="utf-8") as f:
        raw = yaml.safe_load(f)
    return RagConfig.from_dict(raw.get("rag", {}))
