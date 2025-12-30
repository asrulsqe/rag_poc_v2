"""
Dependency injection for FastAPI application.
"""

from functools import lru_cache
from typing import Generator

from app.config import Settings, settings
from app.core.llm.base import BaseLLM
from app.core.llm.factory import LLMFactory
from app.core.embeddings.base import BaseEmbedding
from app.core.embeddings.factory import EmbeddingFactory
from app.core.vector_db.base import BaseVectorDB
from app.core.vector_db.factory import VectorDBFactory
from app.core.logging.base import BaseLogger
from app.core.logging.factory import LoggerFactory
from app.core.rag.graph import RAGGraph


@lru_cache()
def get_settings() -> Settings:
    """Get application settings (cached)."""
    return settings


@lru_cache()
def get_logger() -> BaseLogger:
    """Get logger instance (cached)."""
    return LoggerFactory.create(get_settings())


@lru_cache()
def get_llm() -> BaseLLM:
    """Get LLM instance (cached)."""
    return LLMFactory.create(get_settings(), vision=False)


@lru_cache()
def get_vision_llm() -> BaseLLM:
    """Get Vision LLM instance (cached)."""
    return LLMFactory.create(get_settings(), vision=True)


@lru_cache()
def get_embedding() -> BaseEmbedding:
    """Get embedding instance (cached)."""
    return EmbeddingFactory.create(get_settings())


@lru_cache()
def get_vector_db() -> BaseVectorDB:
    """Get vector database instance (cached)."""
    return VectorDBFactory.create(get_settings())


@lru_cache()
def get_rag_graph() -> RAGGraph:
    """Get RAG graph instance (cached)."""
    _settings = get_settings()
    return RAGGraph(
        llm=get_llm(),
        embedding=get_embedding(),
        vector_db=get_vector_db(),
        vision_llm=get_vision_llm(),
        top_k=_settings.rag_top_k,
        score_threshold=_settings.rag_score_threshold,
    )


def clear_caches() -> None:
    """Clear all cached instances (useful for testing)."""
    get_settings.cache_clear()
    get_logger.cache_clear()
    get_llm.cache_clear()
    get_vision_llm.cache_clear()
    get_embedding.cache_clear()
    get_vector_db.cache_clear()
    get_rag_graph.cache_clear()
